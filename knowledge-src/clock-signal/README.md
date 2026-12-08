# The clock: sources and runs

Not deployed. What the pictures and code on /knowledge/clock-signal/ are made from (council record 2026-12-07,
C10 and C17; `knowledge-src/README.md` has the commands). A lesson's folder is one of two kinds:

- Drawings only: `run.toml` holds only `[[picture]]` entries, each drawn by `scripts/knowledge_draw.py`
  from data alone (`python3 scripts/knowledge_draw.py folder knowledge-src/clock-signal --check`). No Verilog,
  no `run-record.json`; `scripts/knowledge_record.py` is never run on it.
- A recorded run: Verilog files byte-identical to the page's snippets, `run.toml` with the inputs, the
  steps and the pictures, the run record `knowledge_record.py` writes, and the pictures drawn from it.

Either way every drawn file is pasted into the page byte for byte (tests/test_knowledge_lesson_anatomy.py
checks it).

This folder is a recorded run. The page shows no Verilog (blueprint decision 7), so the files here are the
run's sources, not page snippets:

- `clock_path.v`: flip-flop A, an inverter with a 4 ns delay, and flip-flop B, all on one clock; each
  flip-flop's output changes 1 ns after a rising edge. The delays are a teaching model, not a real process.
- `clock_path_tb.v`: the self-checking bench. A 100 MHz clock (10 ns period, rising at 10 ns and 20 ns,
  high for 6 ns of each 10: a 60% duty cycle); it prints every change, checks the values at 13, 14, 16, 20
  and 22 ns, and prints PASS only when all hold.
- `run.toml`: the Verilator lint, the Icarus Verilog compile and run, and the two pictures.
- `run-record.json`: written by `scripts/knowledge_record.py` (tool versions, commands, exit codes, hashes,
  the run's printed lines).
- `clock_path.vcd`: the kept output, with its `$date` emptied.
- `clock-wave.svg` and `clock-wave.html`: the central waveform and its table, from 8 ns to 25 ns with a
  step at every change, drawn by `knowledge_draw.py wave` from the VCD and pasted into the page.

Check: `python3 scripts/knowledge_record.py --verify knowledge-src/clock-signal` and
`python3 scripts/knowledge_draw.py folder knowledge-src/clock-signal --check`.
