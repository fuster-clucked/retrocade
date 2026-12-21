# Retrocade autonomous engineering assessment

**21 December 2026** · First six TDD cycles · Reviewed revision `33a19f525a67baf1edb4881d8bd2670231e6cfc4`

This retrospective evaluates how well the [engineering protocol](../../AGENTS.md) and [product specification](../../SPEC.md) guided development. It records observations at the reviewed revision. The proposals below are for discussion. The authoritative documents and [canonical execution state](../../.project/state.json) continue to govern development.

## Executive summary

**The protocol reliably produces small, tested changes. Its weakest point is deciding which change will bring the project closest to a working game.**

Four consecutive product cycles improved save states. The resulting Rust code can capture, restore and replay a simulated counter on native Linux and WebAssembly. We still do not know whether a real emulator can expose the required capabilities on both targets, deliver frames at the intended speed or support the proposed save interface.

Keep strict TDD, explicit ports, dual-target execution and immutable evidence. Give the agent an observable product milestone to pursue, prioritize risks within that milestone, then choose the smallest testable increment. Strengthen the checks that make execution state trustworthy and automate repetitive evidence handling.

| Area | Assessment | Basis |
|---|---|---|
| TDD discipline | Excellent | All six cycles have identifiable test-first failures and subsequent passing results |
| Code quality | Very good | Small, readable implementation with clear ownership and errors |
| Architectural alignment | Very good so far | No host coupling in the shared core. Replacement with real adapters remains unproven |
| Regression testing | Very good for the implemented scope | Shared native and WebAssembly contracts |
| Product functionality | Very limited | No playable application or integrated emulator |
| Performance | Unverified | No representative workload or budgets |
| Task selection | Weak | Several local refinements preceded the first real integration |
| Technical risk reduction | Partial | Shared execution proven, engine feasibility outstanding |
| Reproducibility | Partial | Rust pinned, supporting environment incomplete |
| Evidence and traceability | Good | Strong historical records, incomplete criterion linkage |
| State integrity | Weak | Four invalid states passed validation |
| Process efficiency | Needs improvement | Repeated suite runs and substantial administration per increment |
| Autonomous continuity | Needs improvement | Recoverable history, unclear next product outcome |
| Specification | Good foundation | Broad coverage, few measurable intermediate outcomes |

## 1. Scope and verification

The review covered Git history, the authoritative documents, [state schema](../../state.schema.json), production code, test infrastructure, task records and [retained verification evidence](../../.project/evidence/). Both AGENTS.md and SPEC.md were unchanged since the initial commit, so all six cycles operated under the same written rules.

| Repository measure at the reviewed revision | Result |
|---|---:|
| Git commits | 27 |
| Recorded cycles | 6 |
| Product / infrastructure cycles | 4 / 2 |
| Specification requirements / engineering obligations tracked | 41 / 2 |
| Acceptance criteria with directly attached evidence | 0 of 43 |
| Production Rust lines | 76 |
| Test and tooling lines | 223 |
| Canonical state lines | 524 |
| JSON evidence records / decision records | 31 / 0 |

The working tree was clean during the assessment. Running `sh tools/test-core` passed schema validation, duplicate-key checks, Rust 1.92.0 checks, two setup passes, compilation and execution of save contracts on native Linux and Node.js WebAssembly. The environment was already provisioned. A fresh installation was not independently repeated.

The historical RED results below were reviewed through retained logs and Git history. The independent rerun exercised the current suite. The review also tested four deliberately invalid state variants in temporary copies. It did not benchmark gameplay, test physical hardware or exercise a browser.

## 2. What worked

### Test-first development left a useful audit trail

| Cycle | Behaviour | RED revision | GREEN revision | Observed RED failure |
|---|---|---|---|---|
| T-001 | Isolated Rust setup | `7f8f879` | `fc85897` | Installation postcondition failed |
| T-002 | Save compatibility | `23373a3` | `9ad69b4` | Missing compatibility interfaces |
| T-003 | Restore through an engine port | `a45c79a` | `15ef6ae` | Missing restoration interface |
| T-004 | Independent capture and replay | `af33e9a` | `82fa551` | Missing capture interface |
| T-005 | Reject blank identifiers | `d56ba42` | `6388bed` | Matching blank identities exposed saved bytes |
| T-006 | Reject duplicate JSON keys | `ecfc57f` | `ad179e3` | Parser accepted a second FR-001 entry |

T-005 is the strongest example of a behavioural regression test. It demonstrated a defect in existing code and drove a small guard at the shared payload boundary. T-002 through T-004 used compile failures that identified the exact interfaces the tests required.

