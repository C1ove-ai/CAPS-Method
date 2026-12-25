import contextlib
import io
import json
import os
import sqlite3
import tempfile
import threading
import time
import unittest
from collections import Counter
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from unittest.mock import patch

import api as run
from export import export
from urllib.parse import urlunsplit
from secrets import token_hex
from caps.client import Client, Endpoint, endpoints
from caps.datasets import Screen, load
from caps.pipeline import decide
from caps.common import sha
from caps.prompts import AUTHOR, BOOL, FIELDS, TRI, parse

EXAMPLE = "demo"
SECRET = token_hex(24)
REVIEW = token_hex(24)


def fake(role, data):
    ids = data.get("slots", {"task": None})
    items = []
    for ident in ids:
        row = {k: True if k in BOOL | TRI else "record" for k in FIELDS[role].split()}
        row["id"] = ident
        if role in {"ce_plan", "repair"}:
            row.update(operation="solve " + ident, positive="True?", negative="False?")
            if role == "repair":
                row["operation"] = data["plan"]["operation"]
        if role == "cf_plan":
            row.update(
                old="before", new="after " + ident, relation="change", parent_fp=data["parent_fp"]
            )
        if role.endswith("_write"):
            plan = data["plan"]
            q = (
                "Parent " + plan["operation"]
                if role == "ce_write"
                else data["parent"]["question"] + " child " + plan["new"]
            )
            row.update(question=q, answer="valid answer", weak="invalid answer")
        if role in ("grade", "arbitrate"):
            row.update(
                {f"correct_{i}": a == "valid answer" for i, a in enumerate(data["submissions"])}
            )
        if role == "probe":
            row["other_error"] = False
            for j, claim in enumerate(data["statements"]):
                row[f"gold_{j}"] = claim == "True?"
                for i, ans in enumerate(data["submissions"]):
                    row[f"a{i}_{j}"] = (claim == "True?") == (ans == "valid answer")
        if role.endswith("_review"):
            row["dispute"] = False
        items.append(row)
    return {"items": items}


class LocalAPI:
    def __init__(self):
        self.answer = fake
        self.lock = threading.Lock()
        self.active = Counter()
        self.peak = Counter()
        self.calls = []
        self.gates = {}
        api = self

        class Handler(BaseHTTPRequestHandler):
            def do_POST(self):
                auth = self.headers.get("Authorization")
                payload = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
                system, user = payload["messages"]
                role = system["content"].splitlines()[0].removeprefix("CAPS/")
                data = json.loads(user["content"])
                with api.lock:
                    api.calls.append((role, data, payload, self.path, auth))
                    api.active[auth] += 1
                    api.peak[auth] = max(api.peak[auth], api.active[auth])
                try:
                    gate = api.gates.get(role)
                    if gate:
                        with gate:
                            gate.wait_for(lambda: api.peak[auth] >= api.target, timeout=4)
                            gate.notify_all()
                    time.sleep(0.002)
                    reply = api.answer(role, data)
                    choice = dict(finish_reason="stop", message=dict(content=json.dumps(reply)))
                    body = json.dumps(dict(model=payload["model"], choices=[choice])).encode()
                finally:
                    with api.lock:
                        api.active[auth] -= 1
                self.send_response(200)
                self.send_header("Content-Length", str(len(body)))
                self.end_headers()
                self.wfile.write(body)

            def log_message(self, *args):
                pass

        self.server = ThreadingHTTPServer(("localhost", 0), Handler)
        self.url = urlunsplit(
            ("http", f"{self.server.server_address[0]}:{self.server.server_port}", "/v1", "", "")
        )
        self.thread = threading.Thread(target=self.server.serve_forever, args=(0.025,), daemon=True)
        self.thread.start()

    def close(self):
        self.server.shutdown()
        self.thread.join()
        self.server.server_close()


