# Constraints and the solver: sources and runs

Not deployed. The example on /knowledge/constraints-and-the-solver/ is solve_tb.sv. knowledge-src/constraints-and-the-solver/solve_tb.sv, 2026-12-28, Verilator 5.053 devel with the z3 solver on the path: lint with --lint-only -Wall --timing -Wno-UNUSEDSIGNAL clean (the tool does not see reads through a class) except one WIDTHEXPAND warning on the deliberate lo < med < hi line, which is the lesson's point; built with -Wno-WIDTHEXPAND; verilator --binary --timing -j 1, run, output shown on the page without Verilator's report lines.
