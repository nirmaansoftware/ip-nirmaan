# Gates and truth tables: sources and runs

Not deployed. The small examples behind /knowledge/gates-and-truth-tables/: Verilog files byte-identical
to the page's snippets, `run.toml`, the run record and the pictures drawn from them
(council record 2026-12-07, C17; `knowledge-src/README.md` has the commands).

This lesson has no Verilog and no recorded run (the blueprint puts no code on Digital logic pages), so
there is no `run-record.json`. Its pictures are drawn by `scripts/knowledge_draw.py` from data alone:
`run.toml` lists one `[[picture]]` per drawing, and each file here is pasted into the page byte for
byte. The five gate symbols (`*-gate.svg`) and the truth tables (`*-table.html`) feed the page's gates
players. Each gate's symbol and table are drawn with `gate --expect`, and the two other tables (the
NAND-only table and the worked example) with `truth-table --expect`, so a column that disagrees with
the column written down by hand fails the command. `python3 scripts/knowledge_draw.py folder
knowledge-src/gates-and-truth-tables --check` fails when a file here differs from what the script
draws now.
