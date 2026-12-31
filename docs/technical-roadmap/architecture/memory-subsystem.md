# Memory hierarchy

## Design boundary

Start with blocking L1 and uncached I/O. Define refill, eviction, error and flush precedence before merging misses. Make DMA buffer ownership explicit.

## Independent checks

Invalidate during a walk and during refill. Test a dirty victim with downstream failure. Trace both byte lanes on the 64-to-32-bit path.

## Stop condition

A stale translation survives invalidation or a device read is speculated.

Use the [shared contracts](../architecture.md) and record the exact configuration in the [handoff](../handoff.md).
