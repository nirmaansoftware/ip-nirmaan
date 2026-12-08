# Comparators and a tiny ALU: sources and runs

Not deployed. What the pictures and code on /knowledge/comparators-and-alu/ are made from (council record 2026-12-07,
C10 and C17; `knowledge-src/README.md` has the commands). A lesson's folder is one of two kinds:

- Drawings only: `run.toml` holds only `[[picture]]` entries, each drawn by `scripts/knowledge_draw.py`
  from data alone (`python3 scripts/knowledge_draw.py folder knowledge-src/comparators-and-alu --check`). No Verilog,
  no `run-record.json`; `scripts/knowledge_record.py` is never run on it.
- A recorded run: Verilog files byte-identical to the page's snippets, `run.toml` with the inputs, the
  steps and the pictures, the run record `knowledge_record.py` writes, and the pictures drawn from it.

Either way every drawn file is pasted into the page byte for byte (tests/test_knowledge_lesson_anatomy.py
checks it).

Drawings only (no recorded run, no Verilog). `run.toml` lists eight pictures:

- `a-row.svg`, `b-row.svg`: A = 1000 and B = 0111 as bit rows, read unsigned and signed (the central picture).
- `alu-table.html`: the tiny ALU's result for A = 1000, B = 0111 and each op code, drawn by `truth-table` as each
  result bit's 4-to-1 multiplexer equation over op1 and op0 (the 4-bit ALU has 10 inputs, over the circuit
  drawer's 6).
- `equal2.toml`, `equal2.svg`: a 2-bit equality comparator (stop 1), drawing only.
- `top.toml`, `top.svg`, `flags-table.html`: the top column of the subtractor A + B' + 1 and its flags N, C, V
  and LT = N XOR V (stop 4), the drawing and its table of all 8 rows.
- `reg.svg`, `reg-states.html`: the Try it bit row (`data-kit="bits"`) and its 16 stored patterns.

Every column is checked by `--expect` or the netlist's `expect`, and recomputed independently in
`docs/knowledge-factcheck/comparators-and-alu.md` (Runs).