class Workflow(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.out = Path(self.tmp.name) / "batch"
        self.local = LocalAPI()
        self.addCleanup(self.local.close)
        self.env = patch.dict(
            os.environ, {"CAPS_ENDPOINT": self.local.url, "CAPS_TOKEN": SECRET}, clear=True
        )
        self.env.start()
        self.addCleanup(self.env.stop)
        self.args = [EXAMPLE, "1", "writer", "reviewer"]
        self.small = ["--parents", "1", "--children", "1", "--revisions", "0"]

    def invoke(self, *args):
        with contextlib.redirect_stdout(io.StringIO()):
            return run.main([*self.args, *args, "--output", str(self.out)])

    def rows(self, name):
        return [json.loads(t) for t in (self.out / (name + ".jsonl")).read_bytes().splitlines()]

    def test_full_http_and_replay(self):
        self.local.target = 5
        self.local.gates = {"ce_write": threading.Condition()}
        self.assertEqual(self.invoke(), 0)
        self.assertEqual(len(self.local.calls), 435)
        self.assertEqual(export(self.out, self.out / "train.jsonl"), 0)
        self.assertEqual(self.local.peak, {"Bearer " + SECRET: 5})
        self.assertEqual(len(self.rows("public")), 72)
        self.assertTrue(all(set(row) == {"task_id", "question"} for row in self.rows("public")))
        accepted = self.rows("accepted")
        parents = {r["task_id"] for r in accepted if r["generation"]["stage"] == "derivation"}
        self.assertEqual(len(parents), 8)
        children = [r for r in accepted if r["generation"]["stage"] == "fuzz"]
        self.assertEqual(Counter(r["parent_task_id"] for r in children), {p: 8 for p in parents})
        for row in self.rows("decisions"):
            self.assertEqual(row["signature"], [1, 1, 0, 1])
            self.assertTrue(row["J"] and row["G"])
        self.assertEqual(self.local.calls[0][0], "source")
        for role, data, payload, path, auth in self.local.calls:
            self.assertEqual(path, "/v1/chat/completions")
            self.assertEqual([m["role"] for m in payload["messages"]], ["system", "user"])
            self.assertEqual(auth, "Bearer " + SECRET)
            self.assertEqual(payload["model"], "writer" if role in AUTHOR else "reviewer")
            if role == "blind":
                self.assertEqual(set(data), {"question"})
            if role == "source":
                self.assertEqual(set(data), {"question", "materials"})
            if role == "grade":
                self.assertEqual(set(data), {"question", "submissions"})
            if role == "probe":
                self.assertEqual(set(data), {"question", "submissions", "statements"})
            if role == "state":
                self.assertEqual(set(data), {"question", "answer", "focus"})
            if role == "ce_write":
                self.assertEqual(set(data), {"source", "domain", "plan", "feedback"})
        for f in self.out.rglob("*"):
            if f.is_file():
                self.assertNotIn(SECRET.encode(), f.read_bytes())
                self.assertNotIn(self.local.url.encode(), f.read_bytes())
        os.environ.clear()
        self.assertEqual(self.invoke("--replay"), 0)
        self.assertEqual(len(self.local.calls), 435)

    def test_two_api_keys_and_override(self):
        self.local.target = 2
        self.local.gates = {role: threading.Condition() for role in ("ce_write", "blind")}
        os.environ["CAPS_REVIEW_TOKEN"] = REVIEW
        self.assertEqual(self.invoke("2", "--children", "0"), 0)
        self.assertEqual(self.local.peak, {"Bearer " + SECRET: 2, "Bearer " + REVIEW: 2})
        self.assertEqual(len(self.local.calls), 43)
        for role, _, _, _, auth in self.local.calls:
            self.assertEqual(auth, "Bearer " + (SECRET if role in AUTHOR else REVIEW))

    def test_stop_budget_resume_and_drift(self):
        with self.assertRaisesRegex(ValueError, "max-calls"):
            self.invoke(*self.small, "--max-calls", "4")
        self.assertEqual(len(self.local.calls), 4)
        self.assertEqual(self.invoke(*self.small), 0)
        self.assertEqual(len(self.local.calls), 15)
        self.assertEqual(self.invoke(*self.small), 0)
        with self.assertRaisesRegex(ValueError, "frozen"):
            self.invoke(*self.small, "--language", "Chinese")
        with contextlib.closing(sqlite3.connect(self.out / "calls.sqlite")) as db:
            db.execute("UPDATE calls SET response=NULL WHERE name='R00001/source/0'")
            db.commit()
        with self.assertRaisesRegex(ValueError, "unresolved"):
            self.invoke(*self.small)
        self.assertEqual(len(self.local.calls), 15)

    def test_failed_source_or_parent_never_branches(self):
        for failed in ("certify", "ce_review"):
            self.out = Path(self.tmp.name) / failed

            def reject(role, data):
                result = fake(role, data)
                if role == failed:
                    result["items"][0]["valid" if failed == "certify" else "source_ok"] = False
                return result

            self.local.answer = reject
            self.assertEqual(self.invoke(*self.small), 0)
            self.assertFalse(self.rows("public"))
            self.assertEqual(export(self.out, self.out / "train.jsonl"), 0)
            self.assertNotIn("cf_plan", [c[0] for c in self.local.calls])
            if failed == "certify":
                self.assertEqual(len(self.local.calls), 2)

    def test_child_retry_reuses_frozen_intervention_and_arbitrates(self):
        count = Counter()

        def dispute(role, data):
            count[role] += 1
            out = fake(role, data)
            if role == "cf_review" and count[role] == 1:
                out["items"][0]["faithful"] = False
            if role == "ce_review":
                out["items"][0]["dispute"] = True
            return out

        self.local.answer = dispute
        self.assertEqual(self.invoke("--parents", "1", "--children", "1"), 0)
        self.assertEqual([r["J"] for r in self.rows("decisions")], [True, False, True])
        self.assertEqual(
            [count[k] for k in ("arbitrate", "blind", "state", "cf_plan")], [1, 3, 4, 1]
        )
        children = [d for role, d, *_ in self.local.calls if role == "cf_write"]
        self.assertEqual(children[0]["plan"], children[1]["plan"])
        self.assertEqual(children[0]["parent"], children[1]["parent"])
        self.assertTrue(children[1]["feedback"])
        arb = next(d for role, d, *_ in self.local.calls if role == "arbitrate")
        self.assertEqual(set(arb), {"question", "submissions", "blind"})

    def test_invalid_json_shape_is_technical(self):
        self.local.answer = lambda role, data: {} if role == "blind" else fake(role, data)
        self.assertEqual(self.invoke(*self.small), 2)
        self.assertEqual(self.rows("decisions")[0]["status"], "technical")
        self.assertFalse(self.rows("accepted"))
        self.assertEqual(sum(c[0] == "blind" for c in self.local.calls), 2)

    def test_screen_and_repair(self):
        hold = Path(self.tmp.name) / "held.json"
        hold.write_text(json.dumps(dict(source_id="demo-01", question="Parent solve 1")))
        self.assertEqual(
            self.invoke("--parents", "1", "--children", "1", "--holdout", str(hold)), 0
        )
        self.assertEqual(len(self.rows("decisions")), 3)
        self.assertTrue(all(r["split"] == "test" and not r["G"] for r in self.rows("decisions")))
        self.assertEqual(sum(c[0] == "repair" for c in self.local.calls), 2)
        self.assertFalse(self.rows("accepted"))


class Contracts(unittest.TestCase):
    def test_refused_call_can_resume_after_auth_fix(self):
        cfg = {"author": "writer", "review": "reviewer", "language": "English"}
        route = {"review": Endpoint("review", SECRET)}
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder)
            replies = iter(
                [dict(http=401), dict(finish="stop", content=json.dumps(fake("blind", {})))]
            )

            def submit(*_):
                return next(replies)

            with contextlib.closing(Client(path, cfg, route, 1, transport=submit)) as api:
                with self.assertRaisesRegex(RuntimeError, "401"):
                    api.ask("slot", "blind", question="question")
            for replay in (False, True):
                with contextlib.closing(
                    Client(
                        path,
                        cfg,
                        {"review": Endpoint(sha("review"), "")} if replay else route,
                        1,
                        replay=replay,
                        transport=submit,
                    )
                ) as api:
                    api.ask("slot", "blind", question="question")
                    self.assertEqual(api.count, 2)
                    self.assertEqual(api.initial_count, api.cached)

    def test_screen_ownership_and_holdout(self):
        screen = Screen([], ["This is the text of a historical test problem with many words."])
        self.assertIsNone(screen.check("A", "Different problem"))
        self.assertIsNone(screen.check("A", "Different problem"))
        self.assertTrue(screen.check("B", "different    PROBLEM").startswith("duplicate:"))
        self.assertTrue(
            screen.check(
                "C", "This is the text of a historical test problem with many words!"
            ).startswith("holdout:")
        )

    def test_preview_and_arguments(self):
        with contextlib.redirect_stdout(io.StringIO()) as out, patch.dict(
            os.environ, {}, clear=True
        ):
            self.assertEqual(run.main([EXAMPLE, "1", "writer", "reviewer", "--dry-run"]), 0)
        r = json.loads(out.getvalue())
        self.assertEqual((r["CE"], r["CF_if_all_CE_pass"], r["parallel_per_api"]), (8, 64, 5))
        self.assertEqual(r["calls_if_all_pass_first_try"], 435)
        with self.assertRaises(ValueError):
            load(EXAMPLE, 2)
        for pos in (1, 4):
            args = [EXAMPLE, "1", "writer", "reviewer", "5"]
            args[pos] = "0"
            with contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit):
                run.cli(args)

    def test_endpoint_safety(self):
        for scheme, host, query in (
            ("https", "user@host", ""),
            ("http", "remote", ""),
            ("https", "host", "x"),
        ):
            url = urlunsplit((scheme, host, "", query, ""))
            with self.assertRaises(ValueError):
                endpoints({"CAPS_ENDPOINT": url, "CAPS_TOKEN": SECRET})
        with self.assertRaises(ValueError):
            endpoints(
                {
                    "CAPS_ENDPOINT": urlunsplit(("https", "author", "", "", "")),
                    "CAPS_TOKEN": SECRET,
                    "CAPS_REVIEW_ENDPOINT": urlunsplit(("https", "review", "", "", "")),
                }
            )

    def test_gates_and_contract(self):
        review = fake("ce_review", {})["items"][0]
        packet = dict(
            statements=["True?", "False?"], submissions=["invalid answer", "valid answer"]
        )
        probe = fake("probe", packet)["items"][0]
        grade = fake("grade", packet)["items"][0]
        self.assertTrue(decide(grade, review, [0, 0], None, probe)["E"])
        probe.update(a0_0=None, a0_1=False)
        self.assertFalse(decide(grade, review, [0, 0], None, probe)["E"])
        grade["correct_0"] = True
        self.assertFalse(
            decide(grade, review, [0, 0], None, fake("probe", packet)["items"][0])["E"]
        )
        grade["correct_0"] = "false"
        with self.assertRaises(ValueError):
            parse("grade", json.dumps({"items": [grade]}), packet)
        data = dict(parent_fp="a", slots={"1": "aim"})
        with self.assertRaises(ValueError):
            parse("cf_plan", json.dumps(fake("cf_plan", data)), dict(data, parent_fp="b"))


if __name__ == "__main__":
    unittest.main()
