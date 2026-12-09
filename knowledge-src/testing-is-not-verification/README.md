# Built right, or designed right? Testing is not verification: sources and runs

Not deployed. What the pictures on /knowledge/testing-is-not-verification/ are made from (council record
2026-12-07, C10 and C17; `knowledge-src/README.md` has the commands). A lesson's folder is one of two kinds:

- Drawings only: `run.toml` holds only `[[picture]]` entries, each drawn by `scripts/knowledge_draw.py`
  from data alone (`python3 scripts/knowledge_draw.py folder knowledge-src/testing-is-not-verification --check`). No Verilog,
  no `run-record.json`; `scripts/knowledge_record.py` is never run on it.
- A recorded run: Verilog files byte-identical to the page's snippets, `run.toml` with the inputs, the
  steps and the pictures, the run record `knowledge_record.py` writes, and the pictures drawn from it.

Either way every drawn file is pasted into the page byte for byte (tests/test_knowledge_lesson_anatomy.py
checks it).

This folder is drawings only (blueprint tcf-01: "Recorded run: none"):

- `four-columns.svg`: the central picture, `truth-table` with four `--out` columns (asked = A AND B,
  design = A OR B, copy1 = A OR B, copy2 = B) and `--steps`, so row k is the stepper's part at step k.
- `try-gate.svg`: the Try it player's symbol, `gate --type or`, the design; its slots show the row in use.
- `try-table.html`: the Try it player's stored rows, `truth-table --format html` with design, copy2 and
  moved (the break moved to B, so the chip gives A).

Every column carries `--expect`, so the drawer fails on any row that disagrees with the hand-written column.

## The recomputation

Independent of the drawer: the columns are worked out again from Python's own operators, compared with the
`data-out` of every drawn row, and the page's arithmetic is redone. Run from the repository root:

```
python3 - <<'PY'
import re
k = "knowledge-src/testing-is-not-verification/"
rows = [(a, b) for a in (0, 1) for b in (0, 1)]
cols = {
    "four-columns.svg": [lambda a, b: a and b, lambda a, b: a or b, lambda a, b: a or b, lambda a, b: b],
    "try-table.html": [lambda a, b: a or b, lambda a, b: b, lambda a, b: a],
}
for name, fs in cols.items():
    drawn = re.findall(r'data-in="(\d\d)" data-out="(\d+)"', open(k + name).read())
    want = [(f"{a}{b}", "".join(str(int(bool(f(a, b)))) for f in fs)) for a, b in rows]
    assert drawn == want, (name, drawn, want)
diff = lambda x, y: [f"{a}{b}" for a, b in rows if bool(x(a, b)) != bool(y(a, b))]
assert diff(lambda a, b: a and b, lambda a, b: a or b) == ["01", "10"]  # verification flags
assert diff(lambda a, b: a or b, lambda a, b: a or b) == []            # copy1 passes all four
assert diff(lambda a, b: a or b, lambda a, b: b) == ["10"]             # copy2 fails row 10
assert diff(lambda a, b: a or b, lambda a, b: a) == ["01"]             # Try it: moved fails row 01
assert diff(lambda a, b: a and b, lambda a, b: a) == ["10"]            # Check yourself Q2
assert 10_000 * 0.5 == 5_000 and round(5_000 / 60, 1) == 83.3          # worked example
assert 2_000 * 3 == 6_000 and 6_000 / 60 == 100                         # Check yourself Q3
print("all hold")
PY
```
