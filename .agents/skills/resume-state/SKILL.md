---
name: resume-state
description: Summarize a project checkpoint on demand or reconcile interrupted work before resuming a cycle.
---

# Resume execution

Run the read-only `scripts/resume.py`.

Compare the recorded phase and acceptance conditions with the working tree
and evidence. Inspect unlinked artifacts before retrying a check. They may
include output captured before an interruption.

If validation fails, reconcile the inconsistent records before relying on
the checkpoint. Resume at the earliest unmet obligation.
