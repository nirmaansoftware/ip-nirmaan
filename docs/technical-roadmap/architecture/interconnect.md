# Fabric and bridges

## Design boundary

Begin with the fabric fixture. Preserve source identity through ID conversion. Split reads and writes into independent scoreboards. Record unsupported bursts before issuing downstream traffic.

## Independent checks

Exercise a slow target, repeated IDs, independent AW and W arrival, byte strobes and the TileLink error table in architecture.md.

## Stop condition

A rejected transfer changes state, an accepted beat disappears or a response is delivered to the wrong owner.

Use the [shared contracts](../architecture.md) and record the exact configuration in the [handoff](../handoff.md).
