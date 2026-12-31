# Milestone 95 - System intent

The generator's front end (technical roadmap G1): a JSON file that says which CPU
and devices a small system has, resolved into addresses and interrupt numbers.
Design: `docs/SYSTEM_INTENT.md`. Tests: `tests/test_nirmaan_soc.py`.

**Refused, with every reason (G1.1).** More than thirty invalid edits of the
roadmap's PicoRV32 system are each refused by a message that names the path, the
value and the device; a shared slot or interrupt names both. Nothing is written.

**The same intent gives the same bytes.** Both resolved systems are kept in
`tests/fixtures/soc/`. Their addresses are also checked against a table worked out
by hand.

**A new kind of device is one registration.** The resolver names no device.
