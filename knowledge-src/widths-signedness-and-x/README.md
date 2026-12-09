# Widths, signedness and X: sources and runs

Not deployed. What the pictures and code on /knowledge/widths-signedness-and-x/ are made from (council record 2026-12-07,
C10 and C17; `knowledge-src/README.md` has the commands). A lesson's folder is one of two kinds:

- Drawings only: `run.toml` holds only `[[picture]]` entries, each drawn by `scripts/knowledge_draw.py`
  from data alone (`python3 scripts/knowledge_draw.py folder knowledge-src/widths-signedness-and-x --check`). No Verilog,
  no `run-record.json`; `scripts/knowledge_record.py` is never run on it.
- A recorded run: Verilog files byte-identical to the page's snippets, `run.toml` with the inputs, the
  steps and the pictures, the run record `knowledge_record.py` writes, and the pictures drawn from it.

Either way every drawn file is pasted into the page byte for byte (tests/test_knowledge_lesson_anatomy.py
checks it).

This folder is a recorded run. The six modules shown on the page, each identical to its `<pre>` block:

- `add8.sv`: an 8-bit sum kept in 8 bits and in 9 (the central picture).
- `drop_bit.sv`: wrong on purpose, a 9-bit value into 8 bits (lint: WIDTHTRUNC, UNUSEDSIGNAL).
- `extend.sv`: a signed and an unsigned 4-bit value widened to 8 bits with size casts.
- `sign_mix.sv`: wrong on purpose, an unsigned plus a signed operand into 16 bits (lint: WIDTHEXPAND).
- `sign_fix.sv`: the same sum with each operand widened by its own kind first.
- `x_demo.sv`: an unknown r through AND, OR, + and an `if`.

The benches, not on the page: `add8_tb.sv` (makes `add8.vcd`), `values_tb.sv` (add8, extend and sign_fix:
the quiz's 180 + 90, the widened patterns, the comparison in Go deeper), `traps_tb.sv` (the two
wrong-on-purpose modules) and `x_tb.sv` (makes `x.vcd`). Each checks its values and prints PASS.
`run-record.json` is written by `scripts/knowledge_record.py`; the `.svg` and `.html` files are drawn from
the VCD files (two waveforms) and from data (the Try it bit register and its table).
