# Latches: sources and runs

Not deployed. What the pictures and code on /knowledge/latches/ are made from (council record 2026-12-07,
C10 and C17; `knowledge-src/README.md` has the commands). A lesson's folder is one of two kinds:

- Drawings only: `run.toml` holds only `[[picture]]` entries, each drawn by `scripts/knowledge_draw.py`
  from data alone (`python3 scripts/knowledge_draw.py folder knowledge-src/latches --check`). No Verilog,
  no `run-record.json`; `scripts/knowledge_record.py` is never run on it.
- A recorded run: Verilog files byte-identical to the page's snippets, `run.toml` with the inputs, the
  steps and the pictures, the run record `knowledge_record.py` writes, and the pictures drawn from it.

Either way every drawn file is pasted into the page byte for byte (tests/test_knowledge_lesson_anatomy.py
checks it).

This folder is a recorded run. The page shows no code (blueprint decision 7: no Verilog on this
course's pages); the files here are what its waveforms are drawn from.

- `d_latch.sv`: the D latch, written behaviourally (`always_latch`): while `en` is 1, `q` follows
  `d`; while `en` is 0, `q` holds. Zero delay.
- `d_latch_tb.sv`: the bench for the central picture and the worked example. It drives the blueprint's
  stimulus (EN high 0 to 10 ns, low 10 to 20 ns, high 20 to 30 ns; D rises at 3, falls at 7, rises at
  12, falls at 15, rises at 24 ns), checks `q` at eight points against values worked out by hand, prints
  PASS, and writes `latch.vcd`.
- `d_latch_pulse_tb.sv`: the bench for "Try it": D pulses high from 5 to 6 ns while EN is 1 and from 14
  to 15 ns while EN is 0. It prints PASS only when `q` rises at 5 ns, falls at 6 ns and does not move
  again, and writes `pulse.vcd`.
- `run.toml`: the inputs, the steps (a `verilator --lint-only -Wall` of the latch and of each bench, then
  `iverilog` and `vvp` for each bench) and the pictures.
- `run-record.json`: written by `scripts/knowledge_record.py`: tool versions, commands, exit codes,
  hashes and each step's output.
- `latch.vcd`, `pulse.vcd`: the kept outputs.
- `question-wave.svg`: EN and D from 0 to 14 ns, the predict question (Q is left out on purpose).
- `latch-wave.svg`, `latch-wave.html`: the whole first run (EN, D, Q) and its table, for the wave cursor.
- `pulse-wave.svg`, `pulse-wave.html`: the second run and its table, in "Try it".
- `dlatch-table.html`: the D latch as a gated S-R latch (S = EN AND D, R = EN AND NOT D, and Q), drawn by
  `truth-table --expect` for the page's gates player; no simulator needed.

Every bench uses `` `timescale 1ns / 1ns `` so the drawings' time labels read in ns. The record was made
with the OSS CAD Suite of 2026-09-28 that CI pins. Re-record with
`python3 scripts/knowledge_record.py --suite ~/oss-cad-suite knowledge-src/latches` (the script also finds
`~/oss-cad-suite` on its own), then `python3 scripts/knowledge_draw.py folder knowledge-src/latches`.
