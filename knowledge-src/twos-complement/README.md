# Negative numbers: two's complement: sources and runs

Not deployed. What the pictures and code on /knowledge/twos-complement/ are made from (council record 2026-12-07,
C10 and C17; `knowledge-src/README.md` has the commands). A lesson's folder is one of two kinds:

- Drawings only: `run.toml` holds only `[[picture]]` entries, each drawn by `scripts/knowledge_draw.py`
  from data alone (`python3 scripts/knowledge_draw.py folder knowledge-src/twos-complement --check`). No Verilog,
  no `run-record.json`; `scripts/knowledge_record.py` is never run on it.
- A recorded run: Verilog files byte-identical to the page's snippets, `run.toml` with the inputs, the
  steps and the pictures, the run record `knowledge_record.py` writes, and the pictures drawn from it.

Either way every drawn file is pasted into the page byte for byte (tests/test_knowledge_lesson_anatomy.py
checks it).

Drawings only. `run.toml` lists four pictures, each pasted into the page byte for byte:

- `wheel.svg`: the central 4-bit number wheel (`wheel --width 4 --highlight 6`), every pattern with its
  unsigned and signed value and both wraps marked, 0110 marked as where 6 + 3 starts; no step, so the
  wheel stays in view during the predict moment.
- `sum.svg`: the sum row, drawn at the first number, 0110, with the top bit weighing -8
  (`bits --value 0b0110 --signed --readings unsigned,signed`), with the `data-kit-v` slots and `data-kit-read`
  line the kit's bit row (`data-kit="bits"`) writes into. It starts at 0110 so that nothing in view during
  the predict moment gives the signed result of 6 + 3; the reader sets it to the sum afterwards.
- `sum-states.html`: every pattern of 4 bits read unsigned and signed (`bit-states --width 4`, same
  readings): the stored states of the sum row, in a fold under it.
- `minus-two-minus-three.svg`: the wheel with one step, (-2) + (-3) (`--from -2 --add -3`), for stop 5:
  a carry out without overflow.

`bits`, `bit-states` and `wheel` take no `--expect`; the numbers on the page are recomputed by an
independent script recorded in the fact-check file (Runs).
