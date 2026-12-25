---
name: validate-state
description: Check split .project execution state against state.schema.json when resuming work, reviewing evidence or diagnosing invalid checkpoints.
---

# Validate execution state

Run the read-only `scripts/validate.py`.

The validator exits nonzero on failure. Report the failing check before
relying on the affected records.

A pass covers structural and selected consistency checks. Independently
assess requirement coverage, revision provenance and whether the evidence
establishes each claim.
