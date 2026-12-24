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
- Derive independently verifiable acceptance criteria for each requirement.
  - Separate outcomes that can be delivered or verified independently.
  - Define measurable thresholds and measurement conditions where applicable. Justify thresholds not specified in `SPEC.md`.
- Establish or reconcile an ordered plan of observable product milestones based on requirements, dependencies, risks and investigation.
  - Define each milestone so its outcome can be verified without completing later milestones.
  - Make the first milestone demonstrate the smallest end-to-end behaviour that exercises the highest-risk real integration.
- Identify the next observable result needed to verify the earliest actionable milestone.
- Derive the minimum actionable tasks. Select the smallest independently testable required behaviour that advances that result or reduces a material risk to it.
  - When prioritizing further component refinement over an actionable integration test, explain which failure or risk justifies the choice.
  - A task may be selected only if its dependencies are verified and it has no unresolved blocker.
  - Maintain one active task/cycle at a time.
- Implement it using the mandatory engineering process below.
- Verify the result.
- When findings materially change assumptions, risks or dependencies, reassess milestone order and task priorities before selecting the next task.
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

- Look for cases where tests could pass despite a violated requirement.
- Check applicable criteria against the implementation and link evidence to each criterion it establishes.
- Confirm that applicable quality gates and state validation pass.

With explicit authorization, a read-only reviewer MAY independently assess the tested revision. Verify findings before acting on them.

Select regression tests covering affected behaviours and their dependents. Run the full regression suite when the impact cannot be bounded.

Assess reuse per check. Reuse a passing result only when its relevant inputs, execution conditions and the check itself are demonstrably unchanged. Reference the original evidence.

Never introduce speculative functionality, weaken tests, bypass quality gates or fabricate verification.

Limit non-behavioural scaffolding to the minimum required for the next test-driven increment.

## Design and Testing

- Prefer small, end-to-end vertical slices.
- Identify and verify significant technical risks early, preferring real integrations where practical.
- Establish representative performance and resource usage baselines early where applicable.
- Verify end-to-end behaviours through their intended interfaces using observable outcomes.
- Ensure intended users can discover and operate supported functionality through its intended interfaces.
- Prefer simplicity, composition, explicit dependencies and separation of concerns.
- Respect all project-specific architectural constraints.
- Isolate external dependencies and nondeterministic behaviour.
- Evolve implementations incrementally. Introduce abstractions only when justified by requirements or testability.
- Use deterministic, repeatable tests.
- Verify interchangeable implementations through shared behavioural contracts.
- Test failure paths, boundary conditions and relevant invariants when introducing the associated behaviour.
- Avoid unnecessary dependencies and vendor coupling.
- Validate technology suitability before adoption. Adoption begins when the product or an engineering workflow first depends on the technology outside an isolated experiment.

## Tooling and Automation

- Limit infrastructure and tooling to demonstrated engineering needs.
- Provision isolated, reproducible and disposable development environments with minimal host dependencies.
- Validate prerequisites and fail fast with actionable diagnostics.
- Pin managed tools and dependencies and verify their integrity.
- Verify clean environment creation, recreation and idempotent setup.
- Run engineering workflows through version-controlled, unattended commands reproducible from a clean checkout.
- Incorporate recurring checks into independently executable suites and provide a single command for aggregate verification.
  - Independent checks MAY run in parallel with isolated outputs and no shared mutable state.
- Incrementally automate build, test, architecture, security, compatibility and state validation checks, evidence collection, state transitions and reconciliation. Prioritize repetitive or error-prone steps.
- Automate capture of tested revisions, results and `EvidenceRecord.execution` for each verification command.

## Persistent State

- Use `.project/state.json` as the sole canonical execution state and ensure it conforms to `state.schema.json`. Do not introduce alternative state or backlog mechanisms.
- Persist the milestone plan. Revise it only when justified by new evidence, requirements or constraints.
- Store verification artifacts under `.project/evidence/`.
- Record decisions with significant architectural, technical or operational consequences and justified SHOULD exceptions under `.project/decisions/`. For significant technology choices, cite evaluation evidence, alternatives and replacement criteria before adoption. Supersede previous decisions without rewriting them.
- Preserve Git history and verification evidence, including failed and interrupted attempts. Never rewrite evidence.
- Write state atomically after verifying each result and before stopping. Individual checkpoints do not require Git commits.

### State Semantics and Validation

- Initialize missing state with the current schema version, SHA-256 hashes of the exact bytes of `SPEC.md` and each governance file, empty requirements and tasks maps, an empty milestones array, and active set to null. Populate requirements from all normative specification entries before selecting work. Do not duplicate the normative specification in state.
- Use JSON Schema Draft 2020-12 to validate state against the root schema and referenced evidence and decision records against their corresponding `$defs`. Reject unknown fields and duplicate JSON keys.
- Verify authoritative file hashes, ID uniqueness, reference integrity, acyclic task dependencies, path containment and consistency across phases, evidence and verification claims.
- Establish automated state validation during bootstrap. Extend it before relying on additional state semantics.
  - Confirm that valid inputs pass and invalid inputs fail for the intended reasons.
- Perform all applicable checks before relying on state, including those requiring engineering judgement.
- Use stable IDs unique within their respective scopes and reference authoritative requirements explicitly. Criterion references use `REQUIREMENT/AC-NNN`; engineering obligations use `GOV-NNN` with an anchor to the relevant section of `AGENTS.md`. Reuse these references as needed. Tasks must link at least one criterion.
- Reference the current justifying decision for each SHOULD exception in `Requirement.exception`.
- Persist the active task, cycle and phase before each phase begins (baseline → red → green → refactor → verify). Advance only when the current phase's obligations are met. Set `active` to null when no cycle is in progress.
- Retain command output, reproducible Git revisions and relevant execution conditions. Verify that recorded revisions and immutable snapshots accurately represent tested inputs.
- Explain failures and demonstrate the test-first sequence through Git history or immutable snapshots. RED snapshots must exclude the production change.
- Derive summaries and completion status from canonical records and valid evidence. Do not maintain redundant state or store independent completion flags.
  - Generate a concise resumption summary on demand showing the active checkpoint, working tree changes, latest relevant evidence, failed attempts and blockers.

### Recovery and Reconciliation

- Detect changes to code, tests, configuration, dependencies, execution conditions, specification and governance. Confirm human authorization before accepting changes to authoritative files.
- Reconstruct missing or inconsistent state only from authoritative files and verifiable records.
- Reconcile references by meaning as well as ID.
- Trace changes to potentially affected verification claims, including those of downstream dependents. Record why retained evidence still supports each such claim.
- Invalidate unsupported claims, remove stale references and reverify affected requirements and tasks.
- After interruption, reconcile the active checkpoint, working tree and evidence, including failed attempts. Resume at the earliest unmet obligation in the interrupted cycle.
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
- Record blockers and continue independent work where possible. Before stopping for lack of actionable work, check remaining milestones for independent tasks and explain what must change for work to resume.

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
