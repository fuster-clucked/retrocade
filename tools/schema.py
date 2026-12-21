import json
from pathlib import Path
from jsonschema import Draft202012Validator


def unique_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"duplicate key: {key}")
        result[key] = value
    return result


def read_json(path):
    return json.loads(path.read_bytes(), object_pairs_hook=unique_object)


schema = read_json(Path("state.schema.json"))
validator = Draft202012Validator(schema)
state = read_json(Path(".project/state.json"))
validator.validate(state)
for path in Path(".project/evidence").glob("**/*.json"):
    validator.evolve(schema=schema["$defs"]["EvidenceRecord"]).validate(read_json(path))
print("State and evidence schemas passed")
