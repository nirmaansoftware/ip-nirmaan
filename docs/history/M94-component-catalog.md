# Milestone 94 - The component catalog

The first package of the technical roadmap (`technical-roadmap.md`, G0.1): a
read-only reader that says what is on record for one exact configuration. Design:
`docs/COMPONENT_CATALOG.md`. Tests: `tests/test_nirmaan_catalog.py`.

**An answer never spreads.** The key is component, revision, parameters, target
and claim, compared exactly. The roadmap's six queries are run in both orders of
the records: 64 words match, 128 are unknown, 256 are excluded.

**A catalog that contradicts itself gives no answers.** Two records for one key,
or a name written twice in the file, refuse the whole file.

It reads synthetic records only. Real blocks are G0.2.
