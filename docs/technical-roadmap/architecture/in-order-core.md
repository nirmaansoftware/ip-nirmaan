# Embedded and real-time cores

## Design boundary

E0 starts with integer decode, forwarding and one memory request. E1 adds M and C separately. Resolve older exceptions before younger redirects. R1 replaces variable latency memory with scratchpads.

## Independent checks

Test dependent loads during redirects, interrupt arrival during divide and compressed instructions crossing a fetch boundary. For R2 inject a single-lane mismatch.

## Stop condition

A claimed worst-case bound lacks a finite bus wait assumption.

Use the [shared contracts](../architecture.md) and record the exact configuration in the [handoff](../handoff.md).
