# Your first testbench: sources and runs

Not deployed. What the pictures and code on /knowledge/your-first-testbench/ are made from (council record 2026-12-07,
C10 and C17; `knowledge-src/README.md` has the commands). A lesson's folder is one of two kinds:

- Drawings only: `run.toml` holds only `[[picture]]` entries, each drawn by `scripts/knowledge_draw.py`
  from data alone (`python3 scripts/knowledge_draw.py folder knowledge-src/your-first-testbench --check`). No Verilog,
  no `run-record.json`; `scripts/knowledge_record.py` is never run on it.
- A recorded run: Verilog files byte-identical to the page's snippets, `run.toml` with the inputs, the
  steps and the pictures, the run record `knowledge_record.py` writes, and the pictures drawn from it.

Either way every drawn file is pasted into the page byte for byte (tests/test_knowledge_lesson_anatomy.py
checks it).

This folder is a recorded run. `clk_ps.sv` and `clk_ns.sv` are the two precision benches shown in stop 2
(the same clock line, `always #2.5 clk = ~clk;`, under `timescale 1ns/1ps` and 1ns/1ns); their printed rise
times are the central picture's table and the Try it. `round_ns.sv` is not shown: it records the rounding
behind Check yourself question 1 (`#1.4` waits 1 ns under 1ns/1ns) and prints PASS. `counter.sv` and
`counter_tb.sv` are the worked example's design and bench, shown byte for byte; `counter.vcd` is their dump,
drawn as `counter-wave.svg` and `counter-wave.html`. `run.toml` lints every file with Verilator
(`-Wall --timing`) and runs every bench in Icarus Verilog; `run-record.json` is the record
`scripts/knowledge_record.py` wrote.
