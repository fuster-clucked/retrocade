"""Summarize the current execution checkpoint without changing project state."""

import subprocess
import sys
from datetime import datetime
from pathlib import Path

if __name__ == "__main__":
    sys.dont_write_bytecode = True

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "validate-state/scripts"))
from validate import contained, validate


def summary():
    tasks, active, _, records = validate()
    lines = []
    if active:
        key = active["task"]
        task = tasks[key]
        lines.append(f"{key} {task['title']} (cycle {active['cycle']})")
        lines.append(f"Next: {active['phase']} — {'; '.join(task['acceptance'])}")
    else:
        lines.append("No active cycle. Reassess the earliest actionable milestone.")

    for key, task in tasks.items():
        blocker = task["blocker"]
        if blocker:
            lines.append(f"Blocked {key}: {blocker['reason']} — {blocker['next_action']}")

    known = set()
    latest = None
    past_failures = 0
    for key, task in tasks.items():
        current = active and active["task"] == key
        refs = task["evidence"] + (active["evidence"] if current else [])
        for ref in refs:
            record = records(key, ref)
            known.update((ref, record["output_ref"]))
            if active and not current:
                continue
            stamp = datetime.fromisoformat(record["recorded_at"])
            if latest is None or stamp >= latest[0]:
                latest = stamp, ref, record
            if record["expected_result"] != record["actual_result"]:
                if current and record["cycle"] == active["cycle"]:
                    lines.append(f"Unexpected: {ref}")
                else:
                    past_failures += 1
    if past_failures:
        lines.append(f"Unexpected results in previous cycles: {past_failures}")
    if latest:
        _, ref, record = latest
        lines.append(f"Latest: {ref} ({record['phase']} {record['actual_result']})")

    folder = Path(".project/evidence")
    contained(folder, Path.cwd() / folder)
    for path in sorted(folder.rglob("*")):
        if path.is_file() and path.as_posix() not in known:
            lines.append(f"Needs review: {path}")

    changes = subprocess.check_output(
        ["git", "--no-optional-locks", "status", "--short"], text=True)
    lines.append("Working tree:\n" + (changes.rstrip() or "clean"))
    return "\n".join(lines)


if __name__ == "__main__":
    try:
        print(summary())
    except (OSError, ValueError, subprocess.CalledProcessError) as error:
        raise SystemExit(str(error)) from error
