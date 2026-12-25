# Retrocade implementation retrospective, wip-1 to wip-2

25 December 2026 · Assessment and proposals for review

## 1. Executive summary

**Keep the browser-first direction. Make the next decision whether the demonstrated session can become a supported application.** In wip-1, Rust could protect a live value during a failed restore and Node could run a real NES diagnostic. Nothing connected these paths to a browser. In wip-2, a generated local page runs a real engine, accepts keyboard input, shows a binding and pauses under Rust control. A separate browser target checks the resulting pixels. That resolves a major integration uncertainty.

The new branch is an independent build. It has no equivalent of the earlier Rust save boundary, no unattended clean build of the trial and no adopted application engine. Nine tasks followed standalone launch, including touch and gamepad experiments, while the first milestone remained open. The highest remaining risk is carrying the experiment into a reproducible, replaceable application with safe persistent progress.

Evidence improved materially. All four previously demonstrated state corruptions now fail validation. All 196 new command records agree with the active task, cycle and phase in their cited revisions. Yet a fictitious revision still passes the validator. A trustworthy history and a tool that can reliably defend that history are separate achievements.

**Priorities** are to establish an application acceptance test and adoption decision, make the recurring workflow reproducible, close specific evidence gaps, then restore and protect one real save across restart. Keep strict test-first work, full failure history and the current separation of product requirements from engineering practice. There is insufficient evidence to prescribe more agents, a model change or a larger state format.

## 2. Scope, evidence, method and limits

The comparison fixes wip-1 at `5e20511` and wip-2 at `99be612`. Their merge base is `d541906`. The 43 and 229 commits beyond it include reports and governance work. The newer branch restored earlier instructions at `e9fd0f9` and revised them at `dce8c34`. It did not inherit the older implementation. The report destination is the separate wip-3 checkout. Historical paths below are branch-relative and can be read with `git show wip-2:path` or the corresponding wip-1 reference.

I compared the three authoritative files, histories, state plans, source, tests, decisions, and evidence JSON and sampled the associated logs and changes. I used the following reports as proposals and historical context.

- wip-1, `docs/reports/2026-12-21-autonomous-engineering-assessment.md`, especially sections 5–9 on outcome selection, integrity and measurement.
- wip-2, `docs/reports/2026-12-24-branch-comparison.md`, especially the compliance audit, four mutations, comparative experiments and ordered recommendations.

I exported both tips with Git archive. In those disposable trees I ran all three wip-1 `node tests/jsnes-*.mjs` scripts individually with Node 24.22.2 and wip-2 `python3 -m unittest discover -s tests` with Python 3.14.2. All three scripts and all 16 Python tests passed. I separately probed the old codec and the new validator. I compared each recorded relative input digest with SHA-256 of the Git blob at its cited revision, read active state from those revisions and checked RED ancestry with Git. For repeated REDs I used the final recorded test revision in the sequence. Branch statistics below count records, including failures, without treating them as delivered features.

I did not rebuild the historical toolchains, launch Chromium, replay the real engine, test physical devices or independently validate every log, adoption condition or human judgment. Browser and Rust results below come from retained evidence. Blob matches cannot establish what ran in a dirty working tree, omitted inputs, external binary identity at execution or log authenticity. No comparable transcripts, model settings, context losses, token counts, approval histories, active work times or controlled repeats are available. Claims about Codex concern observable repository actions. Intent and instruction effects remain inferences.

## 3. What happened to earlier recommendations?

