# State machines: Moore and Mealy: sources and runs

Not deployed. What the pictures and code on /knowledge/moore-and-mealy/ are made from (council record 2026-12-07,
C10 and C17; `knowledge-src/README.md` has the commands). A lesson's folder is one of two kinds:

- Drawings only: `run.toml` holds only `[[picture]]` entries, each drawn by `scripts/knowledge_draw.py`
  from data alone (`python3 scripts/knowledge_draw.py folder knowledge-src/moore-and-mealy --check`). No Verilog,
  no `run-record.json`; `scripts/knowledge_record.py` is never run on it.
- A recorded run: Verilog files byte-identical to the page's snippets, `run.toml` with the inputs, the
  steps and the pictures, the run record `knowledge_record.py` writes, and the pictures drawn from it.

Either way every drawn file is pasted into the page byte for byte (tests/test_knowledge_lesson_anatomy.py
checks it).

This folder is a recorded run, plus two state diagrams drawn from data. The page shows no Verilog (blueprint
decision 7), so the Verilog files here are the run's sources, not page snippets:

- `mealy_detector.sv`: the Mealy detector, a 1-bit state register (S0 = 0, S1 = 1) and y = state AND x.
- `moore_detector.sv`: the Moore detector, a 2-bit state register (A = 00, B = 01, C = 10), its next-state
  logic, and y = 1 in C only.
- `detectors_tb.sv`: the self-checking bench. Both detectors on one clock (rising at 10, 20, ..., 70 ns) and
  one input x, driven 0, 1, 1, 1, 0, 1, 1, 0 in cycles 0 to 7 and changed only at the rising edges. It checks
  every state and output in the middle of every cycle and prints PASS only when all hold. No delays: a
  teaching model.
- `moore.toml`, `mealy.toml`: the two machines as data for `knowledge_draw.py fsm`, which checks that every
  state has exactly one arrow for each input value. Their `sequence` is Try it's inputs, 1, 0, 1, 1, 1, 0, 0, 1.
- `run.toml`: the Verilator lint, the Icarus Verilog compile and run, and the pictures.
- `run-record.json`: written by `scripts/knowledge_record.py` (tool versions, commands, exit codes, hashes,
  the run's printed lines).
- `detectors.vcd`: the kept output, with its `$date` emptied.
- `moore-diagram.svg`, `mealy-diagram.svg`: the picture's two state diagrams.
- `detectors-wave.svg`, `detectors-wave.html`: the picture's waveform and its table, one column per clock
  cycle (`--clock`), with both machines' states and outputs marked as the predict answer (`--answer`).
- `mealy-try.svg`, `mealy-try.html`: Try it's state machine player for the Mealy detector, over Try it's inputs.

Check: `python3 scripts/knowledge_record.py --verify knowledge-src/moore-and-mealy` and
`python3 scripts/knowledge_draw.py folder knowledge-src/moore-and-mealy --check`.
