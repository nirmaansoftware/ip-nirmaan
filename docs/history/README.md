# Milestone history

One file per milestone, part, side work, and release, in milestone order. Until
M43 these were the entries of `context.md` section 2; they moved here verbatim
(only each heading went from `###` to `#`, and the `---` separators were
dropped). `context.md` now holds current facts only. See `docs/STATUS_DOCS.md`.

**Adding an entry.** A milestone adds its own `MNN-<slug>.md` here and one line
to this index, in milestone order. It does not append to `context.md`. Reserve
the number in `docs/ROADMAP.md` ("Milestone numbers") before cutting a branch.
Parts of one numbered batch take a letter after the number (`M27-c-...`), and
work between milestones is `MNN-side-<n>-...` after the milestone it followed.

**Adding to an entry.** A later pull request on a milestone that already has
its file does not edit the file (parallel pull requests that appended to the
same file kept conflicting). It adds a fragment,
`docs/history/fragments/MNN-<slug>/<YYYY-MM-DD>-<topic>.md`, with no index line:
one or a few paragraphs in the file's style (a bold lead-in, no heading). The
milestone's history is the file and then its fragments in name order:
`python scripts/history.py show MNN-<slug>`. `scripts/history.py check` (run
by `tests/test_status_docs.py`) holds the names. What the files said before
fragments stays where it is.

The original preface of the section:

> The project was built "brick by brick" - each milestone is a complete,
> tested, documented, shippable increment. Do not skip ahead of the current
> milestone without the user asking.

## Entries