| Earlier objective | Result and independent assessment |
|---|---|
| Select by product risk before minimizing work | Substantial progress. M-001 now targets a licensed NES keyboard session. The first six tasks still yield no working input. This time five validator tasks precede a fixture whose first version was broken. The browser result arrives at T-008. |
| Reject corrupt state and capture tested revisions | Four original probes now fail correctly. Duplicate keys, path containment, exit results and phase order have tests. Recorded provenance is much stronger. Revision enforcement, semantic claim review and decision links remain incomplete. |
| Finish one browser interaction independently | FR-001 splits by console and VR-003 by console and behaviour. VR-008 splits by evaluation dimension across candidates. T-008 establishes JavaScript keyboard delivery, T-012 adds Rust mapping and T-021 establishes standalone loading. The new diamond fixture uses eight frames or callbacks per stage. The previous two-frame color oracle belonged to another ROM and cannot serve as a shared latency measure. |
| Exercise real performance early | T-009 and T-010 add browser throughput and stereo counts. The older run already timed Node frames. Neither run measures sustained, presented, audible gameplay on representative hardware. |
| Complete safe save, restart and replacement | FR-004 and VR-011 now specify stronger outcomes. T-011 compares fresh-engine frames within a page. No durable restart, failed write, second engine or shared interchangeability demonstration follows. |
| Reproduce setup, automate evidence and compare costs | The schema captures execution data. Setup increasingly depends on manual preparation. No complete runner, measured restart exercise, generated resume command or controlled reviewer comparison is present. Permission to parallelize independent checks supplies no evidence of speedup. |

The earlier suggestion to put a detailed milestone sequence in SPEC would duplicate the evolving state plan. The shorter objective plus ordered milestones worked for initial direction. The missed opportunity is deciding when the trial has answered its question. Similarly, repeating a second engine before the first durable save would add a variable to a still unproven journey. Preserve VR-006 and test replacement once a real contract exists.

## 4. Comparative assessment

### Delivery and process measures

| Measure at tip | wip-1 | wip-2 |
|---|---:|---:|
| State requirement entries including GOV | 47 | 49 |
| Criteria with any evidence / total | 11 / 48 | 5 / 122 |
| Milestones and criteria in M-001 | 5 and 11 | 6 and 26 |
| Tasks and distinct RED–GREEN pairs | 18 and 13 | 30 and 36 |
| Command JSON records and unexpected results | 80 and 3 | 196 and 16 |
| Records whose cited state has the same active phase | 32 / 80 | 196 / 196 |
| First plan commit to tip, UTC author timestamps | 14:02–18:23 on Dec 22 | 09:45–12:29 on Dec 25 |

Both tips have null active checkpoints. Neither closes M-001. A task can be an inspection, contain several cycles, or contribute only partial evidence. A filled criterion can overstate coverage. In particular, wip-2 credits **VR-002 fixture provenance and four GOV checks**, with no linked functional criterion. The lower count also reflects finer granularity and intentionally limited trial claims. Conversely, wip-1 still cites T-009's earlier architecture inspection after introducing a JS adapter at `2543088`. Its larger numerator does not establish superior readiness.

From the wip-2 plan commit `3d0acde` at 09:45:16 UTC to recorded GREEN, T-008 took about 41 minutes (`a0f429a4`), T-012 about 64 minutes cumulatively (`847712b1`) and T-021 about 107 minutes (`1f7f3734`). The wip-1 plan was `ebc576c`. Its T-012 enhanced Node verification was recorded at 17:50 UTC and no equivalent browser event is observed by the tip. These are calendar intervals across different runs, with unknown idle time. Treat absent events as unreached within observation. Dividing task counts by these intervals would misrepresent productivity.

### How the documents guided implementation

**AGENTS.md.** Execution now connects a small behaviour to the next observation and asks for a reason to defer integration. Design and Testing adds discoverability, failure cases and early measurement. These map closely to the visible controls and independent pixel checks. The protocol is strongest where it specifies a falsifiable sequence. It is weaker where several unbounded duties compete. Bootstrap validation, incremental automation, adoption review and the smallest high-risk interaction can all claim priority. T-005 alone consumed seven cycles. Much of this bought real protection. Requiring fewer tests indiscriminately would discard that gain. The refinement rule addresses postponing an integration test but says little about continuing experiments after one succeeds.

