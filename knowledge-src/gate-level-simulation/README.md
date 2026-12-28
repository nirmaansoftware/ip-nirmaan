# Gate-level simulation: sources and runs

Not deployed. The example on /knowledge/gate-level-simulation/ is pick.sv. knowledge-src/gate-level-simulation/pick.sv with pick_tb.sv, 2026-12-28, Icarus Verilog 14.0 devel on the RTL (y=1); netlist made by Yosys 0.69 (synth -flatten; abc -g NAND; write_verilog -noattr -noexpr) and simulated with Yosys simcells.v (y=x).
