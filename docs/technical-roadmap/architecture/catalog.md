# Catalog adapter

## Design boundary

Separate component identity from run results. Match revision, parameters, claim and target exactly. Resolve exclusion before returning an artifact.

## Independent checks

Replay all six catalog cases in both record orders. Record unknown on a missing dimension match.

## Stop condition

Two records conflict or an input lacks a source revision.

Use the [shared contracts](../architecture.md) and record the exact configuration in the [handoff](../handoff.md).
