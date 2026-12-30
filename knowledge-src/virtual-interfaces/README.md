# Interfaces and virtual interfaces: sources and runs

Not deployed. The example on /knowledge/virtual-interfaces/ is vif_tb.sv. knowledge-src/virtual-interfaces/vif_tb.sv, 2026-12-28, Verilator 5.053 devel: lint with --lint-only -Wall --timing -Wno-DECLFILENAME -Wno-UNDRIVEN -Wno-UNUSEDSIGNAL clean (the last two because the tool does not see the accesses made through the class); verilator --binary --timing -j 1, run, output shown on the page without Verilator's report lines.
