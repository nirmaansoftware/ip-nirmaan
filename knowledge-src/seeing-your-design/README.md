# Seeing your design: a first testbench and waveform: sources and runs

Not deployed. What the pictures and code on /knowledge/seeing-your-design/ are made from (council record 2026-12-07,
C10 and C17; `knowledge-src/README.md` has the commands). A lesson's folder is one of two kinds:

- Drawings only: `run.toml` holds only `[[picture]]` entries, each drawn by `scripts/knowledge_draw.py`
  from data alone (`python3 scripts/knowledge_draw.py folder knowledge-src/seeing-your-design --check`). No Verilog,
  no `run-record.json`; `scripts/knowledge_record.py` is never run on it.
- A recorded run: Verilog files byte-identical to the page's snippets, `run.toml` with the inputs, the
  steps and the pictures, the run record `knowledge_record.py` writes, and the pictures drawn from it.

Either way every drawn file is pasted into the page byte for byte (tests/test_knowledge_lesson_anatomy.py
checks it).

This folder is a recorded run (Icarus Verilog and Verilator from the OSS CAD Suite CI pins):

- `counter.sv`: the design under test, a 4-bit counter with an asynchronous active-low reset `rst_n` and an
  enable `en`. Shown on the page byte for byte.
- `counter_tb.sv`: the page's testbench. Clock from 0 with `always #5`, reset and enable rise at 12 ns, `en`
  low from 42 to 62 ns, `$finish` at 80 ns; prints PASS when count is 5 at 80 ns. Shown on the page byte for
  byte; writes `counter.vcd`.
- `wrap_tb.sv`: the stored run of Try it, not shown on the page. The same counter with `en` held at 1 to
  200 ns, so count wraps from 15 to 0 at 165 ns; prints PASS when count is 15 at 160 ns, 0 at 170 ns and 3 at
  200 ns. Writes `wrap.vcd`.
- `counter-wave.svg`, `counter-wave.html`: the central picture and its table, drawn from `counter.vcd`, with
  count marked as the predict answer (`--answer count`).
- `wrap-wave.html`: the table of `wrap.vcd` from 150 to 170 ns, shown in Try it (no second waveform: it
  would not fit the page budget).
- `run-record.json`: written by `knowledge_record.py`.

The page also shows two excerpts of `counter.vcd` (the scope and variable lines, and the changes from `#12`
to `#15`) and the commands and output of steps 3 and 4 of the record, each copied unchanged.
