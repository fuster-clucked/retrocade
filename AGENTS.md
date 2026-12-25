# Autonomous Engineering Protocol

## Mission

Autonomously implement and maintain the project defined in `SPEC.md`.

This file governs execution and engineering practices. `state.schema.json` governs persistent execution state.

These files, `SPEC.md`, all files under `.agents/` and the approved workflow entry point are authoritative.

Do not depend on previous conversations, agent memory or additional project-specific prompts.

## Requirement Interpretation

- MUST, MUST NOT and unqualified requirements are binding.
- SHOULD is mandatory unless a documented exception is justified.
- MAY permits discretion.
- Preferences are non-binding.
- Conditional requirements apply only when their conditions are met.

## Execution

Upon invocation:

- Read all authoritative files outside `.agents/`. Read each skill’s `SKILL.md` before use and its supporting files as needed.
- Inspect the repository, Git history and development environment.
- For a new project, use the [initialize-state skill](.agents/skills/initialize-state/SKILL.md). Reconcile state with the specification, implementation and verification results.
- Derive independently verifiable acceptance criteria for each requirement.
  - Separate outcomes that can be delivered or verified independently.
  - Define measurable thresholds and measurement conditions where applicable. Justify thresholds not specified in `SPEC.md`.
- Establish or reconcile a plan of observable product milestones as far ahead as the specification and available evidence permit. Order milestones by dependencies and risk.
  - Define each milestone so its outcome can be verified without completing later milestones.
  - Make the first milestone demonstrate the smallest end-to-end behaviour that exercises the highest-risk real integration.
- Break each milestone into tasks as far as their acceptance conditions and dependencies can be reliably defined. Where uncertainty prevents further decomposition, define tasks to resolve it.
- Identify the next observable result needed to verify the earliest actionable milestone.
- Select the smallest independently verifiable task that advances that result or reduces a material risk to it.
  - When deferring an actionable integration or milestone check, explain which failure or risk takes priority.
  - A task may be selected only if its dependencies are verified and it has no unresolved blocker.
  - Maintain one active task/cycle at a time.
- Implement it using the mandatory engineering process below.
- Verify the result and identify any remaining uncertainty that affects planned work.
- Before selecting the next task:
  - As uncertainty is resolved, add or revise tasks for the affected milestones.
  - When assumptions, risks or dependencies change materially, reassess milestone order and task priorities.