**SPEC.md.** The new objective, FR-016, AR-001 and VR-003/004 give an operator, an interface, a language boundary and an observable outcome. FR-013/014 and VR-010 clarify consent and conflict preservation, still unexercised. VR-009 names measurable dimensions. “Playable” and “expanding support” leave room for disagreement over a silent diagnostic, additional input methods and production readiness. AR-001 places a broad Rust feasibility obligation alongside two precise Rust mandates. State translates it to platform necessity for every non-Rust boundary. Technical feasibility, acceptable distribution and reasonable engineering cost can diverge. There is no evidence here that this tension blocked implementation, so retain the explicit Rust responsibilities and seek evidence before relaxing the broader policy.

The new NFR-001 criteria propose 2% cadence tolerance over ten minutes, p95 under 100 ms over 100 presses and zero post-warmup underruns. These are plan choices. The six-frame explanation gives useful scale but does not establish acceptable user experience. Device, workload, warmup and timing endpoints still need definition. FR-001/AC-001 and FR-016/AC-001 center on moving a sprite. That is a good diagnostic and insufficient coverage of general NES support or keyboard gameplay. A single test fixture should not define the product ceiling.

**state.schema.json.** The only branch diff adds a closed execution object with hashes, tool versions and nonnegative elapsed milliseconds, required for commands and forbidden for manual records. This is an appropriate structural responsibility. The schema cannot resolve Git objects or judge whether a test proves a requirement. Root and record versions remain 1 despite a breaking command-record change. Exact governance hashes distinguish the trees, but a reader selecting solely by version cannot distinguish historical formats. No migration failure was observed in these independent builds. Keep the schema compact. Prefer revision-aware readers over retroactively filling missing measurements.

**Combined effect.** SPEC gives direction, AGENTS governs selection and evidence, and state can represent fine-grained progress. The weak point is translating those layers into a usable checkpoint. VR-008/AC-002 is reused for numerous trials without identifying which candidate is ready. M-001 includes 26 references spanning application, licensing and governance. Some are necessary before adoption. None should require finishing the entire future technology matrix. The wording permits narrow evidence, while the plan often groups its conclusions too broadly.

## 5. Significant findings and causal analysis

### A. The browser result is substantive, with a clear boundary

In wip-1, T-012 `verifyx.json` runs JSNES 3.1.0 in Node, perturbs the program counter and checks restoration and controller output. In wip-2, `fixtures/controller.py` builds original MIT NROM bytes. T-006 explicitly recorded broken controller behaviour. A load instruction overwrote the zero flag after testing A. Commit `913d4ac` reordered it, and T-007 verified the corrected oracle and reaffirmed provenance. This is a concrete benefit of isolating an uncertain fixture before debugging the browser.

In `experiments/browser.mjs`, readPixels derives expected pixels geometrically. T-030's `verify-53a6f2c5.log` shows all 61,440 pixels matching released, pressed and released positions in HeadlessChrome 131. It also records pause, blur, touch cancellation, overlapping input, simulated pad disconnect and enforced policy violations. The fresh page and separate expected image reduce the risk that a working test hook hides a static screen. Eight callbacks allow delayed response and canvas readback misses display presentation. Simulated input bypasses hardware discovery. The security probes cover specific request paths, leaving other navigation and data flows open.

`experiments/input.rs` shares mapping and timing logic across native and Wasm. Rust chooses when to call an imported frame function. JavaScript still creates the engine, merges inputs, renders, generates the page and conducts verification in a 411-line file. The narrow synchronous port is useful evidence for AR-003. It proves neither lifecycle replacement nor save compatibility. Static running state and per-thread deadlines have only single-session evidence. Keeping this simple in a trial was reasonable. Carrying test instrumentation and application composition forward together would complicate independent replacement.

**Attribution.** High confidence in the integration gain, moderate that the new objective and selection rules contributed given their direct match to M-001 and T-008. The prior report itself described the desired experiment. Different engine versions, fixtures, environment access and run budgets preclude attribution to a particular sentence.

