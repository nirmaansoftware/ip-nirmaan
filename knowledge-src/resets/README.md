# Resets: sources and runs

Not deployed. What the pictures and code on /knowledge/resets/ are made from (council record 2026-12-07,
C10 and C17; `knowledge-src/README.md` has the commands). A lesson's folder is one of two kinds:

- Drawings only: `run.toml` holds only `[[picture]]` entries, each drawn by `scripts/knowledge_draw.py`
  from data alone (`python3 scripts/knowledge_draw.py folder knowledge-src/resets --check`). No Verilog,
  no `run-record.json`; `scripts/knowledge_record.py` is never run on it.
- A recorded run: Verilog files byte-identical to the page's snippets, `run.toml` with the inputs, the
  steps and the pictures, the run record `knowledge_record.py` writes, and the pictures drawn from it.

Either way every drawn file is pasted into the page byte for byte (tests/test_knowledge_lesson_anatomy.py
checks it).

This folder is a recorded run. The three counters are shown on the page, each byte for byte (HTML
escaped inside `<pre class="kcode"><code>`); the bench is not shown.

- `count_sync.sv`: a 4-bit counter with a synchronous, active-low reset: one `always_ff` block on
  `posedge clk`; `rst_n` at 0 loads 0, otherwise the counter adds one.
- `count_async.sv`: the same with an asynchronous reset: `or negedge rst_n` in the sensitivity list.
- `count_none.sv`: the same counter with no reset.
- `resets_tb.sv`: the bench for the central picture, the worked example and Check yourself. `clk` is 0
  at 0 ns and rises at 5, 15, 25 ns and every 10 ns after; `rst_n` is 1 at 0 ns, low from 2 to 12 ns and
  from 48 to 62 ns; the run ends at 68 ns. It checks all three counters at twelve fixed times (the
  no-reset counter `x` at each), prints PASS, and writes `resets.vcd`. One net drives both kinds of
  reset only so the counters can be compared in one run; a `lint_off SYNCASYNCNET` pair around it says
  so (without it, `verilator -Wall` reports SYNCASYNCNET).
- `run.toml`, `run-record.json`: the steps (a `verilator --lint-only -Wall` of each counter alone and of
  the bench with all three, then `iverilog` and `vvp`) and the record `scripts/knowledge_record.py`
  wrote.
- `resets-wave.svg`, `resets-wave.html`: the central picture and its table, every change from 0 to
  65 ns; the three counters are the predict answer, marked by `--answer`.

Every file uses `` `timescale 1ns/1ns ``. The record was made with the OSS CAD Suite of 2026-09-28 that
CI pins: `python3 scripts/knowledge_record.py --suite ~/oss-cad-suite knowledge-src/resets`, then
`python3 scripts/knowledge_draw.py folder knowledge-src/resets`.
