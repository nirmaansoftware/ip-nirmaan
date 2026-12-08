# Delay and glitches: sources and runs

Not deployed. What the pictures and code on /knowledge/delay-and-glitches/ are made from (council record 2026-12-07,
C10 and C17; `knowledge-src/README.md` has the commands). A lesson's folder is one of two kinds:

- Drawings only: `run.toml` holds only `[[picture]]` entries, each drawn by `scripts/knowledge_draw.py`
  from data alone (`python3 scripts/knowledge_draw.py folder knowledge-src/delay-and-glitches --check`). No Verilog,
  no `run-record.json`; `scripts/knowledge_record.py` is never run on it.
- A recorded run: Verilog files byte-identical to the page's snippets, `run.toml` with the inputs, the
  steps and the pictures, the run record `knowledge_record.py` writes, and the pictures drawn from it.

Either way every drawn file is pasted into the page byte for byte (tests/test_knowledge_lesson_anatomy.py
checks it).

This folder is a recorded run (no Verilog appears on the page; blueprint decision 7):

- `glitch_pair.v`: the circuit, from gate primitives that each take 1 ns (a teaching model, not a real
  process): F = AB + A'C, and G = AB + A'C + BC on the same gates, with the consensus term BC.
- `glitch_tb.v`: the self-checking bench. B and C stay 1; A falls at 10 ns and rises at 20 ns. It prints
  every change, checks the times the page quotes (A' and AB at 11 and 21 ns, A'C at 12 and 22 ns, F 0
  from 12 to 13 ns only, G never changing after the start-up, BC at 1 at the end) and prints PASS.
- `run.toml`: the steps (Verilator lint, Icarus Verilog compile and run) and the pictures;
  `run-record.json`: the record `scripts/knowledge_record.py` wrote with the pinned OSS CAD Suite;
  `glitch.vcd`: the kept output.
- `circuit.toml`: the same gates as a netlist for the `circuit` drawer, which evaluates all eight rows
  and checks F and G against the expected column.
- Drawn files, pasted into the page byte for byte: `glitch-wave.svg` and `.html` (the central picture,
  F marked as the predict answer), `consensus-wave.svg` and `.html` (Try it, read at G),
  `circuit.svg` and `.html` (stop 1's gates player).
