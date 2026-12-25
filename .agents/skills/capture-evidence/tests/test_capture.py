import hashlib
import json
import subprocess
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "common"))
from test_support import add_skill_paths, create_project

add_skill_paths("capture-evidence", "checkpoint", "initialize-state")
import capture
import checkpoint


class CaptureTests(unittest.TestCase):
    def setUp(self):
        create_project(self)
        self.active = Path(".project/active.json")
        self.script = Path("check.py")
        self.script.write_text("import sys\nprint('check output')\nsys.exit(int(sys.argv[1]))\n")
        subprocess.run(["git", "init", "-q"], check=True)
        subprocess.run(["git", "add", "check.py"], check=True)
        subprocess.run(["git", "-c", "user.name=Test", "-c", "user.email=test@example.invalid",
                        "commit", "-qm", "Fixture"], check=True)

    def attempt(self, code=0):
        return capture.capture([sys.executable, "check.py", str(code)], "Example",
                               "Exercise the fixture", [self.script], [sys.executable])

    def test_capture_then_review(self):
        checkpoint.update("T-001")
        before = self.active.read_bytes()
        path, code = self.attempt()
        self.assertEqual(code, 0)
        self.assertEqual(before, self.active.read_bytes())
        record = json.loads(path.read_bytes())
        self.assertEqual(record["revision"], subprocess.check_output(
            ["git", "rev-parse", "HEAD"], text=True).strip())
        self.assertEqual(record["execution"]["input_hashes"],
                         {"check.py": hashlib.sha256(self.script.read_bytes()).hexdigest()})
        self.assertIn("Python", record["execution"]["tool_versions"][sys.executable])
        self.assertEqual(Path(record["output_ref"]).read_text(), "check output\n")
        checkpoint.update(ref=str(path))
        red, code = self.attempt(1)
        self.assertEqual(code, 1)
        self.assertEqual(json.loads(red.read_bytes())["expected_result"], "fail")
        checkpoint.update(ref=str(red))
        self.assertEqual(json.loads(self.active.read_bytes())["phase"], "green")

    def test_missing_cycle(self):
        with self.assertRaisesRegex(ValueError, "active"):
            self.attempt()

    def test_input_drift(self):
        checkpoint.update("T-001")
        self.script.write_text("raise AssertionError")
        with self.assertRaisesRegex(ValueError, "check.py"):
            self.attempt()
        self.assertFalse(Path(".project/evidence").exists())

    def test_retries(self):
        checkpoint.update("T-001")
        first, code = self.attempt(3)
        self.assertEqual(code, 3)
        original = first.read_bytes()
        checkpoint.update(ref=str(first))
        second, _ = self.attempt()
        self.assertNotEqual(first, second)
        self.assertEqual(first.read_bytes(), original)
        self.assertEqual(json.loads(second.read_bytes())["phase"], "baseline")

    def test_snapshot(self):
        checkpoint.update("T-001")
        self.script.write_text("print('snapshot')\n")
        subprocess.run(["git", "add", "check.py"], check=True)
        tree = subprocess.check_output(["git", "write-tree"], text=True).strip()
        path, _ = capture.capture([sys.executable, "check.py"], "Example", "Snapshot",
                                  [self.script], [sys.executable], tree)
        self.assertEqual(json.loads(path.read_bytes())["revision"], tree)

    def test_launch_failure(self):
        checkpoint.update("T-001")
        with self.assertRaises(FileNotFoundError):
            capture.capture(["./missing"], "Example", "Unavailable",
                            [self.script], [sys.executable])
        folder = Path(".project/evidence")
        self.assertIn("missing", next(folder.glob("*.log")).read_text())
        self.assertFalse(list(folder.glob("*.json")))
