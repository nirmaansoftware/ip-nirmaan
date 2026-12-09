# Reading waveforms: sources and runs

Not deployed. What the pictures and code on /knowledge/reading-waveforms/ are made from (council record 2026-12-07,
C10 and C17; `knowledge-src/README.md` has the commands). A lesson's folder is one of two kinds:

- Drawings only: `run.toml` holds only `[[picture]]` entries, each drawn by `scripts/knowledge_draw.py`
  from data alone (`python3 scripts/knowledge_draw.py folder knowledge-src/reading-waveforms --check`). No Verilog,
  no `run-record.json`; `scripts/knowledge_record.py` is never run on it.
- A recorded run: Verilog files byte-identical to the page's snippets, `run.toml` with the inputs, the
  steps and the pictures, the run record `knowledge_record.py` writes, and the pictures drawn from it.

Either way every drawn file is pasted into the page byte for byte (tests/test_knowledge_lesson_anatomy.py
checks it).

This folder is a recorded run (Icarus Verilog and Verilator from the OSS CAD Suite CI pins). It holds the
course's counter with its planted wrap bug, the design tb-03 finds the bug in, written and recorded here
because tb-03's run is not on main yet (fact-check builder notes).

- `counter.sv`: the design under test, a 4-bit counter with a synchronous reset `rst` and an enable `en`,
  meant to count 0 to 9; the planted bug makes it wrap after 10. Shown on the page byte for byte.
- `counter_tb.sv`: the self-checking bench. Clock from 0 with `always #5`, reset until 10 ns, then `en` at 1;
  a reference model `expected`; `prev`, a flip-flop of the bench fed by `count`; a checker at every falling
  edge that prints each mismatch and a last line `checks=21 errors=11 FAIL`; `$finish` at 215 ns. Not shown
  whole on the page (the budget); its `prev` line is quoted on it unchanged. Writes `counter.vcd`.
- `partial_tb.sv`: a small bench with no design: a 4-bit value `v` with one bit set to x from 10 to 30 ns,
  and a 1-bit `p` set to 1 and back to 0 at 20 ns, in one time step. Prints PASS. Writes `partial.vcd`.
- `wave-hex.svg`, `wave-hex.html`: the central picture and its table, one cursor point per rising edge from
  15 to 115 ns, values in hex, `count` and `prev` marked as the predict answer.
- `wave-dec.html`, `wave-bin.html`: count at the rising edges at 95, 105 and 115 ns, in decimal and in binary,
  as the drawer's tables (Try it).
- `partial-bin.svg`, `partial-hex.html`: `partial.vcd` in binary, and as a table in hex (Try it).
- `run-record.json`: written by `knowledge_record.py`.

The page also shows an excerpt of `counter.vcd` (the lines from `#105` up to `#110`), the first two
mismatch lines and the last result line the wrap-bug run printed, each copied unchanged.
