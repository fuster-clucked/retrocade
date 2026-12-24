# Retrocade engineering review, wip-0 and wip-1

24 December 2026 · [Previous assessment](2026-12-21-autonomous-engineering-assessment.md) · Reviewed tips `c6a91a0` and `5e20511`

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

## How the three documents shaped the work

### AGENTS.md gave Codex an ordering rule but left the destination open

The [protocol](../../AGENTS.md) now selects the earliest actionable milestone or a risk to it before sizing a behaviour. It prefers real integrations, requires measurable criteria where applicable and permits justified result reuse. The [plan](../../.project/state.json) is durable and inspectable. Its first outcome, “Portable Rust core runs shared compatibility checks”, made seven successive save-related tasks (T-002–008) a defensible choice. The earlier review's suggested first outcome was observable engine output.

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
* In the [new Rust core](../../src/lib.rs), a fixed-size ROM digest, checked identifiers and nonzero format guard capture and restore. The staged path decodes an independent candidate before replacing live state. Capability and contract checks precede codec calls. These changes address actual failure mechanisms. A digest field alone cannot prove the caller hashed the loaded ROM.
* Some guarantees weakened. Public snapshot fields and the lower-level callback path let callers bypass staged replacement. Identity is supplied separately from the engine and its names are borrowed. Boolean and optional results lose the old error distinction. For durable saves, bind identity to the loaded session, expose one checked application operation and retain actionable rejection reasons. Test that a wrong ROM never invokes the decoder and that failure leaves the next frame unchanged.

VR-003 now calls for real engines and observable output. The [original MIT diagnostic](../../tests/fixtures/button.md) and [T-012 control](../../.project/evidence/T-012-verifyx.json) gave Codex a way to distinguish restoration from a no-op. [T-013](../../.project/evidence/T-013-verify.log) found that JSNES accepted a missing or negative program counter and empty memory. The [adapter](../../src/adapters/jsnes-cpu.mjs) now guards those cases. This is the clearest payoff from the previous review's recommendation to investigate with real integrations.

The [T-018 experiment](../../.project/evidence/T-018-verify.json) compared twelve full frames and program counters across button transitions after restoring 641,915 bytes into a fresh engine. Eleven malformed inputs were rejected while two unaffected sessions continued matching. The test calls the JavaScript codec directly. It never routes a restore through Rust or swaps the user's active session. Two identical engines could also ignore input and still agree. Keep the earlier expected-color check alongside replay parity and drive both through the application.

**A remaining asymmetry is reproducible.** I supplied `encodeSnapshot` a synthetic engine whose `toJSON()` returned version 3, a 65,536-element zero-filled memory array and zero-valued PC, accumulator, X, Y and SP. Encoding returned 131,155 bytes. Decoding immediately returned null because only version 2 is accepted. This isolates a missing version check at capture. It does not show that pinned JSNES emits version 3. Use the same supported-version predicate in both directions and test that unsupported output cannot replace a good save. Define which corruption cases must be detected, including valid-looking altered bytes and oversized inputs, before claiming general rejection.

The [specification](../../SPEC.md) also changed scope independently of the process experiment.

| Change | Benefit or cost | Recommendation |
|---|---|---|
| Browser focus, public web deployment, physical Bluetooth verification | Clearer delivery target. Native desktop, native direct HTTP, explicit USB, keyboard and touch obligations disappeared. Native shared logic remains mandatory | Confirm intended removals. Specify an accessible first interaction on desktop and mobile if required. Simulated A presses establish neither |
| Serverless and self-hosted service mandates removed | More implementation freedom, less assurance of those deployment options | Keep portability tests and document any required distribution modes |
| Opt-in sync, conflict handling, cross-device resume and four NFRs added | Better protection for progress and privacy, larger verification burden | Check consent at the first network operation and preservation at the first write. Test divergent offline saves before enabling sync |
| Several IDs reused | Historical comparisons can silently join unrelated records. FR-014 changed from native HTTP to conflict handling | Use revision-qualified references for these branches. Retire IDs when meanings change and publish a migration map |

No previously working native client or controller was lost. These are differences in promised scope. Provider replacement remains covered by AR-006 despite shorter FR-003 wording.

The new criteria specify ten minutes at 99% nominal speed, p95 input-to-display below 100 ms, zero underruns and a 30-minute memory test. These are Codex's operational choices. SPEC supplies no such numbers. The [300-frame Node measurement](../../.project/evidence/T-012-verifyx.log) excludes display and audio delivery. Establish a reference browser, device, workload and measurement procedure before treating these budgets as release gates. Likewise, counting Rust lines under AR-001 encourages the repeated `wc -l` checks seen in verification. Inspect which language owns session orchestration and policy, especially once JavaScript starts coordinating real engines.

### state.schema.json improved planning and exposed a trust gap

The [schema](../../state.schema.json) now requires an ordered milestones array, reuses criterion references and allows a decision reference for a SHOULD exception. That is enough structure to derive the table above without completion flags. There are no recorded decisions or exercised exceptions. The required array also makes old state structurally incompatible while both schemas say version 1. File hashes distinguish the revisions. Give future incompatible changes an explicit migration procedure and version.

