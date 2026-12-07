# Multiplexers, decoders and encoders: sources and runs

Not deployed. What the pictures and code on /knowledge/multiplexers-and-decoders/ are made from (council record 2026-12-07,
C10 and C17; `knowledge-src/README.md` has the commands). A lesson's folder is one of two kinds:

- Drawings only: `run.toml` holds only `[[picture]]` entries, each drawn by `scripts/knowledge_draw.py`
  from data alone (`python3 scripts/knowledge_draw.py folder knowledge-src/multiplexers-and-decoders --check`). No Verilog,
  no `run-record.json`; `scripts/knowledge_record.py` is never run on it.
- A recorded run: Verilog files byte-identical to the page's snippets, `run.toml` with the inputs, the
  steps and the pictures, the run record `knowledge_record.py` writes, and the pictures drawn from it.

Either way every drawn file is pasted into the page byte for byte (tests/test_knowledge_lesson_anatomy.py
checks it).

This folder is drawings only: no Verilog and no run record (the blueprint row asks for none).

- `select.toml`: the select half of a 4-to-1 multiplexer, which is also a 2-to-4 decoder (S1, S0 to E0
  to E3), with `expect`; drawn as `select-circuit.svg` and `select-circuit.html`, the central picture's
  gates player and its 4 stored rows.
- `mux2.toml`: a 2-to-1 multiplexer, with `expect`; drawn as `mux2-circuit.svg` and `mux2-circuit.html`,
  the gates player of stop 2 and its 8 rows.
- `select-code.svg` and `select-states.html`: the four select lines of a 16-to-1 multiplexer as a bit
  register (stop 1), read unsigned only.
- `encoder-table.html`: a plain 4-to-2 encoder beside a priority encoder, every row, with `--expect`.
- `xor-lut.html`: a 4-to-1 multiplexer with data inputs 0, 1, 1, 0 beside A XOR B, with `--expect`.
- `run.toml`: the commands that draw all of the above.
