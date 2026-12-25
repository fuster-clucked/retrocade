"""Shared filesystem fixtures for the skill tests."""

import json
import sys
import tempfile
from contextlib import chdir
from pathlib import Path
from unittest.mock import patch


def add_skill_paths(*names):
    skills = Path(__file__).resolve().parents[1] / "skills"
    for name in names:
        sys.path.insert(0, str(skills / name / "scripts"))


def create_workspace(test):
    schema = Path("state.schema.json").read_bytes()
    directory = test.enterContext(tempfile.TemporaryDirectory())
    test.enterContext(chdir(directory))
    test.enterContext(patch("state_io.ROOT", Path.cwd()))
    Path("state.schema.json").write_bytes(schema)
    for name in ("AGENTS.md", "CLAUDE.md", "SPEC.md"):
        Path(name).touch()


def create_project(test, **task_overrides):
    import initialize

    create_workspace(test)
    initialize.initialize()
    path = Path(".project/state.json")
    state = json.loads(path.read_bytes())
    state["requirements"]["FR-001"] = dict(source="SPEC.md", criteria={
        "AC-001": dict(description="Example", evidence=[])})
    path.write_text(json.dumps(state))
    return create_task(**task_overrides)


def create_task(task_id="T-001", **overrides):
    path = Path(".project/tasks") / f"{task_id}.json"
    path.parent.mkdir(exist_ok=True)
    task = dict(title="Example", criteria=["FR-001/AC-001"], dependencies=[],
                acceptance=["Example"], evidence=[], blocker=None)
    task.update(overrides)
    path.write_text(json.dumps(task))
    return path


def write_evidence(phase, actual="pass", **overrides):
    folder = Path(".project/evidence")
    folder.mkdir(exist_ok=True)
    path = folder / f"{phase}-{actual}.json"
    output = path.with_suffix(".log")
    output.write_text(actual)
    record = dict(schema_version=1, task="T-001", cycle=1, phase=phase,
                  revision="1"*40, method="command", check="Example", command="example",
                  expected_result="fail" if phase == "red" else "pass",
                  actual_result=actual, exit_code=int(actual == "fail"),
                  detail="Example", output_ref=str(output), recorded_at="2026-01-01T00:00:00Z",
                  execution=dict(input_hashes={"example": "0"*64},
                                 tool_versions={"example": "1"}, elapsed_ms=1))
    record.update(overrides)
    path.write_text(json.dumps(record))
    return str(path)
