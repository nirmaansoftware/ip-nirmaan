# Sequential logic: blocking and nonblocking: sources and runs

Not deployed. What the pictures and code on /knowledge/blocking-and-nonblocking/ are made from (council record 2026-12-07,
C10 and C17; `knowledge-src/README.md` has the commands). A lesson's folder is one of two kinds:

- Drawings only: `run.toml` holds only `[[picture]]` entries, each drawn by `scripts/knowledge_draw.py`
  from data alone (`python3 scripts/knowledge_draw.py folder knowledge-src/blocking-and-nonblocking --check`). No Verilog,
  no `run-record.json`; `scripts/knowledge_record.py` is never run on it.
- A recorded run: Verilog files byte-identical to the page's snippets, `run.toml` with the inputs, the
  steps and the pictures, the run record `knowledge_record.py` writes, and the pictures drawn from it.

Either way every drawn file is pasted into the page byte for byte (tests/test_knowledge_lesson_anatomy.py
checks it).

This folder is a recorded run. Three files are shown on the page as code, byte for byte:
`shift_nonblocking.sv`, `shift_blocking.sv` (labelled "Wrong on purpose: lint reports BLKSEQ") and
`swap_nonblocking.sv`. Every value the page states comes from the two benches here. No delays: every
register changes at the edge itself (the page's simplified model).

- `shift_nonblocking.sv`: a two-stage shift register in one `always_ff` block, `q1 <= d; q2 <= q1;`.
  Lints clean under `-Wall`.
- `shift_blocking.sv`: the same lines with `=`. Wrong on purpose: lint reports BLKSEQ (two warnings).
- `swap_nonblocking.sv`: loads a = 3, b = 5 at an edge where `load` is 1, then swaps a and b with `<=` at
  every edge where `load` is 0. Lints clean.
- `swap_blocking.sv`: the same with `=` (not shown on the page). Wrong on purpose: BLKSEQ (four warnings).
- `chain_nonblocking.sv`, `chain_blocking.sv`: three-stage chains with `<=` and with `=`, for Check
  yourself questions 1 and 2 (not shown on the page; the blocking one gives three BLKSEQ warnings).
- `blocking_tb.sv`: the bench for the central picture, stops 1 to 5, the worked example and Try it.
  `clk` rises at 5, 15, 25 and 35 ns; `d` is 1 from 12 to 22 ns; `load` is 1 until 10 ns. It prints every
  value 1 ns before and 1 ns after each edge, checks them, prints PASS and writes `blocking.vcd`.
- `chain_tb.sv`: the bench for Check yourself questions 1 and 2: three edges with `d` = 0 clear both
  chains to 000, then `d` is 1 at the edge at 35 ns only. It checks q1 q2 q3 after the edges at 35, 45 and
  55 ns and prints PASS. Nothing is drawn from it.
- `run.toml`, `run-record.json`: the steps (a `verilator --lint-only -Wall` of each design file, with
  `-Wno-fatal` for the three written with `=`; each bench linted with every warning on except BLKSEQ,
  which only those three files raise; `iverilog` and `vvp` for each bench; `yosys` `synth` and `stat` of
  both shift registers, which count two flip-flops for `<=` and one for `=`) and the record
  `scripts/knowledge_record.py` wrote.
- `shift-wave.svg`, `shift-wave.html`: the central picture and its table, every change from 0 to 40 ns;
  q2 and q2b are the predict answer, marked by `--answer`.

Every file carries `` `timescale 1ns/1ns ``. The record was made with the OSS CAD Suite of 2026-09-28 that
CI pins: `python3 scripts/knowledge_record.py --suite ~/oss-cad-suite knowledge-src/blocking-and-nonblocking`,
then `python3 scripts/knowledge_draw.py folder knowledge-src/blocking-and-nonblocking`.
