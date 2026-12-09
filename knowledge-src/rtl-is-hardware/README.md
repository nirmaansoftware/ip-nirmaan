# RTL is hardware, not a program: sources and runs

Not deployed. What the pictures and code on /knowledge/rtl-is-hardware/ are made from (council record 2026-12-07,
C10 and C17; `knowledge-src/README.md` has the commands). A lesson's folder is one of two kinds:

- Drawings only: `run.toml` holds only `[[picture]]` entries, each drawn by `scripts/knowledge_draw.py`
  from data alone (`python3 scripts/knowledge_draw.py folder knowledge-src/rtl-is-hardware --check`). No Verilog,
  no `run-record.json`; `scripts/knowledge_record.py` is never run on it.
- A recorded run: Verilog files byte-identical to the page's snippets, `run.toml` with the inputs, the
  steps and the pictures, the run record `knowledge_record.py` writes, and the pictures drawn from it.

Either way every drawn file is pasted into the page byte for byte (tests/test_knowledge_lesson_anatomy.py
checks it).

This folder is a recorded run. Every file in the run uses `` `timescale 1ns/1ns ``.

- `rtl_parts.sv`: the file shown on the page: an XOR gate (`assign s = a ^ b;`), a 2-to-1 multiplexer
  (`assign y = sel ? s : c;`) and a D flip-flop (`always_ff @(posedge clk) q <= y;`).
- `rtl_parts_swapped.sv`: the same three lines with the first two swapped.
- `rtl_parts_reversed.sv`: the same three lines in reverse order.
- `rtl_parts_tb.sv`: the bench for the central picture, stop 4, the worked example and Try it. It drives
  all three orders with the same inputs (clk rises at 10 and 30 ns; a = 1, b = 1, c = 0, sel = 1; a falls
  at 22 ns), prints s, y and q of each order at 15, 25 and 35 ns, checks them and prints PASS.
- `run.toml`, `run-record.json`: the steps (a `verilator --lint-only -Wall` of each design file and of the
  bench, then `iverilog` and `vvp`, then a Yosys `synth` and `stat` of each order) and the record
  `scripts/knowledge_record.py` wrote.
- `parts.toml`: the netlist the `circuit` drawer reads (`xor`, `mux2`, `dff`); its three `[[row]]`
  entries are copied from the `vvp` step's lines at 15, 25 and 35 ns.
- `parts-circuit.svg`: the central picture, shown with the row at 15 ns.
- `parts-rows.html`: the worked example's table, the three rows of the run.

The record was made with the OSS CAD Suite of 2026-09-28 that CI pins:
`python3 scripts/knowledge_record.py --suite ~/oss-cad-suite knowledge-src/rtl-is-hardware`, then
`python3 scripts/knowledge_draw.py folder knowledge-src/rtl-is-hardware`.
