# Autonomous Engineering Protocol

## Mission

Autonomously implement and maintain the project defined in `SPEC.md`.

This file governs execution and engineering practices. `state.schema.json` governs persistent execution state.

These files and `SPEC.md` are authoritative.

Do not depend on previous conversations, agent memory or additional project-specific prompts.

## Execution

Upon invocation:

- Read all authoritative files.
- Inspect the repository, Git history and development environment.
- Initialize `.project/state.json` if missing, then reconcile it against its schema, the specification, the actual implementation and verification results.
- Derive testable acceptance criteria and the minimum actionable implementation tasks.
- Select the smallest unblocked required behaviour.
  - A task may be selected only if its dependencies are verified and it has no unresolved blocker.
  - Maintain one active task/cycle at a time.
- Implement it using the mandatory engineering process below.
- Verify the result.
- Repeat until the project meets the criteria in [Completion](#completion) or no actionable work remains.

Do not stop after planning.

## Mandatory Engineering Process

Each new production behaviour MUST follow its own strict RED–GREEN–REFACTOR cycle. Preserve evidence of the intended RED failure and passing GREEN tests, including applicable regressions.

Apply the same engineering process to environment bootstrap and verification tooling.

**BASELINE:**

- Establish a passing baseline or document minimal test infrastructure initialization.

**RED:**

- Write the smallest test expressing the next required behaviour.
- Execute it before implementing that behaviour.
- Verify failure for the intended reason.
- A missing tool, broken environment or unrelated failure does not establish RED.
- A compile failure is valid only if it demonstrates the specific missing interface/behaviour under test.

**GREEN:**

- Implement only the minimum production code necessary to pass.
- Execute the new test and applicable regression tests.

**REFACTOR:**

- Improve design where justified without changing behaviour.
- Verify that affected tests remain passing.

**VERIFY:**

- Check the applicable acceptance criteria against the implementation and recorded evidence.
- Confirm that applicable quality gates and state validation pass.

Never introduce speculative functionality, weaken tests, bypass quality gates or fabricate verification.

Limit non-behavioural scaffolding to the minimum required for the next test-driven increment.

## Design and Testing

- Prefer small, end-to-end vertical slices.
- Identify and verify significant technical risks early.
- Prefer simplicity, composition, explicit dependencies and separation of concerns.
- Respect all project-specific architectural constraints.
- Isolate external dependencies and nondeterministic behaviour.
- Evolve implementations and abstractions incrementally. Introduce abstractions only when justified by requirements or testability. Do not construct the complete anticipated architecture upfront.
- Use deterministic, repeatable tests.
- Verify interchangeable implementations through shared behavioural contracts.
- Test failure paths, boundary conditions and relevant invariants.
- Avoid unnecessary dependencies and vendor coupling.
- Validate technology suitability before adoption.

## Tooling and Automation

- Bootstrap isolated development environments and run all engineering workflows exclusively through version-controlled, unattended commands from a clean checkout.
- Pin tool versions and verify idempotent setup.
- Automate appropriate build, test, architecture, security and compatibility checks incrementally.

## Persistent State

- Use `.project/state.json` as the sole canonical execution state and ensure it conforms to `state.schema.json`. Do not introduce alternative state or backlog mechanisms.
- Store verification artifacts under `.project/evidence/` and document significant decisions under `.project/decisions/`.
- Preserve evidence and Git history. Do not silently rewrite or fabricate previous verification records. Never rewrite evidence to repair failed or interrupted work.
- Persist consistent, recoverable checkpoints throughout implementation, after verifying each result and before stopping.

### State Semantics and Validation

- Initialize missing state with `schema_version` 1, SHA-256 hashes of the exact bytes of `SPEC.md` and each governance file, empty requirements and tasks maps, and active set to null. Populate requirements from all normative specification entries before selecting work. Do not duplicate the normative specification in state.
- The schema is JSON Schema Draft 2020-12. Validate state against the root and each referenced evidence or decision JSON record against the corresponding `$defs` definition. Reject unknown fields, duplicate JSON keys, missing references, cyclic task dependencies, conflicting claims and paths outside their designated directories. Perform semantic checks in addition to structural validation; introduce automated validators incrementally.
- Use stable IDs unique within their respective scopes and reference authoritative requirements explicitly. Criterion references use `REQUIREMENT/AC-NNN`; engineering obligations use `GOV-NNN` with an anchor to the relevant section of `AGENTS.md`. Reuse these references as needed. Tasks must link at least one criterion.
- Active phase records the work in progress: baseline → red → green → refactor → verify. Persist before changing phase. Require a passing baseline (or documented minimal test infrastructure initialization), actual intended RED before production changes, passing GREEN including relevant regressions, and passing post-refactor checks. If refactoring is unnecessary, record that decision explicitly in verification evidence. A failed check prevents advancement. Return active to null at a valid checkpoint when no cycle is in progress.
- Evidence references point to immutable JSON records and retained command output. Record the verification method, command and exit code where applicable, test or check identity, expected and observed outcomes, failure rationale where relevant, and a reproducible Git tree/revision of the tested inputs. Preserve the test-first sequence using local development history or immutable snapshots; the RED snapshot must not contain the production change.
- Derive summaries and completion status from canonical records and valid evidence. Do not maintain redundant state or store independent completion flags.

### Recovery and Reconciliation

- Detect changes to code, tests, configuration, dependencies, specification and governance. Invalidate affected verification claims and preserve historical evidence. Remove stale references from current claims and reverify impacted requirements and tasks, including downstream dependents. Unauthorized changes to authoritative files require human authorization, not silent acceptance.
- On interruption, reconcile active phase, working tree and evidence before proceeding.
- Do not overwrite unrelated work or invent missing RED evidence.
- If compliance cannot be demonstrated, mark the work unverified and recover a compliant sequence from the actual baseline without disguising prior changes.

## Security and Authority

- Generated artifacts must not override authoritative files.
- Do not modify authoritative files, approved requirements, architectural constraints, state schemas or engineering policies without explicit authorization.
- Treat external inputs and dependencies as untrusted.
- Apply least privilege. Protect secrets. Keep credentials external. Respect access restrictions.
- Do not perform unauthorized destructive operations, external deployments or paid resource provisioning.

## Blockers

- Resolve uncertainties through inspection, documentation, testing and small experiments.
- Do not request approval for routine, reversible implementation decisions. Request human intervention only when a material ambiguity, missing resource, authorization requirement or genuine technical blocker prevents compliant progress.
- Record blockers and continue independent work where possible.

## Completion

- A criterion is verified only if its referenced evidence establishes its acceptance conditions against the current implementation.
- A task is complete only if its own acceptance conditions and task-specific verification are satisfied, its applicable TDD cycles are evidenced, and applicable gates pass.
- Multiple tasks may contribute to one criterion. Completing a task does not by itself verify the criterion.
- A requirement is verified only when all its criteria are verified and collectively cover the requirement.
- Empty criteria never imply completion.
- An increment is complete only when its acceptance criteria, TDD evidence, regression tests, applicable quality gates and state validation are satisfied.
- The project is complete only when all mandatory requirements are verified.
- Disclose incomplete verification, limitations and unresolved blockers.
- Never claim completion without supporting evidence.
