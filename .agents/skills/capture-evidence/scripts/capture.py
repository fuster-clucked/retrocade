"""Capture one verification command for review without advancing the checkpoint."""

import argparse
import shlex
import subprocess
import sys
import time
import uuid
from datetime import datetime, timezone
from pathlib import Path

if __name__ == "__main__":
    sys.dont_write_bytecode = True

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "validate-state/scripts"))
sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "common"))
from state_io import check_schema, digest, encode
from validate import contained, validate


def output(*args):
    return subprocess.check_output(args, text=True, stderr=subprocess.STDOUT).strip()


def input_hashes(inputs, revision):
    hashes = {}
    for path in inputs:
        name = path.resolve().relative_to(Path.cwd()).as_posix()
        data = path.read_bytes()
        recorded = subprocess.run(["git", "cat-file", "blob", f"{revision}:{name}"],
                                  capture_output=True)
        if recorded.returncode or recorded.stdout != data:
            raise ValueError(f"{name} does not match revision {revision}")
        hashes[name] = digest(data)
    return hashes


def capture(command, check, detail, inputs, tools, revision="HEAD"):
    _, active, validator, _ = validate()
    if not active:
        raise ValueError("no active cycle")
    if not command or not check.strip() or not detail.strip():
        raise ValueError("provide the command, check and detail")
    revision = output("git", "rev-parse", "--verify", "--end-of-options", revision + "^{}")
    if output("git", "cat-file", "-t", revision) not in ("commit", "tree"):
        raise ValueError("expected a Git commit or tree")
    versions = {tool: output(tool, "--version") for tool in tools}
    if not all(versions.values()):
        raise ValueError("empty tool version")
    hashes = input_hashes(inputs, revision)
    folder = Path(".project/evidence")
    contained(folder, Path.cwd() / folder)
    folder.mkdir(exist_ok=True)
    phase = active["phase"]
    stem = folder / f"{active['task']}-{phase}-{uuid.uuid4().hex}"
    log = stem.with_suffix(".log")
    path = stem.with_suffix(".json")
    with log.open("xb") as stream:
        start = time.monotonic_ns()
        try:
            result = subprocess.run(command, stdout=stream, stderr=subprocess.STDOUT)
        except (OSError, KeyboardInterrupt) as error:
            stream.write(f"\n{type(error).__name__}: {error}\n".encode())
            raise
        elapsed = (time.monotonic_ns() - start) // 1_000_000

    schema = validator.schema["$defs"]["EvidenceRecord"]
    record = dict(schema_version=schema["properties"]["schema_version"]["const"],
                  task=active["task"], cycle=active["cycle"], phase=phase,
                  revision=revision, method="command", check=check, detail=detail,
                  command=shlex.join(command), exit_code=result.returncode,
                  expected_result="fail" if phase == "red" else "pass",
                  actual_result="fail" if result.returncode else "pass",
                  output_ref=log.as_posix(), recorded_at=datetime.now(timezone.utc).isoformat(),
                  execution=dict(input_hashes=hashes, tool_versions=versions, elapsed_ms=elapsed))
    check_schema(validator.evolve(schema=schema), record)
    with path.open("x") as stream:
        stream.write(encode(record))
    return path, result.returncode


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", required=True)
    parser.add_argument("--detail", required=True)
    parser.add_argument("--input", type=Path, action="append", required=True)
    parser.add_argument("--tool", action="append", required=True)
    parser.add_argument("--revision", default="HEAD")
    parser.add_argument("command", nargs="+")
    args = parser.parse_args()
    try:
        path, code = capture(args.command, args.check, args.detail, args.input, args.tool,
                             args.revision)
    except (OSError, ValueError, subprocess.CalledProcessError) as error:
        parser.error(str(error))
    print(path)
    sys.exit(code)
