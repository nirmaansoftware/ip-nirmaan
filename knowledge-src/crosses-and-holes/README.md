# Crosses and holes: sources and runs

Not deployed. The example on /knowledge/crosses-and-holes/ is group_tb.sv. knowledge-src/crosses-and-holes/group_tb.sv, 2026-12-28, Verilator 5.053 devel: lint with --lint-only -Wall --timing -Wno-UNDRIVEN -Wno-UNUSEDSIGNAL clean (those two warnings come from the tool's own covergroup internals); --binary --coverage-user, then verilator_coverage; the two empty cross bins are read from its coverage file. The page shows the output without Verilator's report lines.
