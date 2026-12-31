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

## What the reader refuses

A name written twice in one object, an unknown or missing field, an empty text, a
parameter that is not an integer (`true` and `32.0` are not), a record with neither
a fixture nor a reason, and two records for one key, even when they agree. The
whole file is refused, so no answer comes from a catalog that contradicts itself.

## Limits

- It reads the synthetic format of `docs/technical-roadmap/catalog-cases.json`
  only, and refuses a file that is not marked synthetic. A `fixture_id` is not
  evidence. Real records must also bind the report's bytes, the tool's version,
  the command and the outcome.
- `contracts/component.schema.json` asks for parameters of 1 or more. The reader
  takes any integer, because real blocks use 0 (an option switched off, a reset
  value). Which of the two is right is to be settled in G0.2.
