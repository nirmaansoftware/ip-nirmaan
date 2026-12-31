**Reconciling (G0.2).** `reconcile` answers for a list of wanted configurations
and lists the records nobody asked for. Evidence is bound to the bytes of its
report: a removed or changed report makes the answer `unknown`, with the reason.
Tests: `tests/test_nirmaan_inventory.py`.

**The contract met real blocks.** It asked for at least one parameter of 1 or
more. Options that are off are 0, and some blocks have no parameter, so both are
allowed now.
