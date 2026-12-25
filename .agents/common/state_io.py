"""Shared encoding, hashing and schema operations for project state."""

import hashlib
import json
from pathlib import Path

try:
    from jsonschema import Draft202012Validator, ValidationError
except ModuleNotFoundError as error:
    if error.name != "jsonschema":
        raise
    raise SystemExit("Install jsonschema[format-nongpl] to run repository skills.") from None

ROOT = Path(__file__).resolve().parents[2]


def repository_root():
    if Path.cwd() != ROOT:
        raise ValueError(f"Run from the repository root: {ROOT}")
    return ROOT


def digest(data):
    return hashlib.sha256(data).hexdigest()


def skill_files():
    root = Path(".agents")
    if root.is_symlink():
        raise ValueError(f"unexpected symlink: {root}")
    if not root.exists():
        return

    directories = [root]
    while directories:
        for path in sorted(directories.pop().iterdir()):
            if path.is_symlink():
                raise ValueError(f"unexpected symlink: {path}")
            if path.is_dir():
                directories.append(path)
            elif path.is_file():
                yield path
            else:
                raise ValueError(f"unexpected file type: {path}")


def encode(value):
    return json.dumps(value, indent=2) + "\n"


def load_validator():
    schema = parse(Path("state.schema.json").read_bytes())
    Draft202012Validator.check_schema(schema)
    formats = Draft202012Validator.FORMAT_CHECKER
    if "date-time" not in formats.checkers:
        raise ValueError("date-time validation requires jsonschema[format-nongpl]")
    return Draft202012Validator(schema, format_checker=formats)


def check_schema(validator, data):
    try:
        validator.validate(data)
    except ValidationError as error:
        raise ValueError(error.message) from error


def parse(raw):
    def unique(pairs):
        result = {}
        for key, value in pairs:
            if key in result:
                raise ValueError(f"duplicate key {key}")
            result[key] = value
        return result

    return json.loads(raw, object_pairs_hook=unique)
