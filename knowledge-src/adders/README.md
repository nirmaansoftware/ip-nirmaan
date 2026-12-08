# Adders: half, full and ripple carry: sources and runs

Not deployed. What the pictures and code on /knowledge/adders/ are made from (council record 2026-12-07,
C10 and C17; `knowledge-src/README.md` has the commands). A lesson's folder is one of two kinds:

- Drawings only: `run.toml` holds only `[[picture]]` entries, each drawn by `scripts/knowledge_draw.py`
  from data alone (`python3 scripts/knowledge_draw.py folder knowledge-src/adders --check`). No Verilog,
  no `run-record.json`; `scripts/knowledge_record.py` is never run on it.
- A recorded run: Verilog files byte-identical to the page's snippets, `run.toml` with the inputs, the
  steps and the pictures, the run record `knowledge_record.py` writes, and the pictures drawn from it.

Either way every drawn file is pasted into the page byte for byte (tests/test_knowledge_lesson_anatomy.py
checks it).

Drawings only. `run.toml` lists ten pictures, every reading unsigned:

- `sum-1.svg` to `sum-4.svg`: the central picture's stored states, the sum of 0111 + 0001 after each step
  of the teaching model (one time unit per stage, every carry starting at 0): 0110, 0100, 0000, 1000
  (`bits`).
- `half-adder-table.html`: the half adder's truth table (`truth-table`, with `--expect`), in stop 2.
- `full_adder.toml`, `full-adder.svg`, `full-adder.html`: the full adder from two half adders and an OR,
  and its eight rows with every net, for the gates player in stop 3 (`circuit`; the netlist's `expect`
  checks s and cout).
- `rca2.toml`, `chain-2bit.svg`: two full adders in a chain, in stop 4 (`circuit`, drawing only; the
  netlist's `expect` checks s1, s0 and c2 over all 32 rows). The circuit drawer takes at most 6 inputs and
  12 gates, so the 4-bit chain (9 inputs, 20 gates) cannot be drawn; the page says it repeats the pattern.
- `sum-register.svg`, `sum-register-states.html`: the 4-bit bit row of the worked example and every
  pattern of 4 bits, for the kit's bit register (`bits`, `bit-states`).

`bits` and `bit-states` take no `--expect`; the stored sums and the worked numbers on the page are
recomputed by an independent script recorded in the fact-check file (Runs).
