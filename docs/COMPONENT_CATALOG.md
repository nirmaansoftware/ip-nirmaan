# The component catalog

Roadmap package G0 (`technical-roadmap.md`), milestone M94.

A generator picks blocks from a catalog, and must know what has been shown for
the exact configuration it is about to build. The mistake to prevent is evidence
that spreads: a memory checked at 64 words, listed as if every depth were checked.

## Identity

A record belongs to a component, a revision, a full set of parameters, a target
and a claim. `Catalog.lookup` in `src/nirmaan/catalog.py` compares all five. The
order of the parameters does not matter. A parameter missing on either side is a
different configuration.

| Answer | Meaning |
|---|---|
| `match` | One record has this key. The answer names it, and does not say that the hardware passed |
| `excluded` | The record says why it does not count. This comes before any fixture it also names |
| `unknown` | No record. The answer keeps the key that was asked for |

There is no nearest size and no latest revision.

## Reconciling

`reconcile(wanted, catalog, folder)` answers for a whole list of configurations
and lists the records nobody asked for (`extra`).

A record in a catalog that is not synthetic carries `evidence`: the report's path
and SHA-256, the tool, its version, the command and the result. When the report in
`folder` is missing or has other bytes, the answer is `unknown` with that reason. A
match hands over the evidence with its result, which may be `fail`: reading the
result is the caller's job.

Every `unknown` says why. For a missing record it names the first part of the key
at which no record is left, so "no such block" and "not at this size" differ.

## What the reader refuses

A name written twice in one object, an unknown or missing field, an empty text, a
parameter that is not an integer of 0 or more (`true` and `32.0` are not), a report
outside the folder, a fixture in a catalog that is not synthetic, a record with
neither a fixture nor evidence nor a reason, and two records for one key, even when
they agree. The whole file is refused, so no answer comes from a catalog that
contradicts itself.

## What real blocks changed in the contract

`contracts/component.schema.json` asked for at least one parameter, each of 1 or
more. Real blocks have options that are off (0) and some have no parameter at all.
Both are allowed now. The empty set is a key like any other: it matches no record
that has parameters.

## Limits

A digest shows that a report is the one recorded, not that its tool ran or that its
claim is right. Records of private blocks, and the script that writes them, stay in
the private repository.
