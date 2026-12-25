import json
import subprocess
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "common"))
from test_support import add_skill_paths, create_project, create_task, write_evidence

add_skill_paths("resume-state", "checkpoint", "initialize-state")
import checkpoint
import resume


class ResumeTests(unittest.TestCase):
    def setUp(self):
        create_project(self, acceptance=["Observe the result"])
        subprocess.run(["git", "init", "-q"], check=True)
        create_task("T-002", acceptance=["Observe the result"],
                    blocker=dict(reason="Missing input", next_action="Restore input"))
        self.folder = Path(".project/evidence")
        self.folder.mkdir()

    def test_idle(self):
        Path("change.txt").touch()
        text = resume.summary()
        for value in ("No active", "change.txt", "T-002", "Missing input", "Restore input"):
            self.assertIn(value, text)

    def test_retry_and_pending_review(self):
        checkpoint.update("T-001")
        failed = write_evidence("baseline", "fail")
        checkpoint.update(ref=failed)
        pending = write_evidence("baseline", "pass")

        def snapshot():
            return {p: p.read_bytes() for p in Path(".project").rglob("*") if p.is_file()}

        before = snapshot()
        text = resume.summary()
        self.assertEqual(snapshot(), before)
        for value in ("T-001", "baseline", "Observe the result", failed, pending, "review"):
            self.assertIn(value, text)
        self.assertIn(f"Needs review: {pending}", text)
        self.assertIn(f"Unexpected: {failed}", text)
        self.assertIn(f"Latest: {failed}", text)
        self.assertNotIn("Next: red", text)

    def test_expected_red(self):
        checkpoint.update("T-001")
        checkpoint.update(ref=write_evidence("baseline", "pass"))
        red = write_evidence("red", "fail")
        checkpoint.update(ref=red)
        text = resume.summary()
        self.assertIn("green", text)
        self.assertIn(red, text)
        self.assertNotIn("Unexpected:", text)

    def test_invalid_checkpoint(self):
        Path(".project/active.json").write_text("{}")
        with self.assertRaises(ValueError):
            resume.summary()

    def test_interrupted_output(self):
        checkpoint.update("T-001")
        log = self.folder / "interrupted.log"
        log.write_text("partial")
        self.assertIn(f"Needs review: {log}", resume.summary())

    def test_unlinked_artifact_is_not_history(self):
        checkpoint.update("T-001")
        pending = write_evidence("baseline", "pass")
        text = resume.summary()
        self.assertIn(f"Needs review: {pending}", text)
        self.assertNotIn("Latest:", text)

    def test_latest_uses_timestamp_even_when_checkpoint_order_differs(self):
        checkpoint.update("T-001")
        newer = write_evidence("baseline", "fail", recorded_at="2026-01-01T00:01:00Z")
        checkpoint.update(ref=newer)
        checkpoint.update(ref=write_evidence("baseline", recorded_at="2026-01-01T01:00:00+01:00"))

        text = resume.summary()
        self.assertIn(f"Latest: {newer} (baseline fail)", text)
        self.assertIn("Next: red", text)
