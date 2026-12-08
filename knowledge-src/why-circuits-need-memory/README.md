# Why circuits need memory: sources and runs

Not deployed. What the pictures and code on /knowledge/why-circuits-need-memory/ are made from (council record 2026-12-07,
C10 and C17; `knowledge-src/README.md` has the commands). A lesson's folder is one of two kinds:

- Drawings only: `run.toml` holds only `[[picture]]` entries, each drawn by `scripts/knowledge_draw.py`
  from data alone (`python3 scripts/knowledge_draw.py folder knowledge-src/why-circuits-need-memory --check`). No Verilog,
  no `run-record.json`; `scripts/knowledge_record.py` is never run on it.
- A recorded run: Verilog files byte-identical to the page's snippets, `run.toml` with the inputs, the
  steps and the pictures, the run record `knowledge_record.py` writes, and the pictures drawn from it.

Either way every drawn file is pasted into the page byte for byte (tests/test_knowledge_lesson_anatomy.py
checks it).

This folder is drawings only: the blueprint row says "Recorded run: none", and the latch's states are
stored from the Python reference in `scripts/knowledge_draw.py`, never from a simulator, so
`knowledge_record.py` is never run on it.

- `sr_latch.toml`: the S-R latch as a netlist, two NOR gates with Q = NOR(R, Qn) and Qn = NOR(S, Q) (Qn
  is the page's Q'), and the five states a reader can reach by pressing S and R one at a time from
  S = R = 0, Q = 0. The `circuit` drawer steps every gate at once from each state and fails if the states
  it reaches differ from the ones listed.
- `run.toml`: the two pictures drawn from it.
- `sr-latch.svg`: the central picture, the two crossed NOR gates at their first state, for the page's
  gates player (`data-kit="gates"`).
- `sr-states.html`: the same netlist's state table, one row per reachable state with `data-from` (the
  rows one press away), which the gates player steps through; the page marks it as the answer of its
  predict stepper (`data-kit-answer="sr-steps"` on the `details` around it), never by editing the drawing.
