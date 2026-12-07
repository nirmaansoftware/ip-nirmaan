# Bits, binary and hex: sources and runs

Not deployed. What the pictures and code on /knowledge/bits-binary-and-hex/ are made from (council record 2026-12-07,
C10 and C17; `knowledge-src/README.md` has the commands). A lesson's folder is one of two kinds:

- Drawings only: `run.toml` holds only `[[picture]]` entries, each drawn by `scripts/knowledge_draw.py`
  from data alone (`python3 scripts/knowledge_draw.py folder knowledge-src/bits-binary-and-hex --check`). No Verilog,
  no `run-record.json`; `scripts/knowledge_record.py` is never run on it.
- A recorded run: Verilog files byte-identical to the page's snippets, `run.toml` with the inputs, the
  steps and the pictures, the run record `knowledge_record.py` writes, and the pictures drawn from it.

Either way every drawn file is pasted into the page byte for byte (tests/test_knowledge_lesson_anatomy.py
checks it).

Drawings only. `run.toml` lists three pictures, each drawn with `--readings unsigned,hex` (no signed reading
before the two's complement lesson) and pasted into the page byte for byte:

- `register.svg`: the 8-bit register of the central picture, starting at 1011 0110 (`bits`), with the
  `data-kit-v` slots and the `data-kit-read` line the kit's bit register (`data-kit="bits"`) writes into; its
  reading line is marked as the answer of the predict stepper `read-b6` (`--answer read --answer-for read-b6`).
- `register-states.html`: every pattern of 8 bits with its readings (`bit-states --width 8`, 256 rows,
  about 16 KB): the stored states of that register, in a fold under the picture.
- `nibble-states.html`: every pattern of 4 bits with its hex digit (`bit-states --width 4`), in stop 4.

`bits` and `bit-states` take no `--expect`; the worked numbers on the page are recomputed by an
independent script recorded in the fact-check file (Runs).
