# Driving at the right time: races and clocking blocks: sources and runs

Not deployed. What the pictures and code on /knowledge/races-and-clocking-blocks/ are made from (council record 2026-12-07,
C10 and C17; `knowledge-src/README.md` has the commands). A lesson's folder is one of two kinds:

- Drawings only: `run.toml` holds only `[[picture]]` entries, each drawn by `scripts/knowledge_draw.py`
  from data alone (`python3 scripts/knowledge_draw.py folder knowledge-src/races-and-clocking-blocks --check`). No Verilog,
  no `run-record.json`; `scripts/knowledge_record.py` is never run on it.
- A recorded run: Verilog files byte-identical to the page's snippets, `run.toml` with the inputs, the
  steps and the pictures, the run record `knowledge_record.py` writes, and the pictures drawn from it.

Either way every drawn file is pasted into the page byte for byte (tests/test_knowledge_lesson_anatomy.py
checks it).

This folder is a recorded run. One flip-flop, its clock rising at 5, 15 and 25 ns, driven five ways. Four
files are shown on the page as code, byte for byte: `dff.sv`, `drive_tb.sv`, `race_tb.sv` (labelled
"Wrong on purpose") and `cb_tb.sv`.

- `dff.sv`: the design, one flip-flop, `always_ff @(posedge clk) q <= d;`. Lints clean under `-Wall`.
- `drive_tb.sv`: the central picture. Drives d with `<=` after `@(posedge clk)`: 1 at 5 ns, 0 at 15 ns.
  Checks q 1 ns after each edge and prints PASS for 0, 1, 0. Writes `drive.vcd`.
- `race_tb.sv`: wrong on purpose. Drives d1 with `=` after `@(posedge clk)` and d2 with `=` after `#`
  delays that end on the same edges, so both race with their flip-flops. It lints clean (lint does not
  see a race) and prints the q values it saw with no check, since a race has no single right answer.
  Writes `race.vcd`. In the recorded Icarus run q1 is 1, 1, 0 and q2 is 1, 0, 0 after the three edges.
- `fall_tb.sv`: drives d with `=` after `@(negedge clk)`, at 10 and 20 ns; prints PASS for 0, 1, 0.
  Not shown on the page, nothing drawn.
- `skew_tb.sv`: drives d with `d <= #2 ...` after `@(posedge clk)`, the 2 ns output skew written by hand:
  d changes at 7 and 17 ns; prints PASS for 0, 1, 0. Writes `skew.vcd`.
- `round_tb.sv`: `always #3.6 clk = ~clk;` under `timescale 1ns/1ns`, for Check yourself question 5:
  prints PASS when the clock rises at 4 and 12 ns (period 8 ns). Not shown, nothing drawn.
- `cb_tb.sv`: the same flip-flop driven through a clocking block (`default input #1step output #2;`).
  Without a waiver Verilator's lint reports UNUSEDSIGNAL on the clocking output d and UNDRIVEN on the
  clocking input q, though the bench drives d and reads q through them; the file waives exactly those two
  rules around the two declarations (`lint_off`/`lint_on`, as rtl-10 teaches), so it lints clean under `-Wall`. The last step shows that
  this Icarus Verilog stops on it with a syntax error. The recorder runs no Verilator-built simulation,
  so no run of it is recorded.
- `run.toml`, `run-record.json`: the 18 steps (lint, `iverilog` and `vvp` per bench; the last step
  exits non-zero on purpose) and the record `scripts/knowledge_record.py` wrote.
- `drive-wave.svg`, `drive-wave.html`: the central picture and its table; q is the predict answer,
  marked by `--answer q`.
- `race-wave.svg`, `race-wave.html`: the race run and its table.
- `skew-wave.svg`: the run with the hand-written 2 ns drive.

Every file carries `` `timescale 1ns/1ns ``. The record was made with the OSS CAD Suite of 2026-09-28 that
CI pins: `python3 scripts/knowledge_record.py --suite ~/oss-cad-suite knowledge-src/races-and-clocking-blocks`,
then `python3 scripts/knowledge_draw.py folder knowledge-src/races-and-clocking-blocks`.
