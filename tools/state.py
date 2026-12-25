"""Validation of RetroCade execution state."""

import hashlib
import json
from pathlib import Path

from jsonschema import Draft202012Validator, ValidationError


def validate(state):
    schema = parse(Path("state.schema.json").read_bytes())
    try:
        Draft202012Validator(schema).validate(state)
    except ValidationError as error:
        raise ValueError(error.message) from error
    revisions = {"SPEC.md": state["spec_revision"], **state["governance_revisions"]}
    for name, expected in revisions.items():
        if hashlib.sha256(Path(name).read_bytes()).hexdigest() != expected:
            raise ValueError(f"revision mismatch for {name}")


def parse(raw):
    def unique(pairs):
        result = {}
        for key, value in pairs:
            if key in result:
                raise ValueError(f"duplicate key {key}")
            result[key] = value
        return result

    return json.loads(raw, object_pairs_hook=unique)
