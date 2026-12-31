# Control peripherals

## Design boundary

Use the two S0 fixtures. One bridge owns timeout. Derive the local register offset from the aperture and route IRQs through the controller adapter.

## Independent checks

Relocate the timer independently of the SERV variant. Exercise byte enables, unmapped accesses and watchdog reboot.

## Stop condition

A stale decoder alias remains or IRQ numbering changes without a software change.

Use the [shared contracts](../architecture.md) and record the exact configuration in the [handoff](../handoff.md).
