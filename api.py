import argparse
import json
import os
from pathlib import Path
import secrets
import sqlite3
import sys

from caps.client import Client, Endpoint, endpoints, exclusive
from caps.datasets import load
from caps.pipeline import ce_packet, freeze, run
from caps.prompts import messages
from caps.common import encode, need, sha, text, implementation, CHANGES, TYPES


def positive(s):
    n = int(s)
    if n < 1:
        raise argparse.ArgumentTypeError("positive integer required")
    return n


def cli(argv=None):
    p = argparse.ArgumentParser(description="CAPS prompt-driven API runner")
    p.add_argument("dataset", help="JSON, JSONL, a directory with sources.jsonl, or demo")
    p.add_argument("count", type=positive, help="number of sources, in file order")
    p.add_argument("author", help="author model identifier")
    p.add_argument("review", help="review model identifier")
    p.add_argument(
        "parallel", nargs="?", type=positive, default=5, help="concurrency per connection"
    )
    p.add_argument("--parents", type=int, default=len(TYPES), choices=range(1, len(TYPES) + 1))
    p.add_argument(
        "--children",
        type=int,
        default=len(CHANGES),
        choices=range(len(CHANGES) + 1),
        help="direct children per admitted parent, zero for CE alone",
    )
    p.add_argument(
        "--revisions", type=int, choices=range(3), default=2, help="revisions per slot, default 2"
    )
    p.add_argument("--language", default="English", help="question and answer language")
    p.add_argument("--holdout", type=Path, help="holdout JSONL or JSON")
    p.add_argument(
        "--max-calls", type=positive, help="total request cap including retries and prior calls"
    )
    p.add_argument("--output", type=Path, help="run directory")
    group = p.add_mutually_exclusive_group()
    group.add_argument(
        "--dry-run", action="store_true", help="preview counts and first design request offline"
    )
    group.add_argument("--replay", action="store_true", help="verify saved receipts offline")
    return p.parse_args(argv)


def main(argv=None):
    args = cli(argv)
    need(all(text(s) for s in (args.author, args.review, args.language)), "empty model or language")
    sources, held = load(args.dataset, args.count, args.holdout)
    cfg = dict(
        mode="api",
        protocol="caps-api-v1",
        author=args.author,
        review=args.review,
        language=args.language,
        ce=TYPES[: args.parents],
        cf=CHANGES[: args.children],
        revisions=args.revisions,
        sources=sha(sources),
        held=sha(held),
    )
    cfg["implementation"] = implementation("api")
    folder = args.output or Path("runs") / sha(cfg)[:16]
    n, m, c = args.count, args.parents, args.children
    estimate = dict(
        mode="API",
        sources=n,
        CE=n * m,
        CF_if_all_CE_pass=n * m * c,
        calls_if_all_pass_first_try=n * (3 + m * (5 + int(c > 0) + 6 * c)),
        max_calls=args.max_calls,
        parallel_per_api=args.parallel,
        test_sources=sum(s["split"] == "test" for s in sources),
        output=str(folder),
    )
    if args.dry_run:
        packet = ce_packet(sources[0], cfg["ce"])
        example = dict(
            model=args.author, stream=False, messages=messages("ce_plan", packet, args.language)
        )
        print(
            json.dumps(
                dict(**estimate, config=cfg, first_ce_request=example), ensure_ascii=False, indent=2
            )
        )
        return 0

    print(encode(estimate), flush=True)
    manifest = folder / "manifest.json"
    need(not args.replay or manifest.is_file(), "missing run directory")
    routes = None if args.replay else endpoints(os.environ)
    with exclusive(folder):
        if manifest.is_file():
            saved = json.loads(manifest.read_bytes())
            cfg["seed"] = saved["config"]["seed"]
            if args.replay:
                routes = {k: Endpoint(v, "") for k, v in saved["routes"].items()}
        else:
            cfg["seed"] = secrets.token_hex(16)
        identities = {k: ep.url if args.replay else sha(ep.url) for k, ep in routes.items()}
        freeze(manifest, encode(dict(config=cfg, routes=identities, roots=sources)), args.replay)
        api = Client(folder, cfg, routes, args.parallel, args.max_calls, replay=args.replay)
        try:
            result = run(api, sources, held)
            print(
                encode(
                    dict(
                        CE=result["CE"],
                        CF=result["CF"],
                        calls=api.count,
                        reused=api.cached,
                        technical=len(result["technical"]),
                        output=str(folder),
                    )
                )
            )
            return 2 if result["technical"] else 0
        finally:
            api.close()


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (ValueError, RuntimeError, OSError, sqlite3.Error) as exc:
        sys.exit(f"CAPS stopped: {exc}")
