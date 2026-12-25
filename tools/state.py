"""Validation of RetroCade execution state."""

import graphlib
import hashlib
import json
from pathlib import Path

from jsonschema import Draft202012Validator, ValidationError


def check_schema(validator, data):
    try:
        validator.validate(data)
    except ValidationError as error:
        raise ValueError(error.message) from error


def validate(state):
    schema = parse(Path("state.schema.json").read_bytes())
    validator = Draft202012Validator(schema)
    check_schema(validator, state)
    revisions = {"SPEC.md": state["spec_revision"], **state["governance_revisions"]}
    for name, expected in revisions.items():
        if hashlib.sha256(Path(name).read_bytes()).hexdigest() != expected:
            raise ValueError(f"revision mismatch for {name}")
    validate_graph(state)
    decisions = validator.evolve(schema=schema["$defs"]["DecisionRecord"])
    for path in Path(".project/decisions").glob("*.json"):
        decision = parse(path.read_bytes())
        check_schema(decisions, decision)
        if decision["id"] != path.stem:
            raise ValueError(f"decision {decision['id']} does not match {path.name}")
    records = validator.evolve(schema=schema["$defs"]["EvidenceRecord"])
    verified = {}
    for key, task in state["tasks"].items():
        completed, refs = validate_history(key, task["evidence"], records)
        for ref in refs:
            verified[ref] = task["criteria"]
        active = state["active"]
        if active and active["task"] == key:
            validate_history(key, active["evidence"], records, completed, active)
    validate_claims(state, verified)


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


def validate_history(key, references, records, completed=0, active=None):
    phases = ("baseline", "red", "green", "refactor", "verify")
    baseline = None
    verified = []
    for ref in references:
        record = read_record(key, ref, records)
        cycle, index = divmod(completed, len(phases))
        if (record["cycle"], record["phase"]) != (cycle + 1, phases[index]):
            raise ValueError(f"unexpected phase for {ref}")
        if record["actual_result"] == record["expected_result"]:
            if index == 0:
                baseline = record["revision"]
            if record["phase"] == "verify":
                verified.append(ref)
            completed += 1
    cycle, index = divmod(completed, len(phases))
    if active:
        if (active["cycle"], active["phase"], active["baseline_revision"]) != (
            cycle + 1, phases[index], baseline
        ):
            raise ValueError(f"inconsistent checkpoint for {key}")
    elif index:
        raise ValueError(f"incomplete phase sequence for {key}")
    return completed, verified


def parse(raw):
    def unique(pairs):
        result = {}
        for key, value in pairs:
            if key in result:
                raise ValueError(f"duplicate key {key}")
            result[key] = value
        return result

    return json.loads(raw, object_pairs_hook=unique)


def validate_graph(state):
    milestones = state["milestones"]
    if len({item["id"] for item in milestones}) != len(milestones):
        raise ValueError("duplicate milestone")
    tasks = state["tasks"]
    if state["active"] and state["active"]["task"] not in tasks:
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
    path = Path(ref).resolve()
    if not path.is_relative_to(Path.cwd() / ".project/evidence"):
        raise ValueError(f"outside evidence directory: {ref}")
    if not path.is_file():
        raise ValueError(f"missing evidence file: {ref}")
    return path
