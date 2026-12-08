# Parameters and generate: sources and runs

Not deployed. What the pictures and code on /knowledge/parameters-and-generate/ are made from (council record 2026-12-07,
C10 and C17; `knowledge-src/README.md` has the commands). A lesson's folder is one of two kinds:

- Drawings only: `run.toml` holds only `[[picture]]` entries, each drawn by `scripts/knowledge_draw.py`
  from data alone (`python3 scripts/knowledge_draw.py folder knowledge-src/parameters-and-generate --check`). No Verilog,
  no `run-record.json`; `scripts/knowledge_record.py` is never run on it.
- A recorded run: Verilog files byte-identical to the page's snippets, `run.toml` with the inputs, the
  steps and the pictures, the run record `knowledge_record.py` writes, and the pictures drawn from it.

Either way every drawn file is pasted into the page byte for byte (tests/test_knowledge_lesson_anatomy.py
checks it).

This folder is a recorded run (Verilator, Icarus Verilog and Yosys from the OSS CAD Suite CI pins). No
waveform: the page's table of elaborations takes its values from the Yosys steps.

On the page, byte for byte (each lint clean under `verilator --lint-only -Wall`):

- `addn.sv`: the central picture's adder, `parameter int N = 4`, a generate `for` loop of `full_adder`.
- `full_adder.sv`: the one-bit full adder the loop places (the gate equations).
- `add_pair.sv`: stop 2, two `addn` instances with `#(.N(8))` and `#(.N(3))`.
- `count_to.sv`: stop 3, a counter from 0 to MAX with `localparam int W = $clog2(MAX + 1)`.
- `opt_reg.sv`: stop 5, a generate `if` that builds a register (REG = 1) or a wire (REG = 0).

Runs only, not on the page:

- `addn_tb.sv`: checks every sum of `addn` for N = 2, 4, 6 and 8 (a generate loop of four checks) and prints
  the worked example, N = 6, 45 + 30; prints PASS per N.
- `count_to_tb.sv`: `count_to` with MAX = 64 reaches 64, then goes back to 0; prints PASS.
- `clog2_tb.sv`: Icarus prints `$clog2(N)` for N = 0 to 256 and compares each with the smallest k with
  2**k >= N; prints PASS.
- `clog2_elab.sv`: Verilator prints the same values while it elaborates (`$info`, step 8).
- `pick.sv`, `pick_tb.sv`: Go deeper, wrong on purpose. `pick` with N = 1 declares `sel` as `[-1:0]`;
  Verilator warns ASCRANGE, WIDTHTRUNC and UNUSEDSIGNAL (`-Wno-fatal`, exit 0) and Icarus prints a 2-bit sel.

Drawings: `addr3-bits.svg` and `addr3-states.html`, the bit register of stop 3 (three address bits, read
unsigned); `a45-bits.svg` and `b30-bits.svg`, the worked example's operands. `run-record.json`: written by
`knowledge_record.py`.