T-001 improved its initial test to check installation before attempting compilation. The [DNS failure](../../.project/evidence/T-001-green-dns.json) was retained separately from [successful setup](../../.project/evidence/T-001-green.json). This makes the distinction between environmental failure and behavioural failure auditable.

### Architecture evolved in response to tests

The [Rust core](../../src/lib.rs) exposes compatibility metadata, an owned snapshot, separate restoration and capture capabilities, and explicit restoration errors. Owning snapshot metadata lets the engine advance independently after capture. Restoration borrows the saved payload without an additional copy.

The core has no browser, operating system, framework or emulator dependency. The project avoided speculative plugin registries, adapter hierarchies and empty application layers. These choices support AR-003, AR-004 and AR-007. Full architectural verification requires additional implementations.

### Shared behaviour runs on two targets

The [test runner](../../tools/test-core) executes the same [behavioural contracts](../../tools/compatibility.rs) natively and through Node.js WebAssembly. This is valuable early portability evidence. Browser integration, mobile compatibility and real-time performance remain open questions.

### Evidence supports recovery and review

The records connect intent, revisions, commands, outputs, failure reasons, regression checks and refactoring decisions. Preserve this information and the history of unsuccessful attempts. Automating its collection would reduce the cost of maintaining it.

## 3. Product findings

### Functional progress is concentrated in save states

The implemented path runs from environment setup through metadata matching, restoration, independent capture and blank-identifier rejection. The sixth cycle improved state validation. Each step has value, but the sequence left most product risks untouched.

| Capability | Current evidence |
|---|---|
| NES, SNES and Genesis | No integrated engine |
| ROM loading, providers, archives and retrieval services | Unimplemented |
| Save compatibility | Metadata comparisons and blank-identity checks |
| Save and restore | Simulated counter engine only |
| Battery saves, local persistence, offline use and data portability | Unimplemented |
| Keyboard, touch and controllers | Unimplemented |
| Browser and native desktop applications | Unimplemented |

Six cycles are too few to expect full delivery. The concern is the order in which uncertainty is resolved. Of the six risks listed in SPEC.md, shared execution and save compatibility have partial evidence. Real engine capabilities, external providers, CORS handling and mobile controller support remain unexplored.

A licensed diagnostic ROM running through a real engine would test multiple assumptions at once. It would reveal whether the engine exposes lifecycle, output, input and save operations, whether it can run on both targets and whether the current interfaces fit.

### Save-state contracts need real-world failure cases

| Current observation | Product risk | Decision or test to add |
|---|---|---|
| Identity values are arbitrary strings | Incorrect identity can defeat compatibility checks | Define how adapters identify game content and engine builds |
| Capture accepts blank identifiers | A successful save can be impossible to restore | Decide whether invalid metadata must fail at capture |
| One counter implements the port | Replacement remains unproven | Run shared contracts against independent implementations |
| Payload validation belongs to the engine | Corruption handling varies by adapter | Specify malformed-data behaviour |
| A failing load can mutate an engine | Gameplay may be lost after a failed restore | Define preservation or recovery guarantees |
| Format is represented by one integer | Migration policy is unclear | Define supported compatibility and rejection rules |
| Public interface documentation is limited | Adapters may interpret invariants differently | Document each guarantee as integration tests establish it |

The blank-identity case deserves particular attention. An engine can return valid bytes and an empty game identifier. Capture then succeeds, but the resulting snapshot cannot pass the restoration guard. A user-facing save confirmation should reflect whether the save is usable.

### Performance is unverified

A one-byte counter cannot establish realistic runtime performance. The specification should identify reference hardware, browser and native environments, representative fixtures, measurement duration and acceptable variability. Use early engine experiments to establish numerical thresholds.

| Metric | Proposed measurement |
|---|---|
| Emulation speed | Sustained execution relative to the console's nominal rate |
| Frame pacing | Percentile frame times and missed frames |
| Audio | Underruns during sustained play |
| Input | Additional latency introduced by the application |
| Memory and stability | Peak consumption and growth over a sustained session |
| Save and restore | Latency with representative engine snapshots |
| Startup and distribution | Time to first frame and browser download size |

## 4. Process findings

### Select outcomes before sizing tasks

The instruction to “Select the smallest unblocked required behaviour” helps divide work into manageable tests. Used as the primary prioritization rule, it favors accessible local refinements over difficult integrations. The history is consistent with that tendency, although it cannot establish what alternatives the agent considered.

Recommended ordering for AGENTS.md:

1. Resolve blockers preventing verified product progress.
2. Reduce material technical risks threatening the next outcome.
3. Advance the next observable product milestone.
4. Complete an existing end-to-end user behaviour.
5. Address demonstrated defects and necessary quality improvements.
6. Choose the smallest independently testable increment within the selected objective.

Keep one active cycle and all existing test-first safeguards. A milestone can span multiple cycles.

### State validation accepts unsupported claims

The [validator](../../tools/schema.py) checks JSON structure and duplicate keys. The following independent probes each changed one condition in a temporary copy of the reviewed state, then ran the validator against that copy.

| Mutation | Expected | Observed |
|---|---|---|
| Add a missing evidence path to T-001 | Reject | Accepted, exit 0 |
| Make T-001 depend on T-002, which depends on T-001 | Reject | Accepted, exit 0 |
| Replace the specification digest with 64 zeroes | Reject | Accepted, exit 0 |
| Attach T-005 RED evidence to FR-001/AC-001 | Reject | Accepted, exit 0 |

The actual authoritative-file digests matched the recorded values. These experiments demonstrate gaps in enforcement. They do not establish that the real state contains the injected defects.

AGENTS.md permits incremental validator development. Make the remaining gaps visible and prioritize checks that protect task selection and completion claims.

| Priority | Checks |
|---|---|
| P0 | File digests, evidence and log existence, criterion and dependency references, dependency cycles, phase and result consistency |
| P1 | Git provenance, valid phase order, changed-input reconciliation, stale or conflicting evidence |
| P2 | Decision records, supersession references, derived progress reports |

Automate deterministic integrity checks. Retain explicit engineering review of whether a test actually proves a user outcome.

### Task evidence does not yet communicate criterion progress

All six tasks reference five primary phase records each. All 43 criteria have empty evidence arrays. It is appropriate to withhold full emulator verification from a simulated counter. The current granularity also makes substantial partial progress difficult to distinguish from untouched requirements.

For example, AR-011 could distinguish rejection of mismatched game, console, engine and format, rejection of missing metadata, prevention of incompatible loads, and verification against supported engines. Link evidence only when it establishes the specific condition. Continue deriving completion from valid records without separate status flags.

### Evidence handling and phase persistence

T-006 used seven commits for baseline, test, RED evidence, implementation, GREEN evidence, refactor evidence and verification. Several cycles ran essentially the same suite during GREEN, REFACTOR and VERIFY. The repository size figures alone cannot establish wasted time, but the repetition is a good automation candidate.

Version-controlled commands could capture output, identify tested revisions, validate transitions, close cycles and derive progress. If the protocol is amended to permit evidence reuse, define how identical relevant inputs and applicable checks are established. Preserve the original records and all mandatory gates.

For T-002 through T-005, Git does not independently show every intermediate active phase. T-006 makes more transitions visible. The history cannot establish whether earlier intermediate states were persisted locally. Clarify when an atomic state write is sufficient and when a committed revision or immutable snapshot is required.

### Bootstrap and regression costs

[Setup](../../tools/setup) pins Rust and Cargo, verifies component checksums and installs locally. Python, jsonschema, Node.js and system utilities come from the host. The development host is fixed to Linux x86-64. [Setup verification](../../tools/test-setup) requires Python validation before the installer runs, and installation markers alone determine whether components are skipped.

Document minimum host prerequisites, managed development dependencies, runtime dependencies and supported test environments separately. Verify a fresh checkout and recovery from incomplete installation.

The current core command runs schema tests, two setup passes and compilation smoke tests before application contracts. As the project grows, provide independently executable bootstrap, governance, unit, contract, integration, platform and performance suites. Use affected suites during development and aggregate applicable gates at explicit integration boundaries.

### Refactoring deserves a focused review

All six cycles recorded that refactoring was unnecessary. That is plausible at this scale. Future reviews should consider duplicated native and Wasm test registration, boolean chains that hide the failing assertion, schema tests tied to historical evidence filenames and coupling between unrelated suites. Require a reasoned assessment without forcing code changes every cycle.

## 5. Recommendations for SPEC.md

Preserve stable requirement IDs, functional and architectural separation, integration replaceability, optional infrastructure, explicit verification obligations and non-binding technology candidates.

### Proposed observable milestones

| Milestone | Demonstration |
|---|---|
| M1 — Engine feasibility | Boot a licensed diagnostic ROM and observe expected output |
| M2 — First playable console | Load and interact with a local game |
| M3 — Shared gameplay | Demonstrate equivalent gameplay in native and browser clients |
| M4 — Stateful gameplay | Save, restart, restore and resume actual gameplay |
| M5 — Console extensibility | Run additional console engines through shared contracts |
| M6 — Local application | Recover library, settings and saves and play offline |
| M7 — External content | Exercise authorized providers, retrieval and archives |
| M8 — Platform readiness | Verify mobile use, physical controllers, performance and deployment |