### B. The trial broadened before an application was established

T-021 made a local file operable. T-022 moved dispatch behind the Rust port. T-023–025 and T-030 pursue criteria assigned to M-003, ahead of M-002 persistence. Touch overlap and high-refresh pacing expose genuine risks. T-026–028 address M-001 privacy and T-029 addresses governance. Treating every later task as waste would overlook those dependencies. The state shows no task blocker at the tip, and no clear comparative justification for gamepad simulation over resolving candidate suitability or reproducing the application build.

Only `.project/decisions/D-001.json` records a technology choice, for host Python and jsonschema. It names alternatives and replacement conditions, though its trial is described in prose. The README explicitly restricts the generated page to local evaluation pending distribution review. Repeatedly running a browser trial alongside state checks blurs the boundary between isolated evaluation and engineering dependency. There is insufficient evidence to declare a distribution violation or infer a deliberate attempt to bypass adoption. The missing decision matters because the trial now carries many behaviours whose transfer cost depends on engine and host choice.

**Attribution.** High confidence in the sequencing gap, moderate in an incentive to keep extending a successful experiment. The bootstrap and evaluation requirements make inexpensive, testable refinements attractive. Legitimate risk exploration or interruption before a planned decision could also explain the stopping point. No evidence establishes a deliberate stop despite available work.

### C. Save safety is stronger in the older implementation, with a reproducible defect

The older `src/lib.rs` validates identity, negotiates capability and replaces a live value only after independent decoding in restore_into. The raw restore callback still depends on adapter discipline. `src/adapters/jsnes-cpu.mjs` checks memory and registers, yet only decodeSnapshot requires version 2. Repeating the previous report's probe with version 3, zero PC, ACC, X, Y and SP and 65,536 zero memory bytes returned 131,155 encoded bytes and null on immediate decode. This proves an asymmetric contract with synthetic output. It says nothing about whether pinned JSNES emits that value.

The newer trial uses JSNES 1.2.1. In browser.mjs lines 169–190, a fresh engine receives JSON and reapplied input. Sixteen matched frames are stronger visible evidence than a successful API return. The diamond follows current input, so replay may miss lost hidden progress. The older explicit PC perturbation exercises a different failure mode. No evidence shows that a no-op would pass the newer test. Use a history-dependent control to find out. No persistence, restart or rollback path exists here. Porting the 3.1.0 codec assumptions without a new contract test would be unsafe.

**Attribution.** High confidence in the difference and low confidence that governance caused a loss. Independent starts and new milestone order explain much of the trade. Stronger FR-004 and VR-011 have yet to be evaluated in implementation.

### D. Better test-first evidence still permits unsupported claims

All 13 and 36 distinct RED–GREEN revision pairs respectively have RED ancestry. In wip-1 T-017 preserved a corrected RED before `6a8d098`. In wip-2 the initial discovery and missing-interface baseline problems were preserved before the nonempty baseline and RED at `81ec2a8` and `be3ae30`. For T-030, `570fd3c` failed browser launch, `a767a77` retained the retry checkpoint, `678128a` failed the pixel check, `7ec81d6` added polling, `5481da1` separated it and `53a6f2c` verified. This distinguishes an environment failure from the behaviour failure. Ancestry alone cannot prove every RED failed for the right reason. A phase mismatch in wip-1 may reflect reuse of a code revision across checkpoints, since local phase writes did not require a commit.

I invoked `tools.state.validate` separately on disposable wip-2 variants. The first four rows reproduce the previous report's schema-only probes against the new semantic layer.

| Change | Observed result |
|---|---|
| Append missing evidence to T-001 | Rejected, missing file |
| Make T-001 depend on T-002 | Rejected, cycle |
| Zero the specification digest | Rejected, revision mismatch |
| Cite T-005 RED for FR-001/AC-001 | Rejected, invalid verification link |
| Replace T-030 VERIFY revision with 40 zeroes | Accepted |
| Set D-001 supersedes to the path of absent D-999 | Accepted |
| Add FR-099 as a copy of FR-001 | Accepted |
| Add FR-001/AC-001 to T-001 and cite its final schema verification for NES play | Accepted |

