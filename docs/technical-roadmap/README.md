# Run one technical roadmap task

Read the [roadmap](../../technical-roadmap.md), [engineering rules](../../CLAUDE.md) and [delivery queue](../ROADMAP.md). This directory is planning input. The example helper reads local files and prints candidate tasks. It has no network, dispatch, approval or completion side effects.

## Start here

From the repository root with Python 3.11 or newer, run the following.

```sh
python3 docs/technical-roadmap/ready.py
python3 docs/technical-roadmap/ready.py --task G0.1
```

A fresh plan has one candidate, G0.1. To preview the independent control, fabric and CPU tasks after the first four packages, run the following.

```sh
python3 docs/technical-roadmap/ready.py --done G0.1 G0.2 G1.1 G1.2
```

The expected candidates are S0.1, F1.1 and C0.1. The assumed IDs are a planning simulation. For real work derive them from accepted records in the current project, with the matching input revisions. The helper rejects unknown IDs, missing ancestors and cycles. It checks sample addresses and requirement links only. It cannot verify external evidence or validate arbitrary SoCs.

## Execution agreement

1. **Read the task.** Use [tasks.json](tasks.json) for prerequisites, role, roadmap section, output, positive test and negative test. Read [architecture.md](architecture.md) for boundary decisions. The role describes expertise. Resolve actual seats through company data.
2. **Confirm readiness.** Check for a current owner, open PR, milestone reservation, changed upstream artifacts and any missing permissions or hardware. Follow the existing milestone process before implementation. Use one isolated branch for one bounded change.
3. **Write the smallest failing test.** Turn the negative case into an observable check and run it before the fix. If the proposed task spans multiple independent mechanisms, split it into smaller changes under the same parent. Record the new dependencies.
4. **Implement through existing extension points.** Check [tool contracts](../TOOL_CONTRACTS.md), [register maps](../REGISTER_MAP.md) and [verification plans](../VERIFICATION_PLAN.md). Keep protocol-specific code out of the orchestrator. Do not add a second project state store.
5. **Run and record.** Use the actual approved project tools. Bind the exact source, configuration, command, seed and logs to the engineering graph. An unavailable tool leaves the affected check pending. Record the first observed failure and a minimal reproducer.
6. **Hand off.** Use [handoff.md](handoff.md). Distinguish completed tests, failed tests, skipped tests and proposals. A role label, JSON file or green helper exit cannot approve a task. On changed inputs reopen dependent results that used the previous inputs.

## Input index

| File | How to use it |
|---|---|
| [catalog-cases.json](catalog-cases.json) | G0.1 synthetic input and expected queries. No private checkout needed |
| [picorv32.json](picorv32.json), [serv.json](serv.json) | S0 control windows. These omit ROM, RAM and adapter details supplied by the future preset |
| [demo.regmap.json](demo.regmap.json) | Separate synthetic two-register example for the existing RegisterMap reader |
| [starter.vplan.json](starter.vplan.json) | Nine planning requirements and test intents in nirmaan.vplan v1 |
| [Architecture contracts](architecture.md) | Address, interrupt, pipeline, bridge and evidence rules with falsifiable examples |
| [Handoff template](handoff.md) | Resume a task without reading previous chat history |

The verification plan names future test files. Parse it first. For project import, record tasks.json as the source artifact and use the repository's planned-item procedure for files that do not yet exist. Bind real artifacts before reporting evidence. Keep private inventory and test data out of public artifacts.

## Check with the installed project

Run this in the development environment with repository dependencies installed. It reads the fixtures without importing them into a project.

```sh
PYTHONPATH=src python3 - <<'PY'
from pathlib import Path
from nirmaan import regmap, vplan

root = Path("docs/technical-roadmap")
plan = vplan.parse((root / "starter.vplan.json").read_text(encoding="utf-8"))
assert len(plan.requirements) == len(plan.items) == 9
assert not regmap.validate(regmap.load_map(root / "demo.regmap.json"))
PY
```

## First assignment to give an agent

> Take G0.1 only. Read the catalog contract and synthetic cases. Propose the smallest public reader that can distinguish a matching record from absent or excluded evidence. Start with the 128-word RAM regression. Keep the fixture immutable. Report the failing and passing commands, changed files, unsupported inputs and next task. Do not claim a hardware run or change private IP.

For future edits, update a changed task and its linked verification requirement together. Keep the same identifier for the same intent. If the claim changes, version the inputs and invalidate prior acceptance. Section numbers identify the source discussion, while the graph captures additional implementation prerequisites.

## Planning with IP Nirmaan

Follow the [execution guide](orchestration/execution-guide.md) for a native preview, separate owner and review responsibilities, model eligibility and the twelve P0.1 slices. The [verification strategy](verification/verification-strategy.md) defines the evidence path.

The contracts directory contains JSON Schema 2020-12 inputs. Validate component.json, fabric.json and mcu.json in reference-designs against component, fabric and soc respectively. Validate e1.json, p0.json and p1.json against core. Validate both MCU fixtures here against soc. The evidence schema describes a future run reference. A well-formed document never establishes that a run occurred.

Use the templates for [requirements](templates/requirement.md), [microarchitecture](templates/microarchitecture.md), [review](templates/design-review.md), [test planning](templates/verification-plan.md) and [handoff](templates/handoff.md). Every artifact remains subject to the repository's existing gates.
