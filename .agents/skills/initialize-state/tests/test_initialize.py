import hashlib
import json
import shutil
import subprocess
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "common"))
from test_support import add_skill_paths, create_workspace

add_skill_paths("initialize-state")
import initialize


class InitializationTests(unittest.TestCase):
    def setUp(self):
        create_workspace(self)
        self.skill = Path(".agents/skills/example/SKILL.md")
        self.skill.parent.mkdir(parents=True)
        for path in (self.skill, Path("AGENTS.md"), Path("CLAUDE.md"), Path("SPEC.md")):
            path.write_bytes(b"example\r\n")

    def test_new_project(self):
        initialize.initialize()
        state = json.loads(Path(".project/state.json").read_bytes())
        self.assertIsNone(json.loads(Path(".project/active.json").read_bytes()))
        self.assertEqual(state["requirements"], {})
        self.assertEqual(state["milestones"], [])
        self.assertNotIn("entry", state["governance_revisions"])
        expected = hashlib.sha256(self.skill.read_bytes()).hexdigest()
        self.assertEqual(state["governance_revisions"][self.skill.as_posix()], expected)
        self.assertEqual(state["spec_revision"], expected)

    def test_existing_records(self):
        Path(".project").mkdir()
        active = Path(".project/active.json")
        active.write_text("interrupted")
        with self.assertRaisesRegex(ValueError, "reconcile"):
            initialize.initialize()
        self.assertEqual(active.read_text(), "interrupted")
        self.assertFalse(Path(".project/state.json").exists())

    def test_missing_authority(self):
        Path("SPEC.md").unlink()
        with self.assertRaises(FileNotFoundError):
            initialize.initialize()
        self.assertFalse(Path(".project").exists())

    def test_symlink(self):
        self.skill.with_name("link").symlink_to(self.skill.resolve())
        with self.assertRaisesRegex(ValueError, "symlink"):
            initialize.initialize()
        self.assertFalse(Path(".project").exists())

    def test_cli_rejects_another_workspace(self):
        result = subprocess.run([sys.executable, initialize.__file__], capture_output=True, text=True)
        self.assertIn("repository root", result.stderr)
        self.assertNotEqual(result.returncode, 0)
        self.assertFalse(Path(".project").exists())

    def test_cli_reports_invalid_initial_records(self):
        script = Path(initialize.__file__)
        shutil.copytree(script.parents[3], ".agents", dirs_exist_ok=True)
        script = script.relative_to(script.parents[4])
        path = Path("state.schema.json")
        original = path.read_bytes()
        for target in ("state", "checkpoint"):
            with self.subTest(target=target):
                schema = json.loads(original)
                record = schema if target == "state" else schema["$defs"]["ExecutionCheckpoint"]
                record["const"] = "rejected initial record"
                path.write_text(json.dumps(schema))
                result = subprocess.run(
                    [sys.executable, "-B", script], capture_output=True, text=True)
                self.assertEqual(result.returncode, 2)
                self.assertIn("rejected initial record", result.stderr)
                self.assertNotIn("Traceback", result.stderr)
                self.assertFalse(Path(".project").exists())