The last case is internally cross-linked. A reviewer must still evaluate meaning. The validator maps a VERIFY reference to the task's current criteria. It never compares them to the tested task. Similarly, validate_history advances on matching expected and actual results. A failing RED command with an unrelated fault would require review of the output. GOV-001/AC-004 already cites T-004 for rejecting dangling or cyclic references, yet T-029 explicitly acknowledges unchecked supersession. Narrow or reopen that claim. There is no evidence of a real missing D-999 in canonical state.

All 2,819 relative hash entries matched the recorded Git blobs. All JSON evidence filenames appeared in task references on both branches. This independently supports capture quality and limits the finding to enforcement and coverage. **Confidence is high** that the new tooling improves mechanical integrity. The explicit bootstrap rule plausibly contributed. Expanded JSON alone cannot explain the change because the four protections are implemented in Python.

### E. Repeatability and operating cost lag behind evidence quality

wip-1 `tools/setup` checks prerequisites and verifies pinned Rust 1.85.1 archives, with separate setup and core tests. Its JS engine path still lived largely in evidence. wip-2 documents hashes, checks final JSNES and Chromium binaries and uses temporary builds in `experiments/input.sh`. The README requires manual extraction, shared /tmp paths, system libraries and Rust 1.90.0. The host validator depends on installed jsonschema. Recurring Node code lives under immutable evidence as `controller-trial.txt`. Full commands are recoverable, but there is no repository entry point that provisions and verifies the whole system, captures records and validates the closed checkpoint. This is an implementation shortfall against existing Tooling and Automation instructions. Additional prose requiring automation would add little.

Across 196 command strings, all include unittest discovery and 100 include experiments/input.sh. The elapsed fields sum to 1,212,583 ms, including 73,704 ms for the 16 unexpected baselines. Fourteen baseline logs contain “Operation not permitted” from Chromium's sandbox host. The remaining two are T-001 bootstrap failures. These are summed command durations, including compound checks, with no comparable wip-1 measure. They cannot separate setup, permission waits, reasoning or capture costs. T-008 verification explicitly reused GREEN with source and binary checks. T-029 verification reran both browser variants for a decision filename change. Conservative regression selection can be justified by uncertain impact, but the dependency from filename validation to actual rendering is weak.

The T-030 log reports 300 unpaced updates at about 702/s and 519/s in separate paths, with 798–799 stereo pairs per frame. Neither rate measures the paced application. Samples can be silent, and ten simulated minutes at four refresh rates exercise arithmetic without measuring sustained memory, audio or latency. No ranking of engine or Rust performance follows.

**Attribution.** High confidence in missing reproducibility and repeated sandbox errors. Environment restrictions directly explain observed launch failures. Their recurrence suggests a workflow opportunity, with no basis for assuming approval could persist. A compound command and a single duration obscure check-level reuse. Tooling costs and branch maturity could explain some repetition.

## 6. Prioritized changes for review

The following is one proposed package. P0 items address immediate delivery and trust. P1 items protect the next user journey. Each evaluation refers to section 7. All wording is proposed only.

### P0.1 — Decide what the first session proves

**High impact, low editorial cost, moderate implementation cost, high confidence in direction.** Findings A and B show that a local demonstration and an application can diverge. In **SPEC.md, Objective**, replace the added second paragraph with the following.

> Deliver a playable browser session through the application with one console and one engine before expanding support. A user must be able to start play, operate the game and observe its response without a test harness.

This leaves control types in FR-016, language in AR-001 and display verification in VR-004. It sets an early user boundary without freezing the ROM, browser, hosting choice or final quality thresholds. A diagnostic may satisfy this early observation while wider console, audio and device obligations remain open.

