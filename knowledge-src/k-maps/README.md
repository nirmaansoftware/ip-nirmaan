# Simplifying with K-maps: sources and runs

Not deployed. What the pictures and code on /knowledge/k-maps/ are made from (council record 2026-12-07,
C10 and C17; `knowledge-src/README.md` has the commands). A lesson's folder is one of two kinds:

- Drawings only: `run.toml` holds only `[[picture]]` entries, each drawn by `scripts/knowledge_draw.py`
  from data alone (`python3 scripts/knowledge_draw.py folder knowledge-src/k-maps --check`). No Verilog,
  no `run-record.json`; `scripts/knowledge_record.py` is never run on it.
- A recorded run: Verilog files byte-identical to the page's snippets, `run.toml` with the inputs, the
  steps and the pictures, the run record `knowledge_record.py` writes, and the pictures drawn from it.

Either way every drawn file is pasted into the page byte for byte (tests/test_knowledge_lesson_anatomy.py
checks it).

Drawings only. `run.toml` lists seven pictures; every function is written as the OR of its minterms,
and `--expect` checks each column, so each map is drawn from the same truth table data as its table:

- `fold-table.svg`, `fold-map.svg`: the central picture, F = minterms 0, 2, 4 and 6, its truth table and
  its K-map with one group of four across the left and right edges (C'). Both carry `--steps`, so row k
  of the table and cell k of the map light together at step k, and the group at step 8; the map's group
  and sum line are the predict answer (`--answer 0`).
- `corners.svg`: stop 6, a 4-input map with its 1s in the four corners (B'D').
- `worked.svg`, `check.html`: the worked example, F = minterms 0, 2, 3 and 7 (A'C' + BC), and the
  table of the gates player that checks G = A'C' + BC against F in every row (`truth-table` with both
  columns held to 10110001 by `--expect`).
- `try.html`: Try it, the worked example with a third group (m2 with m3, A'B), in the map's table form
  (cells, each group's cells, the sum line), which is smaller than the drawing.

`kmap` refuses a group that is not a rectangle of 1, 2, 4, 8 or 16 neighbouring 1s (edges wrapping). The
fact-check file recomputes every map, group and term with an independent script (Runs).
