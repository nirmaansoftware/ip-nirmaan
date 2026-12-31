# System assembly

## Design boundary

Resolve clocks and resets before instantiation. Bind ROM, RAM, CPU adapter and interrupt entry explicitly. Emit a linker script and board constraints from the same resolved map.

## Independent checks

Compare reset vector, first fetch, stack bounds and IRQ entry with the ELF. Require a physical board log for hardware acceptance.

## Stop condition

Missing pins, unbound macros or unknown clock constraints prevent target qualification.

Use the [shared contracts](../architecture.md) and record the exact configuration in the [handoff](../handoff.md).
