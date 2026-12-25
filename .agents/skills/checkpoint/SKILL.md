---
name: checkpoint
description: Start an execution cycle or persist a reviewed phase result for a task in .project.
---

# Update the execution checkpoint

Run `scripts/checkpoint.py` with one of these options.

- Use `--start TASK` with the task ID to start a cycle.
- Use `--record EVIDENCE` with the repository-relative path to the reviewed
  evidence record.

A matching result advances the phase. Unexpected results remain in the
active cycle for retry. Successful VERIFY moves the cycle’s evidence
references to the task and clears the checkpoint.
