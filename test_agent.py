import contextlib
import io
import json
import tempfile
import unittest
from pathlib import Path

import agent
from caps.datasets import load, rows
from export import export
from test_api import fake


class SkillSession(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.path = Path(tmp.name)
        self.folder = self.path / "session"
        self.source = self.path / "source.json"
        self.reply = self.path / "reply.json"
        self.target = self.path / "train.jsonl"
        self.source.write_text(
            json.dumps(dict(source_id="demo", split="train", question="Find the sum."))
        )

    def invoke(self, *args):
        with contextlib.redirect_stdout(io.StringIO()) as out:
            self.assertEqual(agent.main(list(map(str, args))), 0)
        return json.loads(out.getvalue())

    def finish(self, *args):
        status = self.invoke("init", self.source, 1, "--output", self.folder, *args)
        roles = []
        while "request" in status:
            self.assertLess(len(roles), 20)
            packet = json.loads(Path(status["request"]).read_bytes())
            role = packet["role"]
            roles.append(role)
            if role == "blind":
                self.assertEqual(set(packet["inputs"]), {"question"})
            reply = fake(role, packet["inputs"])
            reply["request_id"] = packet["request_id"]
            self.reply.write_text(json.dumps(reply))
            status = self.invoke("step", self.folder, "--reply", self.reply)
        self.assertEqual(len(roles), 15)
        self.assertEqual(status, self.invoke("step", self.folder, "--replay"))
        return status

    def test_skill_and_training(self):
        report = self.finish()
        self.assertEqual((report["CE"]["accepted"], report["CF"]["accepted"]), (1, 1))
        self.assertEqual(export(self.folder, self.target), 2)
        for item in rows(self.target):
            self.assertEqual([t["role"] for t in item["messages"]], ["user", "assistant"])
        with self.assertRaises(ValueError):
            export(self.folder, self.target)

    def test_holdout_excludes_family(self):
        holdout = self.path / "held.json"
        holdout.write_text(json.dumps(dict(question="Other text", source_id="demo")))
        self.finish("--holdout", holdout)
        self.assertEqual(export(self.folder, self.target), 0)

    def test_similar_root_is_reserved(self):
        q = "Investments within a single period have a common rate of return. Compute the value."
        self.source.write_text(json.dumps(dict(source_id="demo", split="train", question=q)))
        held = self.path / "held.json"
        held.write_text(json.dumps(dict(question=q + "!")))
        self.assertEqual(load(str(self.source), 1, held)[0][0]["split"], "test")

    def test_reject_wrong_reply(self):
        ticket = self.invoke("init", "demo", 1, "--output", self.folder)
        self.reply.write_text(json.dumps(dict(request_id="different", items=[])))
        with self.assertRaises(ValueError):
            self.invoke("step", self.folder, "--reply", self.reply)
        self.assertEqual(self.invoke("step", self.folder), ticket)
        with self.assertRaises(ValueError):
            self.invoke("step", self.folder, "--replay")

    def test_changed_receipt_or_answer(self):
        self.finish()
        receipt = next((self.folder / "receipts").glob("*.json"))
        receipt.write_text(json.dumps(dict(items=[], checksum="invalid")))
        with self.assertRaises(ValueError):
            self.invoke("step", self.folder, "--replay")
        data = self.folder / "accepted.jsonl"
        data.write_bytes(data.read_bytes().replace(b"valid answer", b"other answer"))
        with self.assertRaises(ValueError):
            export(self.folder, self.target)
        self.assertFalse(self.target.exists())

    def test_incomplete_session_cannot_export(self):
        self.invoke("init", self.source, 1, "--output", self.folder)
        with self.assertRaises(FileNotFoundError):
            export(self.folder, self.target)
        self.assertFalse(self.target.exists())