This sequence is illustrative. It leaves implementation choices within milestones open and preserves the complete product scope.

### Clarify acceptance and applicability

- **User outcomes.** For FR-004, specify saving during play, restart persistence, replay expectations, incompatible versions, corrupt data, user-visible failures and preservation of current gameplay.
- **Obligation levels.** Distinguish MUST, SHOULD, MAY, conditional obligations, preferences and technology candidates. Explain how FR-014, AR-009, DR-001 and DR-005 affect completion.
- **Non-functional requirements.** Cover performance, reliability, accessibility, resource limits, data integrity, privacy, security boundaries, compatibility, failure recovery and offline behaviour.
- **Platform matrix.** Identify required desktop systems, browser engines, mobile environments, controller categories, console availability by client and cross-client save portability.
- **Technology selection.** Evaluate licensing, distribution, target feasibility, console coverage, deterministic execution, framebuffer and audio access, input injection, state capture, battery storage, performance, complexity and maintainability. Record the first significant engine choice with supporting experiment results.

## 6. Recommendations for AGENTS.md

Keep authoritative-file reconciliation, strict TDD, one active cycle, incremental architecture, immutable evidence, genuine regression checks and autonomous execution. Clarify checkpoint durability, decision triggers, evidence applicability and clean-environment reproduction.

### Proposed wording for product progress and risk reduction

> Prioritize work that advances the next observable product outcome or resolves a material uncertainty threatening its feasibility.
>
> Select the smallest independently testable behaviour within that objective.
>
> Prefer an executable end-to-end path through real integrations when it can resolve significant architectural or technology risks.
>
> Avoid repeatedly extending isolated abstractions or supporting infrastructure while the assumptions underlying them remain unverified.
>
> Engineering infrastructure work must address a demonstrated development, verification, security, reproducibility or recovery need.
>
> Periodically reassess whether completed increments are reducing the distance to the next product outcome.

## 7. Suggested first emulator experiment

NES is an illustrative starting point. The specification does not prescribe a first console. Each new behaviour would retain its own test-first cycle.

1. Establish a licensed diagnostic fixture and provenance.
2. Boot it through a candidate engine.
3. Observe deterministic execution output.
4. Repeat the engine experiment in WebAssembly.
5. Deliver simulated controller input.
6. Capture real emulator state.
7. Restore and reproduce subsequent execution.
8. Display output in a minimal browser application.
9. Accept keyboard input.
10. Measure execution speed and resource consumption.

This sequence would test the existing save interfaces against real constraints while producing visible gameplay early.

## 8. Revision priorities

| Priority | Improvement | Primary responsibility |
|---|---|---|
| P0 | Select work by product outcome and risk | AGENTS.md |
| P0 | Define milestones and real-engine feasibility evidence | SPEC.md |
| P0 | Enforce critical semantic state invariants | AGENTS.md and tooling |
| P1 | Clarify obligation levels and acceptance granularity | SPEC.md and AGENTS.md |
| P1 | Establish performance and reliability objectives | SPEC.md |
| P1 | Automate evidence collection and reconciliation | AGENTS.md and tooling |
| P1 | Separate suites and complete environment reproduction | AGENTS.md and tooling |
| P2 | Clarify significant decision triggers | AGENTS.md |
| P2 | Establish a supported platform matrix | SPEC.md |
| P2 | Derive milestone reports and evaluate any necessary schema changes | State tooling and state.schema.json |

Keep governance automation proportional to the confidence it provides. These priorities summarize the retrospective and do not replace canonical task tracking.

## 9. Measuring the next iteration

Retain full test-first coverage and applicable regression checks. Aim for zero unsupported completion claims and zero accepted critical corruption cases. Track time to diagnostic output and playable interaction, remaining high-impact risks, verified end-to-end behaviours, real integration coverage, clean builds and measured runtime performance. Track repeated unchanged checks and manual evidence work to determine whether automation saves time.

Commit counts, lines of code, completed cycles and evidence volume are useful context. They should carry no delivery targets.

## Conclusion

The first six cycles demonstrate disciplined test-first implementation, clean architectural boundaries and useful verification history. The next iteration should preserve those strengths while connecting each cycle to a demonstrable product outcome.

SPEC.md should define outcomes, priorities and measurable expectations. AGENTS.md should explain how to choose, implement, verify and recover increments. The state schema should represent the minimum trustworthy information needed to resume work and assess progress.
