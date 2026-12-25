"""Persist a checkpoint for the selected task or a reviewed evidence record."""

import argparse
import sys
import tempfile
from pathlib import Path

if __name__ == "__main__":
    sys.dont_write_bytecode = True

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "validate-state/scripts"))
sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "common"))
from state_io import check_schema, encode
from validate import replay, validate

PROJECT = Path(".project")


def save(path, value):
    with tempfile.TemporaryDirectory(dir=PROJECT) as directory:
        pending = Path(directory) / path.name
        pending.write_text(encode(value))
        pending.replace(path)


def update(key=None, *, ref=None):
    tasks, active, validator, records = validate(retry=ref)
    if ref is None:
        if active:
            raise ValueError("a cycle is already active")
        if key not in tasks:
            raise ValueError(f"unknown task: {key}")
        if tasks[key]["blocker"]:
            raise ValueError(f"blocked task: {key}")
        for dependency in tasks[key]["dependencies"]:
            required = tasks[dependency]
            if required["blocker"] or not replay(dependency, required["evidence"], records).verified:
                raise ValueError(f"unverified dependency: {dependency}")
        refs = []
    elif active:
        key = active["task"]
        refs = [*active["evidence"], ref]
    else:
        # Validation confirmed the task already contains this closure.
        save(PROJECT / "active.json", None)
        validate()
        return

    definitions = validator.schema["$defs"]
    task = tasks[key]
    history = task["evidence"] + refs
    updated = dict(task, evidence=history)
    check_schema(validator.evolve(schema=definitions["Task"]), updated)
    result = replay(key, refs, records, active["cycle"]) if active else replay(key, history, records)
    closed = active and result.cycle > active["cycle"]
    checkpoint = None if closed else dict(
        task=key, cycle=result.cycle, phase=result.phase, evidence=refs,
        baseline_revision=None if result.phase == "baseline" else result.baseline_revision)
    check_schema(validator.evolve(schema=definitions["ExecutionCheckpoint"]), checkpoint)
    if closed:
        save(PROJECT / "tasks" / f"{key}.json", updated)
    save(PROJECT / "active.json", checkpoint)
    validate()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    action = parser.add_mutually_exclusive_group(required=True)
    action.add_argument("--start", metavar="TASK")
    action.add_argument("--record", metavar="EVIDENCE")
    args = parser.parse_args()
    try:
        update(args.start, ref=args.record)
    except (OSError, ValueError) as error:
        parser.error(str(error))