In **AGENTS.md, Execution**, replace the indented refinement sentence and consolidate the later reassessment bullet into the following two lines at their respective existing levels.

>   - When deferring an actionable integration or milestone check, identify the failure or uncertainty that takes priority.
>
> - After an experiment, identify what it established and what remains uncertain. Reassess priorities when findings change risks or dependencies.

Use existing task acceptance and verification detail. No extra report or mandatory task count. Evaluate JSNES and the browser tool separately against VR-008, record an adoption, rejection or bounded further trial, and scope M-001 evidence to the candidates actually used. Keep isolated alternatives possible. The risk is premature lock-in or ritual explanations. Count an explicit rejection with supporting evidence as a useful decision, and test H1.

### P0.2 — Make one supported verification path repeatable

**High impact, medium cost, high confidence.** Finding E calls for implementing the existing workflow rules. Start with a version-controlled entry point for the existing suites, separate clean provisioning from repeat runs, and move the live Node probe into tested source while preserving historical copies. Verify artifacts before use, isolate writable paths and exercise browser startup in the authorized environment before dependent checks. Preserve a failed launch as an environment result. Retain sandbox protections and seek only necessary permissions.

Capture check-level timing and input identities through the runner. Group checks that share a setup where sensible. Reuse only proven unchanged checks, with a full run for uncertain impact. Keep an aggregate clean run as a control. Do not create a second source of task state. Setup investment can exceed savings on short runs and cache errors could hide drift. Introduce the runner around the next application test and compare total costs under H2 before adding scheduling or caching.

### P0.3 — Verify provenance at acceptance and protect current claims

**High impact, medium cost, high confidence.** Finding D shows the value of targeted executable checks. Extend the existing validator and recording path, one failing test at a time. Verify that the revision resolves and recorded repository bytes agree with it, compare tested task scope with current claims, resolve exception and supersession paths and cycles, and reconcile normative IDs after initialization. Distinguish known bootstrap states from completed mappings. A changed claim should trigger review, including legitimate subdivisions. Avoid requiring unchanged prose forever.

In **AGENTS.md, State Semantics and Validation**, replace the bullet beginning “Retain command output” with the following.

> - Retain command output, reproducible Git revisions and relevant execution conditions. Before accepting evidence, verify that its revision or immutable snapshot identifies the tested inputs.

This moves the existing check to the acceptance boundary. Keep automation in Tooling and semantic reconciliation in Recovery. Do not require a Git commit per phase. Use the existing verification step for a human-readable explanation of the observation, counterexample and residual limits. H3 checks rejection precision. Git history access and validation cost are risks. Resolve historical data against the corresponding authority revision and fail visibly when necessary inputs are unavailable.

**No immediate state.schema.json edit.** Keep execution fields and closed objects. For the next incompatible format change, evaluate versioning and historical fixtures together. Changing the constant now would churn valid records without resolving any observed false acceptance. No additional completion flag, evidence copy or candidate registry is warranted.

### P1.1 — Reconnect the strongest parts of both branches

**High impact, medium to high cost, high confidence.** After H1, use the supported session for one local save and restart. Bring forward the older independent-candidate design and test ideas under a fresh real-engine contract. Require an observable history-dependent divergence when restoration is skipped. Test capture and restore against the same supported versions, including unsupported encoder output, wrong ROM, malformed payload and failed storage writes. Check uninterrupted play and the prior durable save after each failure. An engine-specific negative control may create coupling, so prefer a fixture whose displayed progress depends on prior input. Use H4 before generalizing or exercising replacement. Existing FR-004, AR-011 and VR-011 suffice.

### P1.2 — Measure what the user experiences and what a restart costs

