"""Create initial execution state for a new project."""

import argparse
import sys
import tempfile
from pathlib import Path

if __name__ == "__main__":
    sys.dont_write_bytecode = True

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "common"))
from state_io import check_schema, digest, encode, load_validator, repository_root, skill_files


def initialize():
    project = repository_root() / ".project"
    if project.exists() or project.is_symlink():
        raise ValueError(".project already exists, reconcile existing records")

    validator = load_validator()
    schema = validator.schema
    properties = schema["properties"]
    revisions = {name: digest(Path(name).read_bytes())
                 for name in properties["governance_revisions"]["required"]}
    for path in skill_files():
        revisions[path.as_posix()] = digest(path.read_bytes())

    state = dict(schema_version=properties["schema_version"]["const"],
                 spec_revision=digest(Path("SPEC.md").read_bytes()), governance_revisions=revisions,
                 requirements={}, milestones=[])
    check_schema(validator, state)
    check_schema(validator.evolve(schema=schema["$defs"]["ExecutionCheckpoint"]), None)

    with tempfile.TemporaryDirectory(dir=".") as directory:
        pending = Path(directory)
        (pending / "state.json").write_text(encode(state))
        (pending / "active.json").write_text(encode(None))
        pending.rename(project)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.parse_args()
    try:
        initialize()
    except (OSError, ValueError) as error:
        parser.error(str(error))
