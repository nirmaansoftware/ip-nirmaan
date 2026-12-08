# Boolean algebra and De Morgan's laws: sources and runs

Not deployed. What the pictures and code on /knowledge/boolean-algebra/ are made from (council record 2026-12-07,
C10 and C17; `knowledge-src/README.md` has the commands). A lesson's folder is one of two kinds:

- Drawings only: `run.toml` holds only `[[picture]]` entries, each drawn by `scripts/knowledge_draw.py`
  from data alone (`python3 scripts/knowledge_draw.py folder knowledge-src/boolean-algebra --check`). No Verilog,
  no `run-record.json`; `scripts/knowledge_record.py` is never run on it.
- A recorded run: Verilog files byte-identical to the page's snippets, `run.toml` with the inputs, the
  steps and the pictures, the run record `knowledge_record.py` writes, and the pictures drawn from it.

Either way every drawn file is pasted into the page byte for byte (tests/test_knowledge_lesson_anatomy.py
checks it).

This folder is drawings only: the blueprint puts no code on Digital logic pages, so there is no Verilog and
no `run-record.json`. `demorgan.toml` is the netlist of the central picture (X = NOT(A.B) as a NAND gate,
Y = A' + B' and Z = A'.B' from two inverters), with its `expect` columns, so a wrong column fails the drawer.
`demorgan-circuit.svg` and `demorgan-table.html` are its picture and its table of rows, which feed the page's
gates player. The other six files are truth tables drawn with `truth-table --expect`: `identities-one.html`
(eight one-variable identities), `identities-two.html` (A + AB = A and A + A'B = A + B), `laws-table.html`
(De Morgan's two laws), `sop-table.html` (the sum of products of stop 6), `example-table.html` and
`example-demorgan.html` (the worked example). Each identity is drawn with both of its sides expected to give
the same column, written down by hand.