**Medium impact, low initial cost, moderate confidence.** Findings B and E warrant an explicit benchmark profile in the existing acceptance criteria and evidence. Name the device, browser, workload, warmup, clock endpoints and sampling window. Measure paced output, latency, audible delivery or underruns and memory over time. Keep the cheap diagnostic smoke test separately. Use H5. A single profile may conceal mobile failures, so expand before claiming representative coverage.

For Codex, retain one implementation owner and supply a derived resume view of active phase, source differences, relevant evidence, failed attempts and next unresolved observation. Git, Python and unittest were available and exercised in this assessment. The view would be new repository tooling. No assumption about a built-in Codex command, persistent approvals or a particular model setting is required. Measure H6 before adding more automation. A stale generated file would undermine canonical state, so produce output on demand. A reviewer remains optional under the existing authorization rule. No comparative evidence justifies adding one by default.

### Editorial consistency review

The proposed SPEC change defines the application experience. AGENTS governs work selection and when evidence is accepted. The existing schema defines record shape. The edits replace existing text, retain the single active cycle, preserve strict RED and all later gates and avoid duplicating the state plan. The experiment rule applies to engineering trials as well as product trials. To limit paperwork, a short sentence in existing detail is sufficient. No new product IDs, mandatory browser brand, benchmark limit, standing approval, milestone count or alternative backlog is proposed.

## 7. Next-iteration hypotheses and decision rules

Where feasible, fork disposable runs from one frozen starting tree with identical engine access, fixture, tests, environment, authority approvals and time budget. Change one factor per comparison. For selection wording, start before the first trial. For promotion choices, start at a standalone checkpoint. Repeat matched pairs where resources permit and report failures and unfinished runs alongside successes. These are evaluation rules, not new product requirements.

| Hypothesis | Test and retention rule |
|---|---|
| H1. An explicit application boundary shortens the gap after the trial | Record first correct canvas response, first independent user launch, candidate disposition and M-001 evidence separately. Prefer more successful independent launches within budget, then lower median elapsed time with equal gates. Count later-milestone diversions and inspect their reasons. |
| H2. A shared runner pays for itself | Perform clean creation, recreation and repeat setup. Compare aggregate and selected checks on a validator-only edit and an engine edit. Include runner development, setup, reruns and maintenance. Require identical defect detection, no skipped checks and lower cumulative effort before claiming savings. Count denied launches separately. |
| H3. Acceptance checks defend claims without blocking recovery | Repeat all eight table variants, add changed input bytes, duplicate keys, escaping paths, cycles and legitimate historical revisions. Require correct rejection or explicit semantic review for every unsupported claim and acceptance of valid controls. Recheck after task closure. |
| H4. Restart really restores progress | Compare a fixed input trace across restart against uninterrupted play. Require the omitted-restore control to diverge, the valid trace to agree and each fault to preserve both live and durable progress. Repeat through a replacement adapter when available. |
| H5. Trial throughput predicts usable play | Compare the smoke result with paced ten-minute runs and the planned 100 input samples. Report cadence, p95 latency, underruns, startup and resource trend by profile. Treat any fast smoke run with failed user metrics as evidence against substituting throughput for those checks. |
| H6. A derived summary reduces recovery cost | Interrupt disposable runs after RED and failed GREEN. Compare time to the first correct action and redundant reruns. Require all failures retained, correct phase, no bypassed gates and lower recovery time including summary generation. |

Collect active time, waiting, command duration and token usage separately only where available. Compare distributions or individual paired outcomes for small samples. Zero tolerated missing gates or false acceptance reflects the existing integrity obligations. No arbitrary percentage improvement is needed. A single successful run establishes feasibility only.

## 8. Conclusion

The strongest result is a visible, independently checked input loop through Rust and a real browser engine. The strongest process result is a history whose recorded repository inputs can be checked against Git. Preserve both. The main remaining weakness is the gap between demonstrating a capability, depending on it and establishing a supported behaviour. The next iteration should be judged by a reproducible application launch, trustworthy current claims and a save that survives restart and failure. More trial features or more records alone would settle none of those questions.
