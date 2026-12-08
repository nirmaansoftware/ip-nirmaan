# Lint and coding style: sources and runs

Not deployed. What the pictures and code on /knowledge/lint-and-coding-style/ are made from (council record 2026-12-07,
C10 and C17; `knowledge-src/README.md` has the commands). A lesson's folder is one of two kinds:

- Drawings only: `run.toml` holds only `[[picture]]` entries, each drawn by `scripts/knowledge_draw.py`
  from data alone (`python3 scripts/knowledge_draw.py folder knowledge-src/lint-and-coding-style --check`). No Verilog,
  no `run-record.json`; `scripts/knowledge_record.py` is never run on it.
- A recorded run: Verilog files byte-identical to the page's snippets, `run.toml` with the inputs, the
  steps and the pictures, the run record `knowledge_record.py` writes, and the pictures drawn from it.

Either way every drawn file is pasted into the page byte for byte (tests/test_knowledge_lesson_anatomy.py
checks it).

This folder is a recorded run with no drawings (the row needs no drawer: code and recorded tool output).
Every file is a small SystemVerilog module of our own, with `` `timescale 1ns/1ns ``:

- `count_planted.sv`: the central picture's module, shown on the page. A counter meant to count 0 to 9,
  with four problems planted on purpose: the typo `lsat` for `last` (line 11), `next` declared 3 bits wide
  (line 9), no value for `next` when `en` is 0 (lines 13 to 15), and `=` in the `always_ff` block (lines 18
  and 19). It also holds the counting bug (`4'd10` on line 14), kept in every version. Wrong on purpose.
- `count_fix1.sv`, `count_fix2.sv`, `count_fix3.sv`: the planted module with the typo, then the width, then
  the latch fixed, one at a time (not shown in full; the page names each changed line). Wrong on purpose.
- `count10.sv`: all four fixed; lints clean under `-Wall`; shown on the page. Its line 15 still compares
  with `4'd10`, so it counts 0 to 10: the bug lint cannot see.
- `count_right.sv`: `count10.sv` with `4'd9` on line 15 (Try it's answer); lints clean.
- `count10_tb.sv`: the self-checking bench. It runs both counters from reset for eleven edges, prints
  count10's values, checks both against the values the page gives and prints PASS.
- `low_nibble.sv`: stop 5's waiver, shown on the page; lints clean. `nibble_bare.sv` is the same module
  without the waiver lines, so the run shows the warning the waiver turns off. Wrong on purpose.
- `sens_list.sv`: `always @(a) y = a & b;` with `b` left out of the list (Go deeper, stop 6). Wrong on
  purpose, and `-Wall` reports nothing, which is the point. Not shown as a block on the page.
- `quiz_latch.sv`, `quiz_width.sv`: the lines of Check yourself Q1 and Q2 in small modules, so their
  answers come from the run. Wrong on purpose; not shown as blocks on the page.
- `count_none.sv`: `count10.sv` with the typo put back and `` `default_nettype none `` as its first line
  (stop 4). Icarus Verilog stops with an error: the folder's last step. Not shown as a block on the page.
- `run.toml`: the steps; `run-record.json`: the record `scripts/knowledge_record.py` wrote with the pinned
  OSS CAD Suite. The script exits 4 because the last step is an error on purpose; `--verify` exits 0.
  The warning names each run reports are listed in the fact-check file's "Runs" line.