- [M01-traceiq](M01-traceiq.md): Milestone 1 (v0.1.0) - `f8f5698` - originally named TraceIQ
- [M02-evidence-graph](M02-evidence-graph.md): Milestone 2 (v0.2.0) - `1985e5f`
- [M03-reasoning-engine](M03-reasoning-engine.md): Milestone 3 (v0.3.0) - `47b1f57`
- [M04-regression-history](M04-regression-history.md): Milestone 4 (v0.4.0) - `675c8d0`
- [M05-a-knowledge-engine](M05-a-knowledge-engine.md): Milestone 5 (v0.5.0) - `8df1652` - architecture, initially thin content
- [M05-b-knowledge-base-breadth](M05-b-knowledge-base-breadth.md): Milestone 5 follow-up (v0.5.1) - `6d59aad` - knowledge base breadth
- [M06-waveform-engine](M06-waveform-engine.md): Milestone 6 (v0.6.0) - Waveform Intelligence Engine
- [M07-engineering-context](M07-engineering-context.md): Milestone 7 (v0.7.0) - Engineering Context Engine
- [M08-workspace-mcp](M08-workspace-mcp.md): Milestone 8 (v0.8.0) - Verification Workspace & MCP Platform
- [M09-investigation-orchestrator](M09-investigation-orchestrator.md): Milestone 9 (v0.9.0) - Investigation Orchestrator
- [M10-collaboration](M10-collaboration.md): Milestone 10 (v1.0.0) - Collaborative Investigation Platform
- [M10-side-1-knowledge-base-expansion](M10-side-1-knowledge-base-expansion.md): Knowledge Base Expansion program (post-1.0, content-only)
- [M10-side-2-clause-expressiveness](M10-side-2-clause-expressiveness.md): Clause expressiveness upgrade (v1.5.0) - the one sanctioned matcher change
- [M10-side-3-formal-result-ingestion](M10-side-3-formal-result-ingestion.md): Native formal-result ingestion (v1.6.0) - the last 5.1 knowledge item
- [M11-project-intelligence](M11-project-intelligence.md): Milestone 11 (v1.7.0) - Verification Project Intelligence (manifest-first)
- [M12-agent-framework](M12-agent-framework.md): Milestone 12 (v1.8.0) - Agent Framework and Coordinator
- [M13-learning-engine](M13-learning-engine.md): Milestone 13 (v1.9.0) - Learning Engine
- [M14-planning-engine](M14-planning-engine.md): Milestone 14 (v1.10.0) - Planning Engine
- [M15-design-intelligence](M15-design-intelligence.md): Milestone 15 (v1.11.0) - Design Intelligence
- [M16-conversation-engine](M16-conversation-engine.md): Milestone 16 (v1.12.0) - Conversation Engine
- [M17-generative-ai](M17-generative-ai.md): Milestone 17 (v1.13.0) - Generative AI providers
- [M18-automation-engine](M18-automation-engine.md): Milestone 18 (v1.14.0) - Automation Engine
- [M19-organizational-os](M19-organizational-os.md): Milestone 19 (v1.15.0) - IP Nirmaan: the Organizational Operating System
- [M19-b-veritriage-platform-completion](M19-b-veritriage-platform-completion.md): VeriTriage milestone 19 (2026-09-05, PR #4, merged after v1.24.0) - Platform Completion: OCP and Wishbone packs, reference resolution, the feedback loop, cross-regression diffing
- [M19-side-1-landing-page](M19-side-1-landing-page.md): Landing page (side work, 2026-09-28) - `site/` for ip.nirmaan.online
- [M19-side-2-continuous-integration](M19-side-2-continuous-integration.md): Continuous integration (side work, Stage 0) - `.github/workflows/ci.yml`
- [M20-ai-workers](M20-ai-workers.md): Milestone 20 - AI workers in verification seats (roadmap Stage 1)
- [M21-real-eda](M21-real-eda.md): Milestone 21 - Real design tools through open-source EDA (roadmap Stage 2)
- [M22-nirmaan-mcp-events](M22-nirmaan-mcp-events.md): Milestone 22 - IP Nirmaan over MCP, and organizational events (roadmap Stage 3)
- [M23-a-axi4-lite-fixtures](M23-a-axi4-lite-fixtures.md): Milestone 23 fixtures - AXI4-Lite reference design (roadmap Stage 4)
- [M23-b-design-agents](M23-b-design-agents.md): Milestone 23 - Architecture and RTL agents (roadmap Stage 4)
- [M23-c-deliverable-export](M23-c-deliverable-export.md): Milestone 23 (part) - The project deliverable export (roadmap Stage 4)
- [M24-engineering-graph](M24-engineering-graph.md): Milestone 24 - The cross-domain engineering graph (roadmap Stage 5)
- [M25-a-physical-design](M25-a-physical-design.md): Milestone 25 (part) - Physical design through OpenSTA and OpenROAD (roadmap Stage 6)
- [M25-b-firmware](M25-b-firmware.md): Milestone 25 (firmware part) - A driver run on the approved RTL (roadmap Stage 6)
- [M25-c-dft](M25-c-dft.md): Milestone 25 (DFT part) - Design for test through Yosys and Icarus (roadmap Stage 6)
- [M26-a-repair-loop](M26-a-repair-loop.md): Milestone 26 - The repair loop (post-roadmap)
- [M26-b-ip-blocks](M26-b-ip-blocks.md): Milestone 26 (blocks) - FIFO, arbiter, and APB register block on the design flow (post-roadmap)
- [M26-c-formal-gate](M26-c-formal-gate.md): Milestone 26 (formal gate) - Synthesis and formal before review, formal in CI (after Stage 6)
- [M27-a-review-repair](M27-a-review-repair.md): Milestone 27 - Repair after review, and retry limits per stage (after Stage 6)
- [M27-b-physical-design-ci](M27-b-physical-design-ci.md): Milestone 27 (physical design) - OpenROAD and OpenSTA run for real in CI (after Stage 6)
- [M27-c-gates-everywhere](M27-c-gates-everywhere.md): Milestone 27 (gates everywhere) - The design gates on every RTL workflow, and non-vacuous proofs (after Stage 6)
- [M27-d-riscv-firmware](M27-d-riscv-firmware.md): Milestone 27 (RISC-V firmware) - the driver on a core against the RTL (after Stage 6)
- [M27-e-dft-advanced](M27-e-dft-advanced.md): Milestone 27 (DFT) - ATPG, multiple scan chains, and MBIST (after Stage 6)
- [release-v1.21.0](release-v1.21.0.md): v1.21.0 - the five M27 parts
- [M27-f-seat-evaluation](M27-f-seat-evaluation.md): Milestone 27 (seat evaluation) - Structural review, and seat evaluation
- [M28-tool-contracts](M28-tool-contracts.md): Milestone 28 - Tool contracts (structural review, milestone 2)
- [M29-a-verification-plan](M29-a-verification-plan.md): Milestone 29 (verification plan) - Plans loaded from a file, and a plan seat (after Stage 6)
- [M29-b-auto-loop](M29-b-auto-loop.md): Milestone 29 - An unattended owner and reviewer loop in one command (after Stage 6)
- [M29-c-engineering-records](M29-c-engineering-records.md): Milestone 29 (engineering records) - Decisions and failures, as views (structural review, milestone 3)
- [M29-d-gates-rest](M29-d-gates-rest.md): Milestone 29 (gates) - The RTL gates on the remaining workflows, and automatic antecedent covers (after Stage 6)
- [M29-e-dft-next](M29-e-dft-next.md): Milestone 29 (DFT) - Transition ATPG, lockup latches, and an MBIST stage (after Stage 6)
- [M29-f-riscv-next](M29-f-riscv-next.md): Milestone 29 (RISC-V) - interrupts, a second core, a code-size gate, and APB (after Stage 6)
- [M29-g-pd-signoff](M29-g-pd-signoff.md): Milestone 29 (PD signoff) - Power grid, CTS, extraction, and signoff STA on the SPEF (after Stage 6)
- [M30-register-map](M30-register-map.md): Milestone 30 - The register map as data
- [M31-model-selection](M31-model-selection.md): Milestone 31 - Model selection by capability, and every model call counted
- [M32-scalable-state](M32-scalable-state.md): Milestone 32 - Scalable state: hidden edits impossible, chains verified once
- [M33-learning-proposals](M33-learning-proposals.md): Milestone 33 - Learning proposals: recurring failures propose, a person decides
- [M33-side-claude-code-live-eval](M33-side-claude-code-live-eval.md): Claude Code runtime, and the first live evaluation (after v1.22.0)
- [release-v1.22.0](release-v1.22.0.md): v1.22.0 - the structural review and the M29 parts
- [M34-pd-final](M34-pd-final.md): Milestone 34 - Multi-corner timing, KLayout DRC and LVS, and metal fill (after Stage 6)
- [M35-firmware-irq-traps](M35-firmware-irq-traps.md): Milestone 35 - Interrupts in host co-simulation, and precise bus-error traps (after Stage 6)
- [M36-loop-concurrency](M36-loop-concurrency.md): Milestone 36 - Concurrent tasks and a project wide call budget in the unattended loop (after Stage 6)
- [M37-sta-and-antecedents](M37-sta-and-antecedents.md): Milestone 37 - Real STA on timing re-analysis, and antecedents of named properties and macros (after Stage 6)
- [M38-verification-plan-more](M38-verification-plan-more.md): Milestone 38 - Checked plans on `new-ip` and `feature-addition`, and amending a recorded plan (after Stage 6)
- [M39-typed-values](M39-typed-values.md): Milestone 39 - Typed values end to end, and the typed work packet (after Stage 6)
- [M40-decisions-cli-mcp](M40-decisions-cli-mcp.md): Milestone 40 - Recording explicit decisions from the CLI and over MCP (after Stage 6)
- [M41-register-map-adoption](M41-register-map-adoption.md): Milestone 41 - The register map in `block-design`, bit fields, and an APB host harness (after Stage 6)
- [M42-eval-proposals](M42-eval-proposals.md): Milestone 42 - Learning proposals from evaluation results (after Stage 6)
- [release-v1.23.0](release-v1.23.0.md): v1.23.0 (2026-10-11) - the M34 to M42 batch
- [M43-status-docs](M43-status-docs.md): Milestone 43 - Status documents that stop colliding and stop drifting
- [M44-factory-e2e](M44-factory-e2e.md): Milestone 44 - One end-to-end factory project, request to signed-off layout and export
- [M45-live-eval-evidence](M45-live-eval-evidence.md): Milestone 45 - Live evaluation as recorded, repeatable evidence
- [M46-tests-ci-hardening](M46-tests-ci-hardening.md): Milestone 46 - Test guards, one copy of each test helper, and a hardened CI
- [M47-review-cleanups](M47-review-cleanups.md): Milestone 47 - Small cleanups found by the principal-engineer review
- [M48-unified-applicability](M48-unified-applicability.md): Milestone 48 - Unified applicability, bounds, and limits: one condition type and evaluator, bounds as a field, one limits model
- [M49-scoped-registries](M49-scoped-registries.md): Milestone 49 - Scoped registries: one context object, a default instance, and scopes that layer over it
- [M51-persistence-integrity](M51-persistence-integrity.md): Milestone 51 - Persistence integrity: planning never overwrites a project, sealed and atomic saves
- [release-v1.24.0](release-v1.24.0.md): v1.24.0 (2026-10-12) - the plan from the principal-engineer review
- [M50-constitution-hardening](M50-constitution-hardening.md): Milestone 50 - Constitution hardening: evidence about this task and submission, brokered runs only, people approve where the matrix says, one MCP session is one role
- [M52-runtime-loop-fixes](M52-runtime-loop-fixes.md): Milestone 52 - Runtime and loop fixes: a runtime's submission is final, a bad answer is a refused attempt, evidence bound to its submission
- [M53-gate-integrity](M53-gate-integrity.md): Milestone 53 - Gate integrity: verdicts the work under test cannot forge
- [M54-demo-surfaces](M54-demo-surfaces.md): Milestone 54 - Demo surfaces: the landing page states only what the engine does, CLI output a person can read
- [M55-veritriage-audit-fixes](M55-veritriage-audit-fixes.md): Milestone 55 - VeriTriage audit fixes: a stale project cache is rebuilt, the RTL provider reads less into SystemVerilog, Wishbone and OCP concepts stay on their protocols
- [M55-side-1-decision-council](M55-side-1-decision-council.md): side work - the IP Nirmaan council: thirteen seats and the meeting process for business and product decisions
- [M55-side-2-council-seats](M55-side-2-council-seats.md): side work - three more council seats: legal counsel, tax and accounts, partnerships
- [release-v1.25.0](release-v1.25.0.md): v1.25.0 (2026-10-12) - the four audits of v1.24.0, closed
- [M56-seniority-band](M56-seniority-band.md): Milestone 56 - Seniority band: the level-derived scale is renamed, and no band says "expert"
- [M57-hierarchy-fixes](M57-hierarchy-fixes.md): Milestone 57 - Hierarchy fixes: the org matches the capability build-out council record
- [M58-eval-skills-must-fail](M58-eval-skills-must-fail.md): Milestone 58 - Eval cases name skills; must-fail scorer; the evidence loader refuses replays and attestations
- [M59-release-mirror-check](M59-release-mirror-check.md): Milestone 59 - Release check for the public org mirrors: the org figure and the hero's plan excerpt are checked against the code at each release
- [M60-span-validator](M60-span-validator.md): Milestone 60 - Span, depth and activation rules become a check
- [M61-knowledge-packet](M61-knowledge-packet.md): Milestone 61 - Knowledge documents in the work packet: a cited document's text reaches the seat, within a budget, or the seat declines
- [M62-knowledge-file-checks](M62-knowledge-file-checks.md): Milestone 62 - Knowledge file schema and checks: every knowledge document and skill card is checked before the first is written
- [M63-evidence-levels](M63-evidence-levels.md): Milestone 63 - Evidence levels: Knowledge, Practised and Proven only from committed records, zero of each on main
- [M64-worked-examples-review-rules](M64-worked-examples-review-rules.md): Milestone 64 - Worked examples inside the existing CI jobs, and review rules for programme files
- [M65-stage-refinements](M65-stage-refinements.md): Milestone 65 - Stage refinements: a feature adds skills to a stage's one task, with no fan-out
- [M66-rtl-pilot-routing](M66-rtl-pilot-routing.md): Milestone 66 - RTL pilot routing: the pilot's block and bus skills reach the block-design RTL seat
- [M67-eval-ablation-switch](M67-eval-ablation-switch.md): Milestone 67 - Evals without knowledge documents: the ablation switch, whose trials never count toward a level
- [M68-block-verification](M68-block-verification.md): Milestone 68 - Block verification: verify an existing block's RTL, with the testbench and the proof gated over the approved RTL
- [M69-eqy-equivalence](M69-eqy-equivalence.md): Milestone 69 - Logic equivalence through eqy: equivalence.run runs, and gates block verification's equivalence stage
- [M70-coverage-read](M70-coverage-read.md): Milestone 70 - Code coverage: `coverage.read` runs through Verilator and verilator_coverage, and block verification's coverage stage gates on it
- [M71-repro-gates](M71-repro-gates.md): Milestone 71 - Repro gates: a regression investigation asked to reproduce its failure gates triage and root cause on repro testbenches that fail on the handed-over RTL
- [M72-cocotb](M72-cocotb.md): Milestone 72 - Python testbenches through cocotb: simulator.run's cocotb backend, judged by cocotb's own results
- [M73-harness-fingerprint](M73-harness-fingerprint.md): Milestone 73 - The harness in one place, and its fingerprint on every trial; a changed harness makes a level's trials stale
- [M74-harness-bundle](M74-harness-bundle.md): Milestone 74 - The harness bundle: the single-task rule in the formal tools' contract, the tool definitions in the fingerprint, seat calls with no user-level instruction file, and named variants
- [M75-tools-in-the-loop](M75-tools-in-the-loop.md): Milestone 75 - Tools in the loop: the seat calls brokered lint, simulation and formal during its attempt, every call recorded and every run advisory
- [M76-outside-calibration](M76-outside-calibration.md): Milestone 76 - Outside calibration: the RTLLM adapter, and calibration records that never count toward a level
- [M77-verification-departments](M77-verification-departments.md): Milestone 77 - Verification in five departments; four of them ACTIVE as grouping units, the frozen list changed by renames only
- [M78-independent-signoff-gates](M78-independent-signoff-gates.md): Milestone 78 - Signoff gates independent of the producing department
- [M79-pd-sky130-pilot](M79-pd-sky130-pilot.md): Milestone 79 - The SKY130 physical design pilot in CI: Magic DRC and Netgen LVS
- [M80-pd-fill-layers](M80-pd-fill-layers.md): Milestone 80 - Metal fill on the layers the DRC deck reads, and a must-fail fill control
- [M81-pd-gf180-pilot](M81-pd-gf180-pilot.md): Milestone 81 - The GF180MCU physical design pilot in CI, and three signoff fixes it found
- [M82-pd-ihp-pilot](M82-pd-ihp-pilot.md): Milestone 82 - The IHP SG13G2 physical design pilot in CI
- [M83-testbench-refinements](M83-testbench-refinements.md): Milestone 83 - Block verification's testbench refinements for a scoreboard and for cocotb, and the cocotb testbench gate
- [M84-gate-inputs](M84-gate-inputs.md): Milestone 84 - Gate inputs that reach the host
- [M85-gate-reads](M85-gate-reads.md): Milestone 85 - Gate reads of host files
- [M86-failure-curriculum](M86-failure-curriculum.md): Milestone 86 - Failures feed the curriculum (G5)
- [M87-whole-flow-label](M87-whole-flow-label.md): Milestone 87 - Whole-flow cases: the label and the list (G3)
- [M88-bounded-tool-runs](M88-bounded-tool-runs.md): Milestone 88 - Bounded tool runs: output, disk and record caps, and temporary directories removed
- [M89-live-eval-seat-account](M89-live-eval-seat-account.md): Milestone 89 - Live evaluation seat account: seat code as its own account, a reach test, and a separate counting re-judge
- [M90-fw-test-seat-account](M90-fw-test-seat-account.md): Milestone 90 - Seat C as the seat account: the program fw.test builds runs as nirmaan-seat, and the credential test in C is a gate
- [M91-compile-screen](M91-compile-screen.md): Milestone 91 - The compile screen: what C a job compiles may pull in, refused before anything compiles
- [M92-other-models](M92-other-models.md): Milestone 92 - Other companies' models in a seat
- [M94-component-catalog](M94-component-catalog.md): Milestone 94 - The component catalog
- [M95-system-intent](M95-system-intent.md): Milestone 95 - System intent
- [M96-execution-traces](M96-execution-traces.md): Milestone 96 - Execution traces

## Before M43

- [context-before-M43](context-before-M43.md): the old `context.md` sections 1, 3, 4, and 5 (the VeriTriage description, the architecture map, operational notes, and VeriTriage-era future work), verbatim
