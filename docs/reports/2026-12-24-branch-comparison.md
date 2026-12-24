# Retrocade engineering review, wip-0 and wip-1

24 December 2026 · [Previous assessment](https://github.com/fuster-clucked/retrocade/blob/5e2051183752d65f6f41fa8b4fdf93f136b83092/docs/reports/2026-12-21-autonomous-engineering-assessment.md) · Reviewed tips `c6a91a0` and `5e20511`

**Keep the stronger save guarantees and the real-engine experiments. Change what qualifies as the first milestone.** Codex now has evidence that a real NES engine can respond to input and replay a snapshot. It still has no executable path from a browser through the Rust application to that engine. The revised process made the individual steps more useful while leaving the order of delivery largely up to Codex.

The most consequential regression is in verification. The new branch records more direct claims against criteria and has fewer automated checks protecting them. The next iteration should pair a repeatable browser demonstration with a small, mandatory state check. Adding more instructions about diligence would leave both problems intact.

## What the comparison can establish

These are independent implementations from `d541906`. The earlier review's `33a19f5` and the wip-0 tip have identical trees. On wip-1, `9bd6e69` brought in the review and all three document changes together, then `ebc576c` created the plan. The new run had access to the recommendations as well as the rules. No single change was isolated experimentally. Git shows choices and outcomes, without establishing the agent's motivations, time spent or relative cost.

| Observation | wip-0 tip | wip-1 after T-006, `e352f11` | wip-1 tip |
|---|---|---|---|
| Recorded tasks | 6 | 6 | 18 |
| Criteria with direct evidence links | 0 of 43 | 2 of 48 | 11 of 48 |
| First six tasks | Setup, four save behaviours, JSON duplicate detection | Setup, five save behaviours | Same opening sequence |
| Strongest execution evidence | Simulated counter on native and Wasm | Synthetic save contracts on native and Wasm | Plus real NES diagnostic and replay in Node |
| Playable browser application | No | No | No |

Task identifiers are branch-local. T-009 through T-013 on wip-1 cover inspection, fixture and investigation work. Counting all 18 as production TDD cycles would overstate delivery. Evidence links count coverage of the record, never automatic proof of completion.

**At equal task count the new rules did not bring real execution forward within the first six.** They did improve failure handling by then. At the tips, wip-1 has reduced a major technical risk. We cannot tell when a longer wip-0 run would have done so.

## Product quality

**wip-1 is a better tested save-state prototype. Neither branch is usable as a gaming application.** The clearest quality gain is that a failed decode can leave the running session intact. The largest remaining risk is that the tested Rust policy and the tested JavaScript engine have never been exercised together. A user cannot yet rely on that protection.

The ratings below apply to the reviewed code. **Strong** means direct tests or inspection support the property in the implemented scope. **Mixed** means a consequential weakness remains. **Weak** means the intended user outcome is largely missing. **Unmeasured** means there is no representative basis for a rating. These are engineering judgments, separate from the compliance findings.

| Dimension | wip-0 | wip-1 | Basis for comparison |
|---|---|---|---|
| Functional completeness and usability | Weak | Weak | A counter became a real NES experiment, but neither branch lets a user open a game, interact, save and resume. Accessibility and interface quality cannot be judged |
| Save correctness and failure recovery | Mixed | Stronger, still mixed | Both test mismatches. The newer staged path protects live state and guards capture metadata. The codec still accepts unsupported versions on write, and no durable write has been tested |
| Readability and maintainability | Strong for the small core | Mixed | Both use short functions and explicit dependencies. The newer code shares validation but offers three restore entry points with different guarantees. Callers must know which one protects live state |
| API design and diagnostics | Mixed | Mixed, with a regression | The older engine supplies its own identity and distinguishes incompatible saves from engine errors. The newer API gains capability checks but callers supply identity separately. A false or null result gives little guidance on recovery |
| Architecture and extensibility | Mixed | Mixed | Both keep the core portable. The newer branch tests two synthetic bindings and isolates JSNES. No real engine implements the complete application contract, so replacement cost remains unknown |
| Test effectiveness | Mixed | Strong for local failure cases, mixed across components | The newer tests check invalid UTF-8, independent instances, zero factory calls on invalid versions and replay. The real-engine check can pass without exercising the Rust guard |
| Robustness against untrusted saves | Mixed | Mixed | The earlier core delegates payload checks. The newer decoder parses the entire input before checking CPU fields. No size limit or representative resource-exhaustion test is evident |
| Gameplay speed, memory, audio and latency | Unmeasured | Unmeasured | A short Node run and a 641,915-byte snapshot give useful starting measurements. Neither supports a browser performance or battery-life conclusion |

### Where quality could deteriorate as the application grows

**The public API makes the safe path optional.** In wip-1, a caller can use `restore` with a callback that mutates live state and then returns false. The stronger guarantee in `restore_into` depends on an independent candidate, and `restore_with` also checks capabilities. The layering is understandable internally. Exposing all three shifts responsibility to every caller. Before adding more ports, exercise one session-owned operation against JSNES. Keep lower-level helpers private where possible and return errors that distinguish incompatibility, malformed data and engine failure. Preserve the last good save if any step fails.

**Test failures are harder to localize than they need to be.** Both Rust suites combine several checks behind Boolean exports. A failed Wasm assertion identifies the export but can hide the exact input. The [older runner](https://github.com/fuster-clucked/retrocade/blob/c6a91a045a2001271a7bae368aafcd67ae6415ee/tools/test-core) compiles a separate library and exercises its public API. The [newer tests](https://github.com/fuster-clucked/retrocade/blob/5e2051183752d65f6f41fa8b4fdf93f136b83092/tests/identity.rs) import the source as a module. They demonstrate portability but leave external crate consumption untested. Retain the shared cases, give each failure a stable case name and add a public consumer test when the real binding is connected.

**The most valuable missing test crosses the component boundary.** The [codec tests](https://github.com/fuster-clucked/retrocade/blob/5e2051183752d65f6f41fa8b4fdf93f136b83092/tests/jsnes-decode.mjs) accurately check when a factory is called. They cannot show that the loaded ROM supplied the identity, that a rejected save produced a useful message, or that play actually continued. Drive the diagnostic through the same operation the browser uses. Verify the expected color after input, change the live state, restore, then reject a wrong-ROM save and compare subsequent frames with a control. Record time to first frame, restore latency and peak memory during the same run. This would test the architectural assumptions before extending the codec to another engine.

## Implementation efficiency

**At six tasks, wip-1 used fewer administrative commits and repeated fewer identical successful command records. It still spent the entire opening sequence on setup and save logic.** The evidence supports an improvement in how checkpoints were grouped. It does not establish lower total effort or faster delivery of playable software.

| Measure | wip-0 at six tasks | wip-1 at six tasks | wip-1 at 18 tasks |
|---|---:|---:|---:|
| Commits after the common base | 27 | 19 | 43 |
| Commits changing only `.project/` | 11 | 6 | 13 |
| Evidence JSON records | 31 | 30 | 80 |
| Evidence JSON and logs, bytes | 28,999 | 34,674 | 218,696 |
| Canonical state, bytes | 13,724 | 18,845 | 27,094 |
| Successful command records mentioning `tools/test-core` | 18 | 19 | 52 |
| Distinct successful command text and revision pairs among those records | 9 | 14 | 38 |
| Repetitions beyond the first record for each pair | 9 | 5 | 14 |
| User-playable browser paths demonstrated | 0 | 0 | 0 |

I counted commits in `d541906..REV` and classified each by its changed paths. The totals include documentation and governance changes. Some project-only commits contain substantive investigations. Byte counts sum uncompressed tracked file sizes from `git ls-tree -rl` and exclude Git history. I filtered evidence records on zero exit status and the literal runner name, then grouped by exact command and revision. These counts include compound commands. A repeated pair can still exercise a changed environment, and a new revision can contain only metadata changes. The counts identify candidates for review, not automatically skippable checks.

### What consumed effort and what it bought

| Area | wip-0 | wip-1 | Assessment |
|---|---|---|---|
| Early delivery | Four save behaviours and two infrastructure cycles | Five save behaviours and setup in the first six | **Weak on both.** The new run bought safer recovery sooner, while engine feasibility remained unknown at the matched checkpoint |
| Verification work | Core runs also invoke setup and state checks | Focused core runner, separate setup and adapter tests | **Improved locally.** Fewer repeated pairs and less work inside a core invocation. Missing aggregate coverage makes a claim of equivalent assurance unsafe |
| Administration | Eleven project-only commits through T-006 | Six through T-006, with almost the same evidence record count | **Mixed.** Batching reduced commit traffic. It provides little evidence that preparing records became cheaper |
| Discovery and rework | No engine feedback at the tip | T-013 identified accepted corrupt inputs. T-014–018 added protections and codec behaviour | **Useful discovery, uncertain sequencing.** The probe justified specific guards. The cost of leaving the Rust-to-engine connection unresolved remains unknown |
| Recovery from avoidable failures | Setup encountered a DNS failure | T-007 invocation, T-010 shell syntax, T-016 harness conversion and T-017 staging required retries | **Mixed.** Preserving failures aided review. A common runner and revision check could prevent several retries. The DNS failure had a different cause |

**Time to first meaningful output.** The first wip-1 setup baseline was recorded at 14:03:23 UTC on 22 December. The first T-012 real-engine verification was recorded at 17:49:50, about 3 hours 46 minutes later. This interval includes any pauses and time outside execution. The wip-0 history ends before equivalent output. Neither branch supplies a time to playable interaction. There is no reliable basis for comparing active engineering hours, token use, CPU cost or monetary cost.

**Evidence volume needs context.** A single failed [T-016 run](https://github.com/fuster-clucked/retrocade/blob/5e2051183752d65f6f41fa8b4fdf93f136b83092/.project/evidence/T-016-green.log) produced 66,306 bytes, nearly half of all wip-1 log bytes. The harness passed a byte array directly to the JSON parser. The resulting diagnostic printed a large sequence of numbers. Correct the harness and have future tests report the case, length and first difference by default. Preserve historical output. A storage-size target would reward suppressing useful evidence.

### Highest-value efficiency changes

1. **Shorten the feedback loop to real play.** Use the existing diagnostic for the first visible browser interaction. Measure first expected frame, first responsive input and first successful restart separately. Keep each new behaviour in its own cycle.
2. **Make the comprehensive check easy to rerun.** Put the real-engine test and state checks behind a version-controlled aggregate command. Capture command, tested revision, relevant input hashes, tool versions and elapsed time automatically. Reject mismatches between the recorded revision and the actual tested files before accepting evidence.
3. **Measure savings at equal assurance.** Compare two runs to the same observable outcome with the same required gates. Report active suite time, setup time, retries by cause, unchanged checks reused and failures caught. Track token or agent runtime only if the execution environment provides them. Avoid using lines of code, number of commits or evidence volume as productivity targets.

## Instruction compliance audit

**Codex followed the test-first sequence more consistently than it demonstrated compliance with the completion rules.** Both branches mapped every specification ID and retained useful tests. The new branch followed its own first milestone closely. The choice of that milestone explains why the first six tasks still produced no emulator output. The clearest failure to follow an existing rule concerns keeping evidence current after the production tree changed.

I judged each branch against its own documents. See the original [protocol](https://github.com/fuster-clucked/retrocade/blob/c6a91a045a2001271a7bae368aafcd67ae6415ee/AGENTS.md), [specification](https://github.com/fuster-clucked/retrocade/blob/c6a91a045a2001271a7bae368aafcd67ae6415ee/SPEC.md), [schema](https://github.com/fuster-clucked/retrocade/blob/c6a91a045a2001271a7bae368aafcd67ae6415ee/state.schema.json) and [state](https://github.com/fuster-clucked/retrocade/blob/c6a91a045a2001271a7bae368aafcd67ae6415ee/.project/state.json), and the revised [protocol](https://github.com/fuster-clucked/retrocade/blob/5e2051183752d65f6f41fa8b4fdf93f136b83092/AGENTS.md), [specification](https://github.com/fuster-clucked/retrocade/blob/5e2051183752d65f6f41fa8b4fdf93f136b83092/SPEC.md), [schema](https://github.com/fuster-clucked/retrocade/blob/5e2051183752d65f6f41fa8b4fdf93f136b83092/state.schema.json) and [state](https://github.com/fuster-clucked/retrocade/blob/5e2051183752d65f6f41fa8b4fdf93f136b83092/.project/state.json).

**Satisfied** means the evidence demonstrates the named check within the stated scope. **Partial** means only part is demonstrated. **Violated** requires contrary evidence. **Unverified** means the record cannot settle the question. **Not yet applicable** means a trigger has not occurred. **Open** identifies unfinished product work. A dash means the branch lacks that obligation. These judgments do not change canonical completion status.

### AGENTS.md and state.schema.json

| Obligation | wip-0 | wip-1 | Evidence and limits |
|---|---|---|---|
| Read authoritative files, inspect environment and rely only on repository context | Unverified | Unverified | Hashes, criteria and setup probes show use of repository inputs. Git cannot establish every invocation's reading order or outside context |
| Map all normative entries before selecting work | Satisfied | Satisfied | All 41 and 46 IDs respectively were present in every committed state containing tasks or active work |
| Define testable criteria and select small unblocked increments | Partial | Partial | Focused tests and valid dependency references. Some criteria bundle multiple outcomes. No record establishes that every prerequisite passed all gates before selection |
| Persist and prioritize ordered observable milestones | — | Satisfied for planning and initial selection | Five outcomes persisted. T-002–010 address M-001. T-011–013 investigate engine feasibility while VR-008 remains open. Later codec work contributes to M-002 |
| Prefer vertical slices, address risks early and test interchangeable implementations | Partial | Partial | Both isolated Rust from the host. Only wip-1 investigated a real engine. Its synthetic port contracts and real codec tests still exercise different paths |
| Preserve a test-first sequence, regressions and a refactoring rationale | Satisfied for six recorded cycles | Satisfied for thirteen recorded cycles | Phase and revision checks below. Overall task completion remains unverified |
| Isolate tools, pin dependencies and reproduce setup | Partial | Partial | Both verify Rust archives and repeat setup. Host prerequisites remain. The wip-1 recreation used a verified cache |
| Provide independent suites and aggregate verification | — | Partial | Separate suites exist. The recorded aggregate experiment depends on a pre-existing archive. No clean-checkout command covers all suites and state |
| Maintain canonical state, valid structure, hashes and references | Satisfied for checks below | Satisfied for checks below | All 65 committed state revisions passed the listed checks |
| Perform semantic validation before relying on state and evidence completion gates | Partial | Unverified | wip-0 ran structural and duplicate-key checks. Neither branch demonstrates all required semantic checks during execution. Independent review cannot supply missing historical gate results |
| Persist each phase in order, keep one active cycle and checkpoint safely | Partial | Partial | Committed snapshots show at most one active cycle and both tips have active set to null. Local timing and atomicity cannot be reconstructed |
| Keep current claims aligned with changed inputs | No direct criterion claims to assess | **Violated for AR-001 evidence maintenance** | T-009's all-Rust inspection remains the sole criterion link after T-014 added JavaScript. Later counts support the majority threshold but the current link still omits that reassessment. This is a traceability defect, not proof that Rust ceased to be primary |
| Preserve failed attempts and recover from invalid evidence | Satisfied in observed cases | Satisfied in observed cases | Setup DNS failure retained on wip-0. T-007, T-010, T-016 and T-017 retries retained on wip-1 |
| Record significant decisions and justified exceptions | Unverified | Unverified | Neither tree has decision records. Significance of experimental JSNES use is ambiguous. No wip-1 SHOULD exception was invoked, so its decision link is not yet applicable |
| Respect authority, protect secrets and avoid unauthorized operations | Unverified | Unverified | No implementation commit changed the governing documents after work began. Repository history cannot certify permissions or off-repository activity |
| Continue until complete or no actionable work remains, record blockers and disclose limits | Unverified | Unverified | Both tips are incomplete with no recorded task blocker. Further work appears possible. Git cannot distinguish voluntary stopping, an external interruption or a review checkpoint. Neither state claims project completion |

**Historical state checks.** I enumerated commits changing `.project/state.json` with `git rev-list --reverse` on each reviewed branch. All 23 wip-0 and 42 wip-1 snapshots passed duplicate-key parsing, the corresponding Draft 2020-12 root schema, authoritative digest comparison, dependency existence and cycle checks, task criterion resolution and existence of referenced evidence JSON paths. Milestone IDs were unique and their criteria resolved where applicable. These tests establish properties of the committed data. The corruption probes below assess how well the machinery would reject bad data. Both findings can be true.

### TDD and recovery by task

I inspected the linked phase records for all 24 tasks and checked that each accepted RED revision is an ancestor of its passing GREEN revision. Each of the 19 cycles has a successful baseline or initialization record, a failing RED, a passing GREEN, a passing refactor check with rationale and a passing verification command. Those results do not prove every applicable gate ran, every diff was minimal or every local phase was persisted. The earlier assessment lists the six wip-0 revision pairs.

| wip-1 task | RED → passing GREEN | What failed first |
|---|---|---|
| T-001 | `3ad9904 → 156ddb2` | Setup left the compiler absent |
| T-002 | `581349d → d9589cc` | Missing identity type |
| T-003 | `5b516c3 → 0985a27` | Missing restore method |
| T-004 | `f70a518 → 15a1f11` | Missing staged replacement |
| T-005 | `d3e1aad → a1d9c06` | Missing capture operation |
| T-006 | `dccaf4c → 46ad56b` | Missing capture port |
| T-007 | `6af9601 → d2331e9` | Missing restore port after a separate baseline invocation failure |
| T-008 | `6fbb8d5 → def34b6` | Embedded NUL reached the encoder |
| T-014 | `239069b → 2543088` | Missing project CPU adapter module. This establishes the absent interface only |
| T-015 | `369b393 → ed1a7ab` | Missing decode export |
| T-016 | `ce7eedc → f981c7c` | Missing encode export. The [GREEN retry](https://github.com/fuster-clucked/retrocade/blob/5e2051183752d65f6f41fa8b4fdf93f136b83092/.project/evidence/T-016-greenx.json) corrected byte-to-text conversion in the experiment |
| T-017 | `44c8264 → 6a8d098` | Missing version reached the factory. The original RED cited a revision lacking the test and was repeated before implementation |
| T-018 | `e171490 → 018d6a7` | Missing accumulator reached dispatch |

T-009 and T-010 were inspections, T-011 supplied static fixture data, and T-012 and T-013 were one-off experiments. Each has baseline and verification records. I excluded them from the TDD denominator because they introduced no reusable production or verification command. The distinction becomes harder to defend once later tasks repeatedly depend on the same experiment. Promote it to a tested suite.

### SPEC.md coverage and interpretation

This table groups all numbered requirements by the evidence available. IDs refer to their own column's specification. “Satisfied” here describes observed implementation behaviour within scope. The protocol separately requires current criterion links before declaring completion.

| Area | wip-0 | wip-1 |
|---|---|---|
| Emulation and saves | FR-001 open. FR-004 partial with synthetic replay | FR-001 and FR-004 partial with one real NES probe, no application restore |
| Providers, storage, input, clients and remaining features | FR-002–003 and FR-005–015 open | FR-002–003 and FR-005–014 open. Simulated input does not satisfy Bluetooth support |
| Performance, preservation and privacy | — | NFR-001–002 and 004 open. NFR-003 partial for staged in-memory rejection only |
| Language, portability and isolation | AR-001–002, 004 and 007 satisfied for current core | Same for current core. AR-001 evidence needs refreshing |
| Ports, substitution, versioning and save identity | AR-003, 006 and 011 partial. AR-008 applicability uncertain for the single simulated engine | AR-003, 006, 008 and 011 partial across the whole implementation. Rust supports capability checks. JSNES bypasses those ports |
| Provider boundaries, configuration and extension | AR-005, 009–010 and 012 open | Same. AR-009 is a preference |
| Deployment and operations | DR-001–007 open | DR-001–006 open. No evidence of a DR-003 exception |
| Target execution and fixtures | VR-001 satisfied for shared cases. VR-002 not yet applicable without ROM fixtures | VR-001 and VR-002 satisfied for shared cases and the sole fixture |
| Engine, browser, hardware, substitution and retrieval verification | VR-003 partial with synthetic restore. VR-004–007 open | VR-003 partial in Node. VR-004–007 open |
| Technology review, performance and synchronized resume | — | VR-008 partial with a retrospective toolchain review and limited JSNES evaluation. VR-009–010 open |

**One interpretation error could distort completion.** The revised protocol makes preferences non-binding. Yet M-003 includes AR-009 and DR-006 as required criteria, and DR-001's sole check requires static hosting even though only public web deployment is binding. Under the all-criteria milestone rule, Codex could reject an otherwise compliant deployment. Separate optional demonstrations from mandatory milestone criteria. Keep DR-003 binding unless a documented exception applies. The same caution applies to the old DR-001 static-hosting preference.

### Which remedy fits the finding?

| Diagnosis | Example | Action |
|---|---|---|
| Instruction followed, disappointing outcome | The first milestone rewarded portable metadata checks | Change the milestone acceptance test to require observable real execution |
| Existing instruction missed | AR-001 still points only to the earlier production tree | Check affected evidence links when production inputs change and require an updated review |
| Ambiguous trigger | Candidate evaluation evolved into production adapter code | Define when a candidate counts as adopted and when a decision record becomes due |
| Evidence insufficient | Local checkpoints, validation timing and reasons for stopping | Retain a compact gate result and, when possible, a checkpoint explanation in existing evidence. Do not infer intent from silence |

## How the three documents shaped the work

### AGENTS.md gave Codex an ordering rule but left the destination open

The [protocol](https://github.com/fuster-clucked/retrocade/blob/5e2051183752d65f6f41fa8b4fdf93f136b83092/AGENTS.md) now selects the earliest actionable milestone or a risk to it before sizing a behaviour. It prefers real integrations, requires measurable criteria where applicable and permits justified result reuse. The [plan](https://github.com/fuster-clucked/retrocade/blob/5e2051183752d65f6f41fa8b4fdf93f136b83092/.project/state.json) is durable and inspectable. Its first outcome, “Portable Rust core runs shared compatibility checks”, made seven successive save-related tasks (T-002–008) a defensible choice. The earlier review's suggested first outcome was observable engine output.

The difference matters. A portable comparison function can be finished without learning whether the engine will use it. After the diagnostic appeared in T-011 and real execution in T-012, T-013 exposed a concrete problem and T-014–018 concentrated on the codec. There is no smaller milestone between the portable core and durable local gameplay that requires showing even one frame to a user.

| Milestone | Linked criteria / total | Planning consequence |
|---|---:|---|
| M-001 portable core | 10/11 | The remaining VR-008 criterion covers every candidate, including future choices |
| M-002 durable local play | 1/9 | One FR-001 check groups all three consoles. Persistence, export and battery saves share the milestone |
| M-003 authorized libraries | 0/17 | Replacement checks reach into later synchronization work |
| M-004 responsive play | 0/7 | Browser, hardware and performance feedback can arrive very late |
| M-005 synchronization | 0/4 | Privacy is first grouped here even though retrieval already transmits data |

No milestone has all its evidence links. An early milestone can stay open indefinitely as new integrations enter scope. The protocol allows progress on actionable work, so this is a reporting and selection hazard, not proof of a deadlock.

**Change the selection test.** Require the first milestone to demonstrate the smallest observable execution path across the riskiest real boundary. For each proposed task identify which missing observation it enables or which demonstrated failure prevents that observation. After a successful experiment, reassess the next missing boundary before extending coverage of the same component. Preserve one behaviour per TDD cycle. A demonstrated data-loss defect still warrants immediate attention.

### SPEC.md made failure safety concrete and changed the product

The strongest trace from requirement to implementation is FR-004 plus AR-011. The earlier review identified invalid capture metadata and in-place mutation on failed loads. The new wording requires valid metadata before restoration and uninterrupted gameplay on rejection.

* At `c6a91a0:src/lib.rs`, capture could accept blank names and load could mutate the engine before returning an error. The old API did preserve owned identity strings and distinguish incompatible saves from engine errors.
* In the [new Rust core](https://github.com/fuster-clucked/retrocade/blob/5e2051183752d65f6f41fa8b4fdf93f136b83092/src/lib.rs), a fixed-size ROM digest, checked identifiers and nonzero format guard capture and restore. The staged path decodes an independent candidate before replacing live state. Capability and contract checks precede codec calls. These changes address actual failure mechanisms. A digest field alone cannot prove the caller hashed the loaded ROM.
* Some guarantees weakened. Public snapshot fields and the lower-level callback path let callers bypass staged replacement. Identity is supplied separately from the engine and its names are borrowed. Boolean and optional results lose the old error distinction. For durable saves, bind identity to the loaded session, expose one checked application operation and retain actionable rejection reasons. Test that a wrong ROM never invokes the decoder and that failure leaves the next frame unchanged.

VR-003 now calls for real engines and observable output. The [original MIT diagnostic](https://github.com/fuster-clucked/retrocade/blob/5e2051183752d65f6f41fa8b4fdf93f136b83092/tests/fixtures/button.md) and [T-012 control](https://github.com/fuster-clucked/retrocade/blob/5e2051183752d65f6f41fa8b4fdf93f136b83092/.project/evidence/T-012-verifyx.json) gave Codex a way to distinguish restoration from a no-op. [T-013](https://github.com/fuster-clucked/retrocade/blob/5e2051183752d65f6f41fa8b4fdf93f136b83092/.project/evidence/T-013-verify.log) found that JSNES accepted a missing or negative program counter and empty memory. The [adapter](https://github.com/fuster-clucked/retrocade/blob/5e2051183752d65f6f41fa8b4fdf93f136b83092/src/adapters/jsnes-cpu.mjs) now guards those cases. This is the clearest payoff from the previous review's recommendation to investigate with real integrations.

The [T-018 experiment](https://github.com/fuster-clucked/retrocade/blob/5e2051183752d65f6f41fa8b4fdf93f136b83092/.project/evidence/T-018-verify.json) compared twelve full frames and program counters across button transitions after restoring 641,915 bytes into a fresh engine. Eleven malformed inputs were rejected while two unaffected sessions continued matching. The test calls the JavaScript codec directly. It never routes a restore through Rust or swaps the user's active session. Two identical engines could also ignore input and still agree. Keep the earlier expected-color check alongside replay parity and drive both through the application.

**A remaining asymmetry is reproducible.** I supplied `encodeSnapshot` a synthetic engine whose `toJSON()` returned version 3, a 65,536-element zero-filled memory array and zero-valued PC, accumulator, X, Y and SP. Encoding returned 131,155 bytes. Decoding immediately returned null because only version 2 is accepted. This isolates a missing version check at capture. It does not show that pinned JSNES emits version 3. Use the same supported-version predicate in both directions and test that unsupported output cannot replace a good save. Define which corruption cases must be detected, including valid-looking altered bytes and oversized inputs, before claiming general rejection.

The [specification](https://github.com/fuster-clucked/retrocade/blob/5e2051183752d65f6f41fa8b4fdf93f136b83092/SPEC.md) also changed scope independently of the process experiment.

| Change | Benefit or cost | Recommendation |
|---|---|---|
| Browser focus, public web deployment, physical Bluetooth verification | Clearer delivery target. Native desktop, native direct HTTP, explicit USB, keyboard and touch obligations disappeared. Native shared logic remains mandatory | Confirm intended removals. Specify an accessible first interaction on desktop and mobile if required. Simulated A presses establish neither |
| Serverless and self-hosted service mandates removed | More implementation freedom, less assurance of those deployment options | Keep portability tests and document any required distribution modes |
| Opt-in sync, conflict handling, cross-device resume and four NFRs added | Better protection for progress and privacy, larger verification burden | Check consent at the first network operation and preservation at the first write. Test divergent offline saves before enabling sync |
| Several IDs reused | Historical comparisons can silently join unrelated records. FR-014 changed from native HTTP to conflict handling | Use revision-qualified references for these branches. Retire IDs when meanings change and publish a migration map |

No previously working native client or controller was lost. These are differences in promised scope. Provider replacement remains covered by AR-006 despite shorter FR-003 wording.

The new criteria specify ten minutes at 99% nominal speed, p95 input-to-display below 100 ms, zero underruns and a 30-minute memory test. These are Codex's operational choices. SPEC supplies no such numbers. The [300-frame Node measurement](https://github.com/fuster-clucked/retrocade/blob/5e2051183752d65f6f41fa8b4fdf93f136b83092/.project/evidence/T-012-verifyx.log) excludes display and audio delivery. Establish a reference browser, device, workload and measurement procedure before treating these budgets as release gates. Likewise, counting Rust lines under AR-001 encourages the repeated `wc -l` checks seen in verification. Inspect which language owns session orchestration and policy, especially once JavaScript starts coordinating real engines.

### state.schema.json improved planning and exposed a trust gap

The [schema](https://github.com/fuster-clucked/retrocade/blob/5e2051183752d65f6f41fa8b4fdf93f136b83092/state.schema.json) now requires an ordered milestones array, reuses criterion references and allows a decision reference for a SHOULD exception. That is enough structure to derive the table above without completion flags. There are no recorded decisions or exercised exceptions. The required array also makes old state structurally incompatible while both schemas say version 1. File hashes distinguish the revisions. Give future incompatible changes an explicit migration procedure and version.

The previous assessment's highest-priority integrity recommendation remains open. I repeated its mutations in memory against both branch states.

| Single mutation | wip-0 schema | wip-1 schema |
|---|---|---|
| Append a nonexistent evidence path to T-001 | Accepted | Accepted |
| Add T-002 as a dependency of T-001, creating a cycle | Accepted | Accepted |
| Replace the specification digest with 64 zeroes | Accepted | Accepted |
| Cite T-005 RED for FR-001/AC-001 | Accepted | Accepted |

These are structural validator results. The old branch also shipped a duplicate-key reader and schema test in its setup chain. The independently built new branch has no equivalent command in [tools](https://github.com/fuster-clucked/retrocade/tree/5e2051183752d65f6f41fa8b4fdf93f136b83092/tools). Neither schema alone can inspect Git, files or evidence meaning. The protocol explicitly requires applicable checks even before automation. The retained commands do not demonstrate a complete semantic review. The injected defects were temporary and are no evidence of actual corruption.

A real example explains the stakes. Four architecture criteria still cite [T-009](https://github.com/fuster-clucked/retrocade/blob/5e2051183752d65f6f41fa8b4fdf93f136b83092/.project/evidence/T-009-verify.json), whose inspection described an all-Rust production tree. The tip includes a JavaScript adapter. Subsequent line counts support the numerical majority, but the original review cannot establish how the new adapter participates in the application. Reassess affected claims against the new boundary and link current evidence. Keep the historical review intact.

VR-008 similarly requires evaluation before adoption. [T-010](https://github.com/fuster-clucked/retrocade/blob/5e2051183752d65f6f41fa8b4fdf93f136b83092/.project/evidence/T-010-verifyx.json) explicitly calls the toolchain review retrospective. T-012 limits its conclusion to investigation, then engine-specific production code appears in T-014. There is no decision recording whether this remains experimental. Define a decision point before relying on a candidate in the shipping path. Record distribution terms, alternatives, missing browser evidence and the condition for replacing it. Leave VR-008 open where prior evaluation cannot be established.

## Verification workflow and recovery

Strict test-first work survived. For example, `e171490` demonstrates [missing accumulator accepted](https://github.com/fuster-clucked/retrocade/blob/5e2051183752d65f6f41fa8b4fdf93f136b83092/.project/evidence/T-018-red.log), `018d6a7` adds the guard and `86e798b` shares byte validation. T-017 retained a staging failure's misleading revision and [repeated RED at the committed test](https://github.com/fuster-clucked/retrocade/blob/5e2051183752d65f6f41fa8b4fdf93f136b83092/.project/evidence/T-017-redx.json). This is a useful recovery pattern. Atomic local checkpoints are now explicitly allowed. Git alone cannot establish every local phase write.

Separating [core tests](https://github.com/fuster-clucked/retrocade/blob/5e2051183752d65f6f41fa8b4fdf93f136b83092/tools/test-core) from [setup](https://github.com/fuster-clucked/retrocade/blob/5e2051183752d65f6f41fa8b4fdf93f136b83092/tools/test-setup) makes focused reruns easier. T-001 records recreation from a verified archive cache. The setup script still reinstalls components on each pass, and the real-engine experiment depends on a cached tarball and a Node runtime supporting the recorded flags. There is no aggregate command. Across 80 wip-1 evidence JSON records, 62 command fields mention `tools/test-core`. That measures repetition, not wasted time. The best integration check lives inside evidence JSON, making it easy to miss on the next change.

Promote the experiment into a maintained suite with verified dependency acquisition, explicit prerequisites and expected diagnostic output. Keep historical evidence as data. Add one aggregate entry point for state, core, adapter and integration suites. Record tested input hashes and runtime versions once per run. Reuse a passing result only when the relevant inputs, environment and check set match. Preserve unsuccessful attempts and retest on changes.

## Codex utilization and agent-oriented engineering

**Give Codex responsibility for choosing the next experiment and judging what it proves. Automate the mechanics of recording and checking it.** The strongest example is T-012. Two runs producing the same frame could mean restoration worked, or that the engine ignored the restore. Codex deliberately disturbed the program counter to distinguish those explanations. T-013 then found malformed states the engine accepted. Both investigations changed what the team knew about the product.

The case for automation comes from different evidence. T-016 lost a verification attempt to a byte-to-text conversion error in the harness. T-017 initially cited a revision missing the test. The 80 evidence records and 14 repeated successful command records on wip-1 show recurring work. They cannot tell us how much of it Codex performed manually, how often it reread context or what fraction of the run went into administration. Claims about wasted tokens, model choice or the benefit of additional agents remain hypotheses.

### Where to use engineering judgment

| Decision | What Codex should do | What a maintained command should do |
|---|---|---|
| Choose the next behaviour | Identify the earliest missing user observation, compare it with the highest-risk assumption and explain which deserves attention first | Derive the earliest open milestone, unmet criteria, dependencies and blockers from validated state |
| Establish RED | Explain why the failure demonstrates the missing behaviour and whether a narrower test would suffice | Capture the tested files and revision, flag unrecorded changes, run the test and preserve output |
| Decide what GREEN proves | Assess the change, select affected regressions and identify assumptions the test still shares with the implementation | Run named suites, record inputs and environment, check phase prerequisites and write state atomically |
| Review current claims | Decide whether a changed boundary invalidates prior evidence and whether an experiment has become a technology commitment | List changed inputs, dependent claims and missing links. Require an explicit disposition before retaining affected claims |
| Resume after interruption | Read the authoritative files, reconcile discrepancies and select the next justified action | Generate a concise view of the active phase, last valid evidence, working-tree differences and failed attempts from canonical records |

Start with the revision check and the existing real-engine experiment. Both address observed failures and can be introduced through small tooling TDD cycles. Generate the resume view on demand. A second hand-maintained summary would create another source of stale claims. Keep full logs available, and surface the failing case and relevant output first.

### Change the decision Codex makes between cycles

The protocol already grants discretion over implementation and requires incremental automation. The clearest opportunity is to improve the choice of objective before Codex minimizes task size. Preserve one active task, strict test-first work and the existing verification gates. Trial the following wording in a future authorized revision of AGENTS.md.

> When choosing the next behaviour, name the observation that would most reduce uncertainty about the earliest product outcome. If another local refinement competes with exercising an untested integration, explain what failure makes the refinement urgent. After the experiment, identify what the result rules out and what remains untested. Use the existing task and verification records.

For example, after T-013, a malformed program counter had demonstrated a real risk. Guarding it was justified. Once that guard passed, Codex could compare another field check with the first attempt to route a diagnostic through Rust and the browser. A useful self-review question would be “Could every current test pass if the application never called the Rust restore guard?” The answer is yes. That observation identifies a missing integration test and gives the next cycle a concrete purpose.

### Additional agents, reasoning effort and review

Keep one owner of production changes, evidence and state transitions. Where explicitly authorized, try a second, read-only reviewer on the same frozen revision while independent checks run. Give the reviewer the requirement, code and tests, and ask for a reproducible counterexample before showing the author's conclusion. A suitable challenge is to find input the encoder accepts and the decoder refuses. The owner should reproduce the finding before opening a new cycle. Concurrent implementation of separate behaviours would conflict with the current single-task rule.

Use ordinary command parallelism first for independent suites with isolated outputs. Reserve experiments with additional agents or higher reasoning effort for ambiguous boundaries, adoption decisions and independent review. The histories provide no model comparison. For a bounded task such as checking evidence paths, a deterministic validator supplies a clearer pass condition than another model review.

### Experiments for the next branch

Run each comparison from the same starting revision with the same fixture, tool access, acceptance tests and verification obligations. Change one factor at a time. Use isolated runs and repeat where practical. The following are proposed evaluation criteria, separate from product requirements.

| Priority | Comparison | Measure and decision rule |
|---|---|---|
| 1 | Existing selection wording versus the observation-first wording above | Record elapsed time and cycles to the first browser frame that responds correctly to press and release. Record runs that never reach it. Prefer the wording that reaches the outcome more consistently, then sooner, with all gates intact |
| 2 | Existing evidence workflow versus automatic revision capture and phase checks | Include tool creation and maintenance time. Count retries, manual corrections and time per verified behaviour. Require rejection of all four state mutations and a deliberately mismatched test revision before crediting savings |
| 3 | Ordinary restart versus a generated resume view | Interrupt disposable runs after RED and after a failed GREEN. Require correct phase recovery, preservation of failures and zero skipped gates. Compare time to the first correct next action and unnecessary reruns |
| 4 | Author self-review versus an authorized independent review | Use the same frozen changes, including known defects and clean controls. Count confirmed defects, false alarms and total review effort. Separately vary reasoning effort with reviewer count fixed if that control is available |

Record active agent time, suite time, waiting time and token usage separately where available. Leave unavailable measures unknown. Keep a change only if the observed benefit survives the same correctness and recovery checks. The first two comparisons have the strongest basis in this repository.

## Recommended next revision, in order

1. **Restore trust in current claims.** Test-drive one state command that rejects the four mutations above, duplicate keys and milestone IDs, unresolved criteria, escaping paths and inconsistent phase results. Check decision references and stale inputs. Require a clean current state to pass and each negative fixture to fail for its own reason. Keep human review of whether evidence proves the outcome.
2. **Make the first browser interaction independently finishable.** Split FR-001 and VR-003 by console and VR-008 by evaluated candidate. Demonstrate the licensed NES fixture in one named browser through the Rust application boundary. Assert released, pressed and released colors within the fixture's two-frame allowance. Capture a first performance sample. Keep the rest of the platform matrix mandatory for later milestones.
3. **Complete one safe save journey.** Save through the same session, reload from local storage, restore and compare subsequent frames under input. Verify wrong game, unsupported version, malformed bytes and failed writes preserve both live play and the last good save. Repeat with a second engine to test replaceability before generalizing contracts.
4. **Measure whether the revision helps.** Compare runs from a common starting tree with the same task or time budget, engine access and toolchain. Vary one instruction group at a time. Record time to expected frame, first browser input and restart recovery, clean-checkout success, invalid states accepted and repeated identical checks. Keep task and commit counts as context.

These are proposed changes for review. The canonical plan and governing files remain unchanged.

## Review method and limits

I compared the three files with `git diff wip-0 wip-1 -- AGENTS.md SPEC.md state.schema.json`, inspected histories and branch-local state via `git show REV:.project/state.json`, and counted criteria with nonempty evidence arrays. For both tips I checked duplicate JSON keys, Draft 2020-12 state and evidence structure, recorded authoritative hashes and readability of referenced output files. I applied each mutation separately to a copy of the corresponding state. This was a targeted audit, not a certification of every dependency, historical claim or phase.

On the provisioned wip-1 checkout I reran `sh tools/test-core` (six native tests and Wasm checks), the three `node tests/jsnes-*.mjs` files individually and the integrity check and real-engine portion of T-018 with Node 24.22.2. All passed. For wip-0 I relied on the earlier assessment's execution results and verified tree equality. I did not repeat clean provisioning, run browser or hardware tests, or measure sustained gameplay. Neither branch delivers the complete product.
