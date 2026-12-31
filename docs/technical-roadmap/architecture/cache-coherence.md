# Directory coherence

## Design boundary

Model two harts, two lines and blocking private caches. Record owner, sharers, pending invalidations and data authority for stable and transient states.

## Independent checks

Race writeback against a remote read. Check latest data, single-writer ownership and progress under explicit fairness. Compare litmus outcomes to an independent memory model.

## Stop condition

A missing acknowledgement is assumed away or a pending agent can wait forever under the declared assumptions.

Use the [shared contracts](../architecture.md) and record the exact configuration in the [handoff](../handoff.md).
