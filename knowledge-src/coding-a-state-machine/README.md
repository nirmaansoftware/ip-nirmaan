# Coding a state machine: sources and runs

Not deployed. What the pictures and code on /knowledge/coding-a-state-machine/ are made from (council record 2026-12-07,
C10 and C17; `knowledge-src/README.md` has the commands). A lesson's folder is one of two kinds:

- Drawings only: `run.toml` holds only `[[picture]]` entries, each drawn by `scripts/knowledge_draw.py`
  from data alone (`python3 scripts/knowledge_draw.py folder knowledge-src/coding-a-state-machine --check`). No Verilog,
  no `run-record.json`; `scripts/knowledge_record.py` is never run on it.
- A recorded run: Verilog files byte-identical to the page's snippets, `run.toml` with the inputs, the
  steps and the pictures, the run record `knowledge_record.py` writes, and the pictures drawn from it.

Either way every drawn file is pasted into the page byte for byte (tests/test_knowledge_lesson_anatomy.py
checks it).

This folder is a recorded run, plus the machine written as data:

- `crossing.sv`: the crossing controller, the page's only snippet, byte for byte (the page escapes `<` as
  `&lt;`). States GO, STOPPING, WALK, ENDING in a 2-bit enumerated type; an `always_ff` state register with
  an asynchronous active-low reset; an `always_comb` next-state block that starts with `next = state;`;
  `go` and `walk` decoded from the state.
- `crossing_tb.sv`: the self-checking bench of the page's waveform. Rising edges at 10, 20, 30 ns and on;
  `rst_n` low until 15 ns; `req` 1 from 22 to 32 ns; `tick` 1 from 42 to 52, 62 to 72 and 82 to 92 ns. It
  checks `state`, `next`, `go` and `walk` at 21, 23, 31, 41, 43, 51, 53, 61, 71, 81 and 91 ns and prints
  PASS only when all hold. No delays: a teaching model.
- `try_tb.sv`: the self-checking bench of Try it: the same clock and reset, inputs (`req`, `tick`) 10, 01,
  10, 11, 10, 01, 01, 10 set 2 ns after the edges at 10 to 80 ns; it checks the state, `go` and `walk` just
  after each edge from 20 to 90 ns.
- `crossing.toml`, `try.toml`: the machine as data for `knowledge_draw.py fsm`, which checks that every
  state has exactly one arrow for each input value. Their `sequence` is each bench's stimulus sampled at
  the rising edges at 20 to 90 ns (clocks 1 to 8); only Try it's player shows a sequence.
- `run.toml`: three Verilator lint steps (`-Wall`; the benches with `--timing`), the two Icarus Verilog
  compiles and runs, and the pictures.
- `run-record.json`: written by `scripts/knowledge_record.py`.
- `crossing.vcd`, `try.vcd`: the kept outputs, with their `$date` emptied.
- `crossing-diagram.svg`: the picture's state diagram.
- `crossing-wave.svg`, `crossing-wave.html`: the picture's waveform from 20 to 54 ns, a column at every change, and its
  table, with `next`, `state` and `go` marked as the predict answer (`--answer`).
- `try.svg`, `try.html`: Try it's state machine player and its table.

Check: `python3 scripts/knowledge_record.py --verify knowledge-src/coding-a-state-machine` and
`python3 scripts/knowledge_draw.py folder knowledge-src/coding-a-state-machine --check`.
