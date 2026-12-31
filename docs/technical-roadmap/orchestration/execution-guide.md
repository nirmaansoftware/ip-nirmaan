# From candidate task to engineering plan

Use [ready.py](../ready.py) from the repository root. Its default output includes a proposed repository, architectural input, skill list and capability. For a registry-backed preview use the installed project environment.

```sh
PYTHONPATH=src python3 docs/technical-roadmap/ready.py --native --done G0.1 G0.2 G1.1 G1.2
PYTHONPATH=src python3 docs/technical-roadmap/ready.py --slices P0.1
```

The first invocation checks every candidate mapping, then shows the ready subset. The second explores only the P0.1 child graph. Its local completion list contains child IDs. Before beginning that work, require accepted C0.1 evidence in the parent project. Close P0.1 only after all twelve child results and the parent acceptance test are recorded.

## Routing contract

1. Join [workflow requests](workflow-mapping.json), [capabilities](capability-mapping.json) and [skills](skill-mapping.json) by task ID. Use the architecture path relative to the technical roadmap directory. A capability describes a lead discipline, never a preassigned owner.
2. For a non-null preview, run the provided requirement through the native planner in memory. Inspect the reported workflow, task skills and features. A matching workflow alone does not establish full coverage. Compare every requested interface and obligation to the approved specification.
3. Review missing skills and features with the architecture owner. RV64 alone can miss RISC-V detection. A bridge can receive AXI and miss TileLink. The P0 core can route to generic RTL. Do not dispatch missing behavior. Add vocabulary and stage refinements with positive and near-miss routing tests in an implementation milestone.
4. For a null preview, keep the work on the repository engineering backlog. Do not force a catalog script through a hardware workflow. For composite tasks, native previews cover only a bounded portion.
5. Use the [packet checklist](work-packet-template.json) to gather inputs for the native WorkPacket. Bind approved sources through the existing project engine. Leave ownership, review, task state, budget and gate decisions there. No JSON input grants permission to run or publish anything.
6. Preview concurrency with the existing drive dry-run on a saved project. Parallelize independent tasks with disjoint outputs and a shared call budget. If evidence changes, invalidate dependent acceptance before resuming. Use the [model policy](model-policy.json) and [handoff](../handoff.md).

## Existing workflows

Use block-design for a supported standalone block, new-ip for larger RTL, block-verification for a supplied DUT and feature-addition for a new capability on an existing design. Route dimension edits to parameter-change and implementation fixes to rtl-change. Preserve the reproducer in regression-investigation. Use physical-implementation for a locked design, timing-closure for violations and signoff-preparation for the final evidence audit.

## Proposed workflow contracts

These names are planning labels until registered. Each implementation needs a milestone, a design document, stage declarations, a routing test, a failure test and a history entry.

| Workflow | Inputs | Ordered stages | Acceptance artifact |
|---|---|---|---|
| generator-development | Schema and invalid examples | Parse, resolve, elaborate, lower, reproduce | Matching clean-build manifests and rejected mutations |
| core-development | ISA and trace contract | Decode, execute, retire, recover, compare | Independent differential trace and precise trap test |
| subsystem-integration | Approved components and wiring | Route, cross domains, boot, inject faults | Connectivity report and transaction log |
| soc-generation | Locked preset and board target | Bind addresses, IRQs, software and constraints | Bootable build with matching hardware and software maps |
| architecture-exploration | Fixed workload and technology | Sweep one variable, measure, compare | Matched results with uncertainty and selection rationale |
| platform-bringup | Identified board or simulator | Reset, boot, exercise devices, repeat | Target-specific transcript and image digest |

## Skills to qualify

Audit existing cards first. Candidate refinements include fetch prediction and return stacks, rename and ROB recovery, load forwarding and replay, miss merging and MSI races, RVWMO and privilege, TileLink conversion, clock crossings, structural elaboration and Spike comparison. Each refinement needs a procedure, knowledge reference, validation criterion, planted failure and held-out evaluation. Verify that the intended seat actually receives the knowledge. An entry in the roadmap does not register a skill.

## Model evaluation

Use the [current role defaults](../../MODEL_SELECTION.md). Compare named runtimes on the same cases, seeds, tool versions, approved context and attempt budget. Report accepted artifacts per attempt, independent judge failures, wall time and known costs. Keep unknown costs explicit. Use calibration trials before changing assignments. Never pool fallback calls or historical 5.5 trials into a 5.6 score.
