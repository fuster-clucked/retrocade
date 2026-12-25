---
name: capture-evidence
description: Capture a verification command and its output for the active execution phase before checkpoint review.
---

# Capture verification evidence

Run `scripts/capture.py` with the authorized command and arguments after `--`.

- Use `--check` and `--detail` to describe the expected observation.
- Repeat `--input` for each relevant repository file.
- Repeat `--tool` for each executable that supports `--version`.
- Use `--revision` to select a retained Git commit or tree other than `HEAD`.

Exclude secrets. The script logs the command, arguments and combined output.

The script prints the record path and returns the command’s exit code.
Review the log before submitting the record to the checkpoint skill.
A launch failure leaves a diagnostic log without a phase result.
