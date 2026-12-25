import json
import sys
import unittest
from unittest.mock import patch
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "common"))
from test_support import add_skill_paths, create_project, create_task, write_evidence

add_skill_paths("checkpoint", "initialize-state")
import checkpoint


class CheckpointTests(unittest.TestCase):
    def setUp(self):
        self.task = create_project(self)
        self.active = Path(".project/active.json")

    def test_cycle(self):
        checkpoint.update("T-001")
        refs = []
        for phase, actual in [("baseline", "fail"), ("baseline", "pass"), ("red", "fail"),
                              ("green", "pass"), ("refactor", "pass"), ("verify", "pass")]:
            active = json.loads(self.active.read_bytes())
            self.assertEqual(active["phase"], phase)
            self.assertEqual(active["evidence"], refs)
            refs.append(write_evidence(phase, actual))
            checkpoint.update(ref=refs[-1])
        self.assertIsNone(json.loads(self.active.read_bytes()))
        self.assertEqual(json.loads(self.task.read_bytes())["evidence"], refs)
        checkpoint.update("T-001")
        self.assertEqual(json.loads(self.active.read_bytes())["cycle"], 2)

    def test_retry_interrupted_closure(self):
        checkpoint.update("T-001")
        for phase in ("baseline", "red", "green", "refactor"):
            checkpoint.update(ref=write_evidence(phase, "fail" if phase == "red" else "pass"))
        failed = write_evidence("verify", "fail")
        checkpoint.update(ref=failed)
        final = write_evidence("verify")
        save = checkpoint.save

        def interrupt(path, value):
            if path == self.active:
                raise InterruptedError
            save(path, value)

        with patch.object(checkpoint, "save", interrupt):
            with self.assertRaises(InterruptedError):
                checkpoint.update(ref=final)
        committed = self.task.read_bytes()
        self.assertEqual(json.loads(committed)["evidence"][-2:], [failed, final])
        with self.assertRaisesRegex(ValueError, f"retry checkpoint --record {final}"):
            checkpoint.validate()
        with self.assertRaises(ValueError):
            checkpoint.update(ref=failed)
        self.assertIsNotNone(json.loads(self.active.read_bytes()))
        checkpoint.update(ref=final)
        self.assertEqual(self.task.read_bytes(), committed)
        self.assertIsNone(json.loads(self.active.read_bytes()))
        checkpoint.validate()

    def test_reject_overwrite_and_skipped_phase(self):
        checkpoint.update("T-001")
        original = self.active.read_bytes()
        with self.assertRaisesRegex(ValueError, "active"):
            checkpoint.update("T-001")
        with self.assertRaisesRegex(ValueError, "phase"):
            checkpoint.update(ref=write_evidence("green"))
        self.assertEqual(self.active.read_bytes(), original)

    def test_blocker(self):
        task = json.loads(self.task.read_bytes())
        task["blocker"] = dict(reason="Unavailable", next_action="Retry")
        self.task.write_text(json.dumps(task))
        with self.assertRaisesRegex(ValueError, "blocked"):
            checkpoint.update("T-001")
        self.assertIsNone(json.loads(self.active.read_bytes()))

    def test_duplicate_attempt(self):
        checkpoint.update("T-001")
        ref = write_evidence("baseline", "fail")
        checkpoint.update(ref=ref)
        original = self.active.read_bytes()
        with self.assertRaisesRegex(ValueError, "non-unique"):
            checkpoint.update(ref=ref)
        self.assertEqual(self.active.read_bytes(), original)

    def test_dependency(self):
        task = json.loads(self.task.read_bytes())
        self.task.with_name("T-002.json").write_text(json.dumps(task))
        task["dependencies"] = ["T-002"]
        self.task.write_text(json.dumps(task))
        with self.assertRaisesRegex(ValueError, "dependency"):
            checkpoint.update("T-001")
        self.assertIsNone(json.loads(self.active.read_bytes()))

    def test_dependency_requires_successful_verify(self):
        create_task("T-002", dependencies=["T-001"])
        failed = write_evidence("baseline", "fail")
        create_task("T-001", evidence=[failed])
        with self.assertRaisesRegex(ValueError, "unverified dependency: T-001"):
            checkpoint.update("T-002")
        self.assertIsNone(json.loads(self.active.read_bytes()))

        checkpoint.update("T-001")
        for phase in ("baseline", "red", "green", "refactor", "verify"):
            checkpoint.update(ref=write_evidence(phase, "fail" if phase == "red" else "pass"))
        checkpoint.update("T-002")
        self.assertEqual(json.loads(self.active.read_bytes())["task"], "T-002")
