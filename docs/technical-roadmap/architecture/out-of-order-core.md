# Out-of-order backend

## Design boundary

Use the twelve P0.1 slices in orchestration/p0-slices.json. Compare 8 and 16 entries in isolated ROB tests. The integrated P0 preset fixes 16. Commit stores only when irrevocable.

## Independent checks

Run the delayed-load program in architecture.md. Compare completion cycles and architectural order separately. Include wrap plus a late completion.

## Stop condition

A squashed instruction reaches a device, or tag ownership cannot be reconciled.

Use the [shared contracts](../architecture.md) and record the exact configuration in the [handoff](../handoff.md).
