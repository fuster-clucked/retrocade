import json
from pathlib import Path
from jsonschema import Draft202012Validator

schema = json.loads(Path("state.schema.json").read_bytes())
validator = Draft202012Validator(schema)
state = json.loads(Path(".project/state.json").read_bytes())
validator.validate(state)
for path in Path(".project/evidence").glob("**/*.json"):
    validator.evolve(schema=schema["$defs"]["EvidenceRecord"]).validate(json.loads(path.read_bytes()))
print("State and evidence schemas passed")