The previous assessment's highest-priority integrity recommendation remains open. I repeated its mutations in memory against both branch states.

| Single mutation | wip-0 schema | wip-1 schema |
|---|---|---|
| Append a nonexistent evidence path to T-001 | Accepted | Accepted |
| Add T-002 as a dependency of T-001, creating a cycle | Accepted | Accepted |
| Replace the specification digest with 64 zeroes | Accepted | Accepted |
| Cite T-005 RED for FR-001/AC-001 | Accepted | Accepted |

These are structural validator results. The old branch also shipped a duplicate-key reader and schema test in its setup chain. The independently built new branch has no equivalent command in [tools](../../tools). Neither schema alone can inspect Git, files or evidence meaning. The protocol explicitly requires applicable checks even before automation. The retained commands do not demonstrate a complete semantic review. The injected defects were temporary and are no evidence of actual corruption.

A real example explains the stakes. Four architecture criteria still cite [T-009](../../.project/evidence/T-009-verify.json), whose inspection described an all-Rust production tree. The tip includes a JavaScript adapter. Subsequent line counts support the numerical majority, but the original review cannot establish how the new adapter participates in the application. Reassess affected claims against the new boundary and link current evidence. Keep the historical review intact.

VR-008 similarly requires evaluation before adoption. [T-010](../../.project/evidence/T-010-verifyx.json) explicitly calls the toolchain review retrospective. T-012 limits its conclusion to investigation, then engine-specific production code appears in T-014. There is no decision recording whether this remains experimental. Define a decision point before relying on a candidate in the shipping path. Record distribution terms, alternatives, missing browser evidence and the condition for replacing it. Leave VR-008 open where prior evaluation cannot be established.

## Verification workflow and recovery

Strict test-first work survived. For example, `e171490` demonstrates [missing accumulator accepted](../../.project/evidence/T-018-red.log), `018d6a7` adds the guard and `86e798b` shares byte validation. T-017 retained a staging failure's misleading revision and [repeated RED at the committed test](../../.project/evidence/T-017-redx.json). This is a useful recovery pattern. Atomic local checkpoints are now explicitly allowed. Git alone cannot establish every local phase write.

Separating [core tests](../../tools/test-core) from [setup](../../tools/test-setup) makes focused reruns easier. T-001 records recreation from a verified archive cache. The setup script still reinstalls components on each pass, and the real-engine experiment depends on a cached tarball and a Node runtime supporting the recorded flags. There is no aggregate command. Across 80 wip-1 evidence JSON records, 62 command fields mention `tools/test-core`. That measures repetition, not wasted time. The best integration check lives inside evidence JSON, making it easy to miss on the next change.

Promote the experiment into a maintained suite with verified dependency acquisition, explicit prerequisites and expected diagnostic output. Keep historical evidence as data. Add one aggregate entry point for state, core, adapter and integration suites. Record tested input hashes and runtime versions once per run. Reuse a passing result only when the relevant inputs, environment and check set match. Preserve unsuccessful attempts and retest on changes.

## Recommended next revision, in order

1. **Restore trust in current claims.** Test-drive one state command that rejects the four mutations above, duplicate keys and milestone IDs, unresolved criteria, escaping paths and inconsistent phase results. Check decision references and stale inputs. Require a clean current state to pass and each negative fixture to fail for its own reason. Keep human review of whether evidence proves the outcome.
2. **Make the first browser interaction independently finishable.** Split FR-001 and VR-003 by console and VR-008 by evaluated candidate. Demonstrate the licensed NES fixture in one named browser through the Rust application boundary. Assert released, pressed and released colors within the fixture's two-frame allowance. Capture a first performance sample. Keep the rest of the platform matrix mandatory for later milestones.
3. **Complete one safe save journey.** Save through the same session, reload from local storage, restore and compare subsequent frames under input. Verify wrong game, unsupported version, malformed bytes and failed writes preserve both live play and the last good save. Repeat with a second engine to test replaceability before generalizing contracts.
4. **Measure whether the revision helps.** Compare runs from a common starting tree with the same task or time budget, engine access and toolchain. Vary one instruction group at a time. Record time to expected frame, first browser input and restart recovery, clean-checkout success, invalid states accepted and repeated identical checks. Keep task and commit counts as context.

These are proposed changes for review. The canonical plan and governing files remain unchanged.

## Review method and limits

I compared the three files with `git diff wip-0 wip-1 -- AGENTS.md SPEC.md state.schema.json`, inspected histories and branch-local state via `git show REV:.project/state.json`, and counted criteria with nonempty evidence arrays. For both tips I checked duplicate JSON keys, Draft 2020-12 state and evidence structure, recorded authoritative hashes and readability of referenced output files. I applied each mutation separately to a copy of the corresponding state. This was a targeted audit, not a certification of every dependency, historical claim or phase.

On the provisioned wip-1 checkout I reran `sh tools/test-core` (six native tests and Wasm checks), the three `node tests/jsnes-*.mjs` files individually and the integrity check and real-engine portion of T-018 with Node 24.22.2. All passed. For wip-0 I relied on the earlier assessment's execution results and verified tree equality. I did not repeat clean provisioning, run browser or hardware tests, or measure sustained gameplay. Neither branch delivers the complete product.
