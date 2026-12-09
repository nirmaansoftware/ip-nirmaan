# Combinational logic and the accidental latch: sources and runs

Not deployed. What the pictures and code on /knowledge/accidental-latch/ are made from (council record 2026-12-07,
C10 and C17; `knowledge-src/README.md` has the commands). A lesson's folder is one of two kinds:

- Drawings only: `run.toml` holds only `[[picture]]` entries, each drawn by `scripts/knowledge_draw.py`
  from data alone (`python3 scripts/knowledge_draw.py folder knowledge-src/accidental-latch --check`). No Verilog,
  no `run-record.json`; `scripts/knowledge_record.py` is never run on it.
- A recorded run: Verilog files byte-identical to the page's snippets, `run.toml` with the inputs, the
  steps and the pictures, the run record `knowledge_record.py` writes, and the pictures drawn from it.

Either way every drawn file is pasted into the page byte for byte (tests/test_knowledge_lesson_anatomy.py
checks it).

This folder is a recorded run (`run.toml`, `run-record.json`):

- `unit_latch.sv`: the small logic unit with no case item for op = 11; on the page, "Wrong on purpose".
- `unit_fixed.sv`: the same unit with a default assignment first and an empty `default` item; on the
  page, lint clean.
- `en_latch.sv`: an `if` with no `else`, the smallest latch; on the page, "Wrong on purpose".
- `unit_first.sv`, `unit_empty.sv`: not on the page. Each has one of unit_fixed's two changes: only the
  default assignment (Check yourself 4), only the empty `default` item (stop 6).
- `unit_tb.sv`: the self-checking bench; it drives every unit and prints PASS.
- `unit.vcd`: the kept output; `unit-wave.svg` and `unit-wave.html`: the central picture and its table,
  drawn from it by `knowledge_draw.py wave`.

The last step of the run fails on purpose (Yosys stops on the latch in unit_latch's `always_comb`
block), so recording exits 4; `knowledge_record.py --verify` still compares every step.
