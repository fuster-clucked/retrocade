import hashlib
import json
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "common"))
from test_support import add_skill_paths, create_workspace, write_evidence

add_skill_paths("validate-state")
import validate


class StateTests(unittest.TestCase):
    def write(self, path, value):
        Path(path).write_text(json.dumps(value))

    def setUp(self):
        create_workspace(self)
        Path(".project/tasks").mkdir(parents=True)
        hashes = {p.name: hashlib.sha256(p.read_bytes()).hexdigest()
                  for p in Path.cwd().iterdir() if p.is_file()}
        self.state = dict(schema_version=1, spec_revision=hashes.pop("SPEC.md"),
                          governance_revisions=hashes, milestones=[], requirements={
                              "FR-001": dict(source="SPEC.md", criteria={
                                  "AC-001": dict(description="Example", evidence=[])})})
        self.write(".project/state.json", self.state)
        self.task = dict(title="Example", criteria=["FR-001/AC-001"],
                         dependencies=[], acceptance=["Example"], evidence=[], blocker=None)
        self.file = Path(".project/tasks/T-001.json")
        self.write(self.file, self.task)
        self.active = dict(task="T-001", phase="baseline", cycle=1,
                           evidence=[], baseline_revision=None)
        self.write(".project/active.json", self.active)

    def test_split_state(self):
        validate.validate()
        self.file.unlink()
        with self.assertRaisesRegex(ValueError, "unknown active task"):
            validate.validate()

    def test_task_id(self):
        self.file.rename(self.file.with_name("bad.json"))
        with self.assertRaisesRegex(ValueError, "bad"):
            validate.validate()

    def test_task_schema(self):
        self.write(self.file, dict(self.task, done=True))
        with self.assertRaisesRegex(ValueError, "done"):
            validate.validate()

    def test_duplicate_key(self):
        self.file.write_text('{"title":1,"title":2}')
        with self.assertRaisesRegex(ValueError, "duplicate key"):
            validate.validate()

    def test_checkpoint(self):
        self.write(".project/active.json", dict(self.active, phase="green"))
        with self.assertRaisesRegex(ValueError, "checkpoint"):
            validate.validate()

    def test_dependency(self):
        self.write(self.file, dict(self.task, dependencies=["T-002"]))
        with self.assertRaisesRegex(ValueError, "unknown dependency"):
            validate.validate()

    def test_skill_file_set(self):
        skill = Path(".agents/skills/example/SKILL.md")
        skill.parent.mkdir(parents=True)
        skill.write_bytes(b"example")
        with self.assertRaisesRegex(ValueError, "unexpected.*SKILL.md"):
            validate.validate()

        self.state["governance_revisions"][skill.as_posix()] = hashlib.sha256(b"example").hexdigest()
        self.write(".project/state.json", self.state)
        validate.validate()

        skill.unlink()
        with self.assertRaisesRegex(ValueError, "missing.*SKILL.md"):
            validate.validate()

    def test_skill_symlink(self):
        Path(".agents").mkdir()
        Path(".agents/link").symlink_to(Path("SPEC.md").resolve())
        with self.assertRaisesRegex(ValueError, "symlink"):
            validate.validate()

    def test_entry(self):
        self.state["governance_revisions"]["entry"] = dict(path="run", hash="0"*64)
        self.write(".project/state.json", self.state)
        Path("run").touch()
        with self.assertRaisesRegex(ValueError, "revision mismatch"):
            validate.validate()

    def test_history(self):
        self.write(".project/active.json", None)
        self.write(self.file, dict(self.task, evidence=[".project/evidence/missing.json"]))
        with self.assertRaisesRegex(ValueError, "missing evidence"):
            validate.validate()

    def test_decision_chain(self):
        folder = Path(".project/decisions")
        folder.mkdir()
        record = dict(schema_version=1, id="D-001", title="Example", context="A",
                      decision="B", rationale="C", consequences="D", supersedes=[])
        path = folder / "D-001.json"
        self.write(path, record)
        validate.validate()
        self.write(path, dict(record, supersedes=[".project/decisions/D-002.json"]))
        with self.assertRaisesRegex(ValueError, "unknown decision"):
            validate.validate()
        self.write(path, dict(record, supersedes=[str(path)]))
        with self.assertRaisesRegex(ValueError, "cycle"):
            validate.validate()

    def test_failed_attempt(self):
        folder = Path(".project/evidence")
        folder.mkdir()
        output = folder / "run.log"
        output.touch()
        path = folder / "run.json"
        record = dict(schema_version=1, task="T-001", cycle=1, phase="baseline",
                      revision="1"*40, method="command", check="Example", command="false",
                      expected_result="pass", actual_result="fail", exit_code=1,
                      detail="Failed", output_ref=str(output), recorded_at="2026-01-01T00:00:00Z",
                      execution=dict(input_hashes={"example": "0"*64},
                                     tool_versions={"example": "1"}, elapsed_ms=1))
        self.write(path, record)
        self.write(".project/active.json", dict(self.active, evidence=[str(path)]))
        validate.validate()
        for changes, reason in [({"exit_code": 0}, "exit code"),
                                ({"task": "T-002"}, "owner"),
                                ({"phase": "green"}, "unexpected phase")]:
            self.write(path, dict(record, **changes))
            with self.assertRaisesRegex(ValueError, reason):
                validate.validate()

    def test_evidence_timestamp(self):
        for stamp in ("invalid", "2026-02-30T10:00:00Z", "2026-01-01T10:00:00"):
            with self.subTest(stamp=stamp):
                ref = write_evidence("baseline", "fail", recorded_at=stamp)
                self.write(".project/active.json", dict(self.active, evidence=[ref]))
                with self.assertRaisesRegex(ValueError, "date-time"):
                    validate.validate()
