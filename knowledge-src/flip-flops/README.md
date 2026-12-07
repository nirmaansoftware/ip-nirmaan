# Flip-flops: the edge matters: sources and runs

Not deployed. What the pictures and code on /knowledge/flip-flops/ are made from (council record 2026-12-07,
C10 and C17; `knowledge-src/README.md` has the commands). A lesson's folder is one of two kinds:

- Drawings only: `run.toml` holds only `[[picture]]` entries, each drawn by `scripts/knowledge_draw.py`
  from data alone (`python3 scripts/knowledge_draw.py folder knowledge-src/flip-flops --check`). No Verilog,
  no `run-record.json`; `scripts/knowledge_record.py` is never run on it.
- A recorded run: Verilog files byte-identical to the page's snippets, `run.toml` with the inputs, the
  steps and the pictures, the run record `knowledge_record.py` writes, and the pictures drawn from it.

Either way every drawn file is pasted into the page byte for byte (tests/test_knowledge_lesson_anatomy.py
checks it).

This folder is a recorded run. The page shows no code (blueprint decision 7: no Verilog on this
course's pages); the files here are what its waveforms and its stepper's states come from.

- `d_latch.sv`: the D latch, written behaviourally (`always_latch`): while `en` is 1, `q` follows `d`;
  while `en` is 0, `q` holds. No delay.
- `d_flip_flop.sv`: the rising-edge D flip-flop: at each rising edge of `clk` it copies `d`, and `q`
  shows the copy 1 ns later (the clock-to-q delay, a teaching model, not taken from a real chip). `q` starts at 0.
- `master_slave.sv`: a flip-flop built from two `d_latch` instances, the master enabled by NOT `clk`, the
  slave by `clk`; `m` is the master's output. No delay. Not drawn: the stepper in stop 2 states its values.
- `flip_flop_tb.sv`: the bench for the central picture, the stepper and the worked example. One `clk` (1
  from 0 to 5 ns, rising at 10, 20 and 30 ns, 1 for 5 ns each time) and one `d` (rises at 13 ns, falls at
  24 ns) drive all three circuits. It prints every change, checks seven points and the edge times worked
  out by hand, prints PASS, and writes `flip_flop.vcd`. The run ends at 38 ns.
- `pulse_tb.sv`: the bench for "Try it": the same latch and flip-flop; `d` pulses high from 12 to 14 ns,
  while `clk` is 1, and from 16 to 18 ns, while `clk` is 0. It prints PASS only when the latch's `q` copies
  the first pulse and nothing else, and the flip-flop's `q` never changes; it writes `pulse.vcd`. The run
  ends at 24 ns.
- `run.toml`: the inputs, the steps (a `verilator --lint-only -Wall` of each bench with its models, then
  `iverilog` and `vvp` for each) and the pictures.
- `run-record.json`: written by `scripts/knowledge_record.py`: tool versions, commands, exit codes, hashes
  and each step's output.
- `flip_flop.vcd`, `pulse.vcd`: the kept outputs.
- `flip-flop-wave.svg`, `flip-flop-wave.html`: the first run (CLK, D, Q(latch), Q(FF)) and its table, for
  the central picture's wave cursor; Q(FF), the predict answer, is marked by `--answer Q(FF)`.
- `pulse-wave.svg`, `pulse-wave.html`: the second run and its table, in "Try it".

Every bench uses `` `timescale 1ns / 1ns `` so the drawings' time labels read in ns. The record was made
with the OSS CAD Suite of 2026-09-28 that CI pins:
`python3 scripts/knowledge_record.py --suite ~/oss-cad-suite knowledge-src/flip-flops`, then
`python3 scripts/knowledge_draw.py folder knowledge-src/flip-flops`.
