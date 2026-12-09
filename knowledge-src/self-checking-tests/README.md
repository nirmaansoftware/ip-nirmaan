# Self-checking tests and reference models: sources and runs

Not deployed. What the pictures and code on /knowledge/self-checking-tests/ are made from (council record 2026-12-07,
C10 and C17; `knowledge-src/README.md` has the commands). A lesson's folder is one of two kinds:

- Drawings only: `run.toml` holds only `[[picture]]` entries, each drawn by `scripts/knowledge_draw.py`
  from data alone (`python3 scripts/knowledge_draw.py folder knowledge-src/self-checking-tests --check`). No Verilog,
  no `run-record.json`; `scripts/knowledge_record.py` is never run on it.
- A recorded run: Verilog files byte-identical to the page's snippets, `run.toml` with the inputs, the
  steps and the pictures, the run record `knowledge_record.py` writes, and the pictures drawn from it.

Either way every drawn file is pasted into the page byte for byte (tests/test_knowledge_lesson_anatomy.py
checks it).

This folder is a recorded run (Icarus Verilog and Verilator from the pinned OSS CAD Suite; `run.toml`
lists every step). Its files:

- `counter.sv`: the design under test, a 4-bit counter meant to go 0 to 9 and back to 0, with the
  planted bug (it wraps at 10). On the page in stop 3, byte for byte (HTML escaped).
- `counter_fixed.sv`: the same counter wrapping at 9, as module `counter_fixed` (Verilator's `-Wall`
  wants each file named after its module). Not on the page.
- `counter_tb.sv`: the self-checking bench: clock, reset and enable, the reference model (count
  modulo 10), the checker at every falling edge, the counts and the PASS or FAIL line. On the page in
  stop 3, byte for byte (HTML escaped). Its run, "wrap-bug", writes `counter.vcd`; its output is on
  the page in stop 6.
- `fixed_tb.sv`: `counter_tb.sv` with the instance changed to `counter_fixed` and no dump: the
  "fixed" run of Try it. Not on the page.
- `silent_tb.sv`: `counter_tb.sv` on the buggy design, with a checker that runs only while
  `check_on` is 1, which nothing ever sets: the "silent" run of Try it. Not on the page.
- `recall_tb.sv`: the warm-up's rounded delay (`#2.4` under `timescale 1ns/1ns`) and Check yourself
  Q6's `$display` against `$strobe`. Not on the page; the warm-up quotes its first printed line.
- `counter.vcd`: the wrap-bug run's dump (kept output); `wrap-bug-wave.svg` and `wrap-bug-wave.html`
  are drawn from it, 90 to 130 ns, with `count` and `errors` marked as the predict answer.
- `run-record.json`: written by `scripts/knowledge_record.py`, never by hand.
