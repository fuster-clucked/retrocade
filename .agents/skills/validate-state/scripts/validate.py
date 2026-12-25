"""Validation of execution state."""

import graphlib
import sys
from functools import cache
from pathlib import Path
from typing import NamedTuple

if __name__ == "__main__":
    sys.dont_write_bytecode = True

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "common"))
from state_io import check_schema, digest, load_validator, parse, repository_root, skill_files


def contained(path, directory):
    resolved = path.resolve()
    if not resolved.is_relative_to(directory):
        raise ValueError(f"outside {directory}: {path}")
    return resolved


def validate(*, retry=None):
    root = repository_root()
    project = contained(Path(".project"), root / ".project")

    def read(path):
        return parse(contained(path, project).read_bytes())

    state = read(project / "state.json")
    validator = load_validator()
    schema = validator.schema

    def check(name, value):
        check_schema(validator.evolve(schema=schema["$defs"][name]), value)
        return value

    check_schema(validator, state)
    validate_revisions(state, root)
    active = check("ExecutionCheckpoint", read(project / "active.json"))
    if retry is not None and active is None:
        raise ValueError("no active cycle")
    tasks = load_tasks(project / "tasks", read, check)
    validate_graph(state, active, tasks)
    validate_decisions(state["requirements"], read, check)

    record_schema = validator.evolve(schema=schema["$defs"]["EvidenceRecord"])

    @cache
    def records(key, ref):
        return read_record(key, ref, record_schema)

    verified = {}
    for key, task in tasks.items():
        cycle, refs = validate_history(key, task["evidence"], records)
        for ref in refs:
            verified[ref] = task["criteria"]
        if active and active["task"] == key:
            if recover_interrupted_closure(task["evidence"], active, records, retry):
                active = None
            else:
                validate_history(key, active["evidence"], records, cycle, active)
    validate_claims(state, verified)
    return tasks, active, validator, records


def recover_interrupted_closure(history, active, records, retry):
    """Recognize a task saved before its checkpoint could be cleared."""
    pending = active["evidence"]
    if active["phase"] != "verify" or not pending or not history:
        return False

    start = len(history) - len(pending) - 1
    if start < 0 or history[start:-1] != pending:
        return False

    key = active["task"]
    cycle, _ = validate_history(key, history[:start], records)
    validate_history(key, pending, records, cycle, active)
    final = history[-1]
    if retry != final:
        raise ValueError(f"interrupted closure: retry checkpoint --record {final}")
    return True


def load_tasks(directory, read, check):
    if not directory.exists():
        return {}
    contained(directory, directory)
    tasks = {}
    for path in sorted(directory.iterdir()):
        if path.suffix != ".json" or path.is_symlink():
            raise ValueError(f"invalid task file: {path}")
        key = check("TaskId", path.stem)
        tasks[key] = check("Task", read(path))
    return tasks


def validate_revisions(state, root):
    revisions = {"SPEC.md": state["spec_revision"], **state["governance_revisions"]}
    entry = revisions.pop("entry", None)
    recorded = {name for name in revisions if name.startswith(".agents/")}
    current = {path.as_posix() for path in skill_files()}
    if current - recorded:
        raise ValueError(f"unexpected skill file: {min(current - recorded)}")
    if recorded - current:
        raise ValueError(f"missing skill file: {min(recorded - current)}")
    for name, expected in revisions.items():
        if digest(Path(name).read_bytes()) != expected:
            raise ValueError(f"revision mismatch for {name}")
    if entry:
        path = Path(entry["path"])
        if path.is_absolute() or ".." in path.parts:
            raise ValueError("invalid entry path")
        if digest(contained(path, root).read_bytes()) != entry["hash"]:
            raise ValueError(f"revision mismatch for {path}")


def validate_decisions(requirements, read, check):
    decisions = graphlib.TopologicalSorter()
    paths = set()
    for path in Path(".project/decisions").glob("*.json"):
        decision = check("DecisionRecord", read(path))
        paths.add(str(path))
        decisions.add(str(path), *decision["supersedes"])
        if decision["id"] != path.stem:
            raise ValueError(f"decision {decision['id']} does not match {path.name}")
    for ref in decisions.static_order():
        if ref not in paths:
            raise ValueError(f"unknown decision: {ref}")
    for requirement in requirements.values():
        if "exception" in requirement and requirement["exception"] not in paths:
            raise ValueError(f"unknown decision: {requirement['exception']}")


def validate_claims(state, verified):
    for name, requirement in state["requirements"].items():
        for code, criterion in requirement["criteria"].items():
            for ref in criterion["evidence"]:
                if f"{name}/{code}" not in verified.get(ref, ()):
                    raise ValueError(f"invalid verification link: {ref}")


def read_record(key, ref, records):
    record = parse(evidence_file(ref).read_bytes())
    check_schema(records, record)
    evidence_file(record["output_ref"])
    if record["task"] != key:
        raise ValueError(f"wrong evidence owner for {ref}")
    if record["method"] == "command":
        result = "pass" if record["exit_code"] == 0 else "fail"
        if result != record["actual_result"]:
            raise ValueError(f"exit code contradicts result for {ref}")
    return record


class ReplayResult(NamedTuple):
    verified: list[str]
    cycle: int
    phase: str
    baseline_revision: str | None


def replay(key, references, records, cycle=1) -> ReplayResult:
    next_phase = {"baseline": "red", "red": "green", "green": "refactor",
                  "refactor": "verify", "verify": "baseline"}
    phase = "baseline"
    baseline = None
    verified = []
    for ref in references:
        record = records(key, ref)
        if record["cycle"] != cycle or record["phase"] != phase:
            raise ValueError(f"unexpected phase for {ref}")
        if record["actual_result"] != record["expected_result"]:
            continue
        if phase == "baseline":
            baseline = record["revision"]
        elif phase == "verify":
            verified.append(ref)
            cycle += 1
        phase = next_phase[phase]
    return ReplayResult(verified, cycle, phase, baseline)


def validate_history(key, references, records, cycle=1, active=None):
    result = replay(key, references, records, cycle)
    if active:
        if (active["cycle"] != result.cycle
                or active["phase"] != result.phase
                or active["baseline_revision"] != result.baseline_revision):
            raise ValueError(f"inconsistent checkpoint for {key}")
    elif result.phase != "baseline":
        raise ValueError(f"incomplete phase sequence for {key}")
    return result.cycle, result.verified


def validate_graph(state, active, tasks):
    milestones = state["milestones"]
    if len({item["id"] for item in milestones}) != len(milestones):
        raise ValueError("duplicate milestone")
    if active and active["task"] not in tasks:
        raise ValueError("unknown active task")
    criteria = {
        f"{key}/{criterion}"
        for key, requirement in state["requirements"].items()
        for criterion in requirement["criteria"]
    }
    for item in [*milestones, *tasks.values()]:
        for ref in item["criteria"]:
            if ref not in criteria:
                raise ValueError(f"unknown criterion {ref}")
    graph = graphlib.TopologicalSorter()
    for key, task in tasks.items():
        for dependency in task["dependencies"]:
            if dependency not in tasks:
                raise ValueError(f"unknown dependency {dependency}")
        graph.add(key, *task["dependencies"])
    graph.prepare()


def evidence_file(ref):
    path = contained(Path(ref), Path.cwd() / ".project/evidence")
    if not path.is_file():
        raise ValueError(f"missing evidence file: {ref}")
    return path


if __name__ == "__main__":
    try:
        validate()
    except (OSError, ValueError) as error:
        raise SystemExit(str(error)) from error
