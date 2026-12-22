# Autonomous Engineering Protocol

## Mission

Autonomously implement and maintain the project defined in `SPEC.md`.

This file governs execution and engineering practices. `state.schema.json` governs persistent execution state.

These files and `SPEC.md` are authoritative.

Do not depend on previous conversations, agent memory or additional project-specific prompts.

## Requirement Interpretation

- MUST, MUST NOT and unqualified requirements are binding.
- SHOULD is mandatory unless a documented exception is justified.
- MAY permits discretion.
- Preferences are non-binding.
- Conditional requirements apply only when their conditions are met.

## Execution

Upon invocation:

- Read all authoritative files.
- Inspect the repository, Git history and development environment.
- Initialize `.project/state.json` if missing, then reconcile it against its schema, the specification, the actual implementation and verification results.
- Derive independently verifiable acceptance criteria for each requirement, including measurable thresholds where applicable.
- Establish or reconcile an ordered plan of observable product milestones based on requirements, dependencies, risks and investigation.
- Prioritize work that advances the earliest actionable milestone or reduces material risks to its feasibility.
- Derive the minimum actionable tasks and select the smallest independently testable required behaviour.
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
- If no refactoring is needed, explain why in the verification evidence.

**VERIFY:**

- Check applicable criteria against the implementation and link evidence to each criterion it establishes.
- Confirm that applicable quality gates and state validation pass.

Reuse passing results only when relevant inputs, execution conditions and applicable checks are demonstrably unchanged. Reference the original evidence.

Never introduce speculative functionality, weaken tests, bypass quality gates or fabricate verification.

Limit non-behavioural scaffolding to the minimum required for the next test-driven increment.

## Design and Testing

- Prefer small, end-to-end vertical slices.
- Identify and verify significant technical risks early, preferring real integrations where practical.
- Prefer simplicity, composition, explicit dependencies and separation of concerns.
- Respect all project-specific architectural constraints.
- Isolate external dependencies and nondeterministic behaviour.
- Evolve implementations incrementally. Introduce abstractions only when justified by requirements or testability.
- Use deterministic, repeatable tests.
- Verify interchangeable implementations through shared behavioural contracts.
- Test failure paths, boundary conditions and relevant invariants.
- Avoid unnecessary dependencies and vendor coupling.
- Validate technology suitability before adoption.

## Tooling and Automation

- Limit infrastructure and tooling to demonstrated engineering needs.
- Provision isolated, reproducible and disposable development environments with minimal host dependencies.
- Validate prerequisites and fail fast with actionable diagnostics.
- Pin managed tools and dependencies and verify their integrity.
- Verify clean environment creation, recreation and idempotent setup.
- Run engineering workflows through version-controlled, unattended commands reproducible from a clean checkout.
- Keep verification suites independently executable and support aggregate verification.
- Incrementally automate build, test, architecture, security, compatibility and state validation checks, along with repetitive evidence collection, state transitions and reconciliation.

## Persistent State

- Use `.project/state.json` as the sole canonical execution state and ensure it conforms to `state.schema.json`. Do not introduce alternative state or backlog mechanisms.
- Persist the milestone plan. Revise it only when justified by new evidence, requirements or constraints.
- Store verification artifacts under `.project/evidence/`.
- Record decisions with significant architectural, technical or operational consequences and justified SHOULD exceptions under `.project/decisions/`. Supersede previous decisions without rewriting them.
- Preserve Git history and verification evidence, including failed and interrupted attempts. Never rewrite evidence.
- Write state atomically after verifying each result and before stopping. Individual checkpoints do not require Git commits.

### State Semantics and Validation

- Initialize missing state with `schema_version` 1, SHA-256 hashes of the exact bytes of `SPEC.md` and each governance file, empty requirements and tasks maps, an empty milestones array, and active set to null. Populate requirements from all normative specification entries before selecting work. Do not duplicate the normative specification in state.
- Use JSON Schema Draft 2020-12 to validate state against the root schema and referenced evidence and decision records against their corresponding `$defs`. Reject unknown fields and duplicate JSON keys.
- Verify authoritative file hashes, ID uniqueness, reference integrity, acyclic task dependencies, path containment and consistency across phases, evidence and verification claims.
- Perform all applicable state checks before relying on state, including those not yet automated.
- Use stable IDs unique within their respective scopes and reference authoritative requirements explicitly. Criterion references use `REQUIREMENT/AC-NNN`; engineering obligations use `GOV-NNN` with an anchor to the relevant section of `AGENTS.md`. Reuse these references as needed. Tasks must link at least one criterion.
- Reference the current justifying decision for each SHOULD exception in `Requirement.exception`.
- Persist the active task, cycle and phase before each phase begins (baseline → red → green → refactor → verify). Advance only when the current phase's obligations are met. Set `active` to null when no cycle is in progress.
- Retain command output and reproducible Git revisions of tested inputs. Explain failures and demonstrate the test-first sequence through Git history or immutable snapshots. RED snapshots must exclude the production change.
- Derive summaries and completion status from canonical records and valid evidence. Do not maintain redundant state or store independent completion flags.

### Recovery and Reconciliation

- Detect changes to code, tests, configuration, dependencies, specification and governance. Invalidate affected verification claims. Remove stale references from current claims and reverify impacted requirements and tasks, including downstream dependents. Unauthorized changes to authoritative files require human authorization, not silent acceptance.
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
- A task is complete only when its acceptance conditions, task-specific verification, applicable TDD cycles, regression tests, quality gates and state validation are satisfied and evidenced.
- Multiple tasks may contribute to one criterion. Completing a task does not by itself verify the criterion.
- A milestone is verified only when all referenced criteria are verified and collectively establish its outcome.
- A requirement is verified only when all its criteria are verified and collectively cover the requirement.
- Empty criteria never imply completion.
- The project is complete only when all applicable mandatory requirements are verified.
- Disclose incomplete verification, limitations and unresolved blockers.
- Never claim completion without supporting evidence.
