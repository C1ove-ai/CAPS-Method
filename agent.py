import argparse
import json
import secrets
import sys
import threading
from pathlib import Path

from caps.client import exclusive
from caps.common import ROOT, CHANGES, TYPES, encode, implementation, need, sha, text
from caps.datasets import load
from caps.pipeline import freeze, run
from caps.prompts import AUTHOR, DOMAINS, SYSTEM, field_types, parse


def skill_version():
    skills = ROOT / "skills"
    guides = sorted(
        [
            *(skills / "caps/references").glob("*.md"),
            *(skills / "caps-problem-setter").rglob("*.md"),
        ]
    )
    return sha(
        [
            implementation("agent"),
            [(p.relative_to(skills).as_posix(), p.read_text(encoding="utf-8")) for p in guides],
        ]
    )


class Waiting(Exception):
    pass


class Session:
    workers = 0

    def __init__(self, folder, config, reply, replay):
        self.folder, self.config, self.reply, self.replay = folder, config, reply, replay
        self.halt = threading.Event()
        self.initial_count = len(list((folder / "receipts").glob("*.json")))
        self.count, self.cached = self.initial_count, 0

    def ask(self, path, role, **data):
        instruction = SYSTEM[role]
        if role in AUTHOR:
            instruction += "\n" + DOMAINS.get(
                data["domain"], "Require a verifiable written answer."
            )
        request = dict(
            role=role,
            language=self.config["language"],
            instruction=instruction,
            fields=field_types(role),
            inputs=data,
        )
        rid = sha([self.config["seed"], path, request])
        packet = dict(request_id=rid, **request)
        ticket = self.folder / "requests" / (rid + ".json")
        receipt = self.folder / "receipts" / (rid + ".json")
        freeze(ticket, encode(packet), self.replay)
        if receipt.exists():
            stored = json.loads(receipt.read_bytes())
            need(stored["checksum"] == sha([packet, stored["items"]]), "changed receipt")
            self.cached += 1
            return parse(role, encode({"items": stored["items"]}), data)
        need(not self.replay, "incomplete run")
        if self.reply is None:
            raise Waiting(encode(dict(request=str(ticket), role=role, completed=self.count)))
        reply = self.reply
        need(
            isinstance(reply, dict)
            and set(reply) == {"request_id", "items"}
            and reply["request_id"] == rid,
            "reply does not match the current request",
        )
        value = parse(role, encode({"items": reply["items"]}), data)
        freeze(receipt, encode(dict(items=reply["items"], checksum=sha([packet, reply["items"]]))))
        self.count += 1
        self.reply = None
        return value


def main(argv=None):
    parser = argparse.ArgumentParser(description="CAPS Skill session")
    actions = parser.add_subparsers(dest="action", required=True)
    init = actions.add_parser("init")
    init.add_argument("dataset")
    init.add_argument("count", type=int)
    init.add_argument("--output", type=Path, required=True)
    init.add_argument("--holdout", type=Path)
    init.add_argument("--parents", type=int, default=1, choices=range(1, len(TYPES) + 1))
    init.add_argument("--children", type=int, default=1, choices=range(len(CHANGES) + 1))
    init.add_argument("--revisions", type=int, default=2, choices=range(3))
    init.add_argument("--language", default="English")
    step = actions.add_parser("step")
    step.add_argument("output", type=Path)
    group = step.add_mutually_exclusive_group()
    group.add_argument("--reply", type=Path)
    group.add_argument("--replay", action="store_true")
    args = parser.parse_args(argv)
    folder = args.output
    manifest = folder / "manifest.json"
    if args.action == "step":
        need(manifest.is_file(), "missing session")
    with exclusive(folder):
        if args.action == "init":
            need(not manifest.exists(), "use step to resume this session")
            need(args.count > 0 and text(args.language), "check count and language")
            sources, held = load(args.dataset, args.count, args.holdout)
            cfg = dict(
                mode="agent",
                author="author agent",
                review="review agent",
                language=args.language,
                ce=TYPES[: args.parents],
                cf=CHANGES[: args.children],
                revisions=args.revisions,
                implementation=skill_version(),
                seed=secrets.token_hex(16),
            )
            freeze(manifest, encode(dict(config=cfg, roots=sources, held=held)))
        state = json.loads(manifest.read_bytes())
        need(state["config"]["implementation"] == skill_version(), "session version changed")
        path = getattr(args, "reply", None)
        reply = json.loads(path.read_bytes()) if path else None
        need(not path or isinstance(reply, dict), "reply must be an object")
        session = Session(folder, state["config"], reply, getattr(args, "replay", False))
        try:
            summary = run(session, state["roots"], state["held"])
        except Waiting as wait:
            print(wait)
            return 0
        need(session.reply is None, "session complete, unexpected reply")
        print(
            encode(dict(summary=str(folder / "summary.json"), CE=summary["CE"], CF=summary["CF"]))
        )
        return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (ValueError, RuntimeError, OSError, KeyError) as error:
        sys.exit(f"CAPS stopped: {error}")