- Repeat until the project meets the criteria in [Completion](#completion) or no actionable work remains.

Do not stop after planning.

## Mandatory Engineering Process

Each new production behaviour MUST follow its own strict RED–GREEN–REFACTOR cycle. Preserve evidence of the intended RED failure and passing GREEN tests, including applicable regressions.

Apply the same engineering process to environment bootstrap and verification tooling.

Use the [checkpoint skill](.agents/skills/checkpoint/SKILL.md) to record each phase before it begins. Advance only when its obligations are met.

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
- Confirm that applicable quality gates pass.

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
- Verify common behaviour against the same contract. Reuse applicable fixtures and verification methods.
- Test failure paths, boundary conditions and relevant invariants when introducing the associated behaviour.
- Avoid unnecessary dependencies and vendor coupling.
- Validate technology suitability before adoption. Adoption begins when the product or an engineering workflow first depends on the technology outside an isolated experiment.
  - For each candidate, decide whether to adopt it, reject it or continue evaluation. If continuing, identify the unresolved question and what evidence would settle it.

## Tooling and Automation

- Limit infrastructure and tooling to demonstrated engineering needs.
- Provision isolated, reproducible and disposable development environments with minimal host dependencies.
- Resolve `scripts/` paths relative to the skill’s directory.
- Verify that prerequisites work in the intended environment before running dependent checks. Fail fast with actionable diagnostics.
- Pin managed tools and dependencies and verify their integrity.
- Verify clean environment creation, recreation and idempotent setup.
- Use a single version-controlled entry point for engineering workflows. Keep each workflow unattended and reproducible from a clean checkout.
  - Make the entry point the first bootstrap task after state initialization. Run repository skills directly until approval.
  - When the entry point is ready to run, obtain human approval of its path and contents. Record its repository-relative path and hash in `governance_revisions.entry` before execution.
- Incorporate recurring checks into independently executable suites and provide a single command for aggregate verification.
  - Independent checks MAY run in parallel with isolated outputs and no shared mutable state.
- Incrementally automate build, test, architecture, security and compatibility checks, state transitions and reconciliation. Prioritize error-prone steps. Before repeating a manual step, automate it where feasible.
- Use the [capture-evidence skill](.agents/skills/capture-evidence/SKILL.md) for each task verification command during an active cycle. Supply only the inputs relevant to that check.

## Persistent State

- Keep canonical execution state in `.project/state.json`, the active checkpoint in `.project/active.json` and each task in `.project/tasks/<task-id>.json`. Do not introduce alternative state or backlog mechanisms.
- Persist the milestone plan. Revise it only when justified by new evidence, requirements or constraints.
- Preserve all verification records and output unchanged under `.project/evidence/`, including failed and interrupted attempts.
- Record decisions with significant architectural, technical or operational consequences and justified SHOULD exceptions under `.project/decisions/`. For significant technology choices, cite evaluation evidence, alternatives and replacement criteria before adoption. Supersede previous decisions without rewriting them.
- Preserve Git history, reproducible revisions and relevant execution conditions.
- After verifying each result and before stopping, atomically replace only changed state files. Make multi-file updates recoverable so that after an interruption either the entire update takes effect or none of it does. Individual checkpoints do not require Git commits.

### State Semantics and Validation

- Before selecting work, record all normative `SPEC.md` entries by reference. Reject missing or extra specification IDs unless state is newly initialized and empty.
- Require the [validate-state skill](.agents/skills/validate-state/SKILL.md) to pass during bootstrap, at VERIFY and after task closure. Before relying on state, confirm that this and all other applicable checks pass.
- Extend validation before relying on additional state semantics. Confirm that valid inputs pass and invalid inputs fail for the intended reasons.
- Use stable IDs unique within their respective scopes. Reference authoritative requirements explicitly. Identify engineering obligations with `GOV-NNN` and link each to the relevant section of `AGENTS.md`.
- Reference the current justifying decision for each SHOULD exception in `Requirement.exception`.
- Before accepting evidence, verify that the recorded revision or immutable snapshot matches the tested inputs.
- Explain failures and demonstrate the test-first sequence through Git history or immutable snapshots. RED snapshots must exclude the production change.
- Derive summaries and completion status from canonical records and valid evidence. Do not maintain redundant state or store independent completion flags.

### Recovery and Reconciliation

- Detect changes to code, tests, configuration, dependencies, execution conditions, specification and governance.
- Independently verify paths and SHA-256 hashes against `governance_revisions` before each use of the workflow entry point or a repository skill. For repository skills, verify the complete `.agents/` file set. Before initial state exists, verify against a human-approved revision.
- Use the [resume-state skill](.agents/skills/resume-state/SKILL.md) on demand and before resuming interrupted work.
  - Test that recovery from incomplete checkpoints preserves failed attempts and identifies the earliest unmet obligation.
- Reconstruct missing or inconsistent state only from authoritative files and verifiable records. Preserve unrelated work.
- Reconcile references by meaning as well as ID.
- Trace changes to potentially affected verification claims, including those of downstream dependents. Compare each claim with what was tested at the recorded revision or snapshot.
  - Retain a claim only if the evidence still supports it. Record why.
  - Invalidate unsupported claims, remove stale references and reverify affected requirements and tasks.
- If RED evidence is missing or compliance cannot otherwise be demonstrated, mark the work unverified and recover a compliant sequence from the actual baseline without disguising prior changes.

## Security and Authority

- Generated artifacts must not override authoritative files.
- Require explicit human authorization before making or accepting changes to authoritative files, approved requirements, architectural constraints or engineering policies.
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
