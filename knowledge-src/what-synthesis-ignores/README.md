# What synthesis ignores: sources and runs

Not deployed. What the pictures and code on /knowledge/what-synthesis-ignores/ are made from (council record 2026-12-07,
C10 and C17; `knowledge-src/README.md` has the commands). A lesson's folder is one of two kinds:

- Drawings only: `run.toml` holds only `[[picture]]` entries, each drawn by `scripts/knowledge_draw.py`
  from data alone (`python3 scripts/knowledge_draw.py folder knowledge-src/what-synthesis-ignores --check`). No Verilog,
  no `run-record.json`; `scripts/knowledge_record.py` is never run on it.
- A recorded run: Verilog files byte-identical to the page's snippets, `run.toml` with the inputs, the
  steps and the pictures, the run record `knowledge_record.py` writes, and the pictures drawn from it.

Either way every drawn file is pasted into the page byte for byte (tests/test_knowledge_lesson_anatomy.py
checks it).

This folder is a recorded run. Inputs:

- `mixed.v`: the page's module (Verilog-2001, as the course blueprint allows for this lesson): an `assign`
  with a `#3` delay, an `initial` start value, a flip-flop, a `$display` and `always @(a) y2 = a & b;`. On
  the page, lint clean.
- `only_a.v`: a module holding only the y2 line. Yosys synthesizes it into the netlist `only_a_net.v`.
- `and_comb.sv`: the `always_comb` version of the y2 line. On the page, lint clean.
- `mixed_tb.sv`: drives a, b and a clock into `mixed`, the netlist and `and_comb`, checks every value it
  samples and prints PASS. Not on the page.

Kept outputs: `only_a_net.v` (the netlist Yosys wrote), `mixed_stat.txt` (Yosys `stat` of `mixed`) and
`mixed.vcd` (the run). Pictures: `y2-wave.svg` (the central picture, y2_rtl and y2_net marked as the predict
answer) and `all-wave.svg` with its table `all-wave.html` (Try it). The last step fails on purpose (Yosys
stops on the initialized flip-flop), so recording exits 4 by design; `--verify` exits 0.
