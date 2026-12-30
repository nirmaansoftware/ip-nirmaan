# Milestone 93 - Every size of a parameterized block

The first base cell run as a real project (a reset synchronizer, 2026-12-30)
passed lint, simulation and synthesis at its default 2 stages. Its reviewer sent
it back, correctly: no record showed the other supported depths built, or that a
depth below 2 was refused. `sizes.check` closes that for every RTL stage: the
seat lists the sizes, and Verilator and Yosys judge each one before review.
Design and limits: `docs/SIZE_SWEEP.md`. Tests: `tests/test_size_sweep.py`.

The new tool and the RTL skill's new line change the harness fingerprint, on
purpose: later trials are on a different harness from the recorded ones.
