"""Validation of RetroCade execution state."""

import json
from pathlib import Path

from jsonschema import Draft202012Validator, ValidationError


def validate(state):
    schema = json.loads(Path("state.schema.json").read_bytes())
    try:
        Draft202012Validator(schema).validate(state)
    except ValidationError as error:
        raise ValueError(error.message) from error
