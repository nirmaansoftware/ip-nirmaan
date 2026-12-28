# Seeds and repeatable runs: sources and runs

Not deployed. The example on /knowledge/seeds-and-repeatable-runs/ is seed_tb.sv. knowledge-src/seeds-and-repeatable-runs/seed_tb.sv, 2026-12-28, Verilator 5.053 devel with the z3 solver on the path: lint with --lint-only -Wall --timing -Wno-UNUSEDSIGNAL clean (the tool does not see reads through a class); run with +verilator+seed+5, again with 5, then 9; verilator --binary --timing -j 1, run, output shown on the page without Verilator's report lines.
