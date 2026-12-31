# Uncore boundaries

## Design boundary

Keep memory, debug and control address permissions separate per initiator. Synchronize DMA request and acknowledgement separately from the bus. Define reset epoch ownership per crossing.

## Independent checks

Reset the peripheral while the system clock continues. Count each completed beat exactly once or return a documented abort.

## Stop condition

A pre-reset response is attributed to a new transaction.

Use the [shared contracts](../architecture.md) and record the exact configuration in the [handoff](../handoff.md).
