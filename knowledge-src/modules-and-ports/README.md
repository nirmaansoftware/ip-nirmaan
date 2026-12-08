# Modules, ports and hierarchy: sources and runs

Not deployed. What the pictures and code on /knowledge/modules-and-ports/ are made from (council record 2026-12-07,
C10 and C17; `knowledge-src/README.md` has the commands). A lesson's folder is one of two kinds:

- Drawings only: `run.toml` holds only `[[picture]]` entries, each drawn by `scripts/knowledge_draw.py`
  from data alone (`python3 scripts/knowledge_draw.py folder knowledge-src/modules-and-ports --check`). No Verilog,
  no `run-record.json`; `scripts/knowledge_record.py` is never run on it.
- A recorded run: Verilog files byte-identical to the page's snippets, `run.toml` with the inputs, the
  steps and the pictures, the run record `knowledge_record.py` writes, and the pictures drawn from it.

Either way every drawn file is pasted into the page byte for byte (tests/test_knowledge_lesson_anatomy.py
checks it).

This folder is a recorded run (`run.toml`, `run-record.json`).

- `full_adder.sv`, `add4.sv`: the module and the 4-bit adder of four instances, on the page in stops 1 and 2.
- `add4_typo.sv`: add4 with fa2's carry in misspelled `cc2`, on the page in stop 6 ("Wrong on purpose").
- `add4_none.sv`: the same typo with `` `default_nettype none ``; not on the page, its error is. The
  last step lints it and fails on purpose, so recording exits 4 by design; `--verify` exits 0.
- `add4_tb.sv`: drives add4 and add4_typo with 0110 + 0111 and 0011 + 0101, prints both with add4's
  carries, checks add4 against a + b + cin in all 512 input rows, and prints PASS. Not on the page.
- `hier.txt`: kept output of the Yosys step (top module, submodules, gate cells per module).
- `add4.toml`: the netlist of the central picture; its two `[[row]]` entries are copied from the
  run's add4 lines (step 6). `add4-circuit.svg` and `.html` are drawn from it, `sum-bits.svg` and
  `sum-states.html` from data alone.
