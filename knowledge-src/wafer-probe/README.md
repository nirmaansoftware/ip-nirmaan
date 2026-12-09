# Wafer probe and the wafer map: sources and runs

Not deployed. What the pictures and code on /knowledge/wafer-probe/ are made from (council record 2026-12-07,
C10 and C17; `knowledge-src/README.md` has the commands). A lesson's folder is one of two kinds:

- Drawings only: `run.toml` holds only `[[picture]]` entries, each drawn by `scripts/knowledge_draw.py`
  from data alone (`python3 scripts/knowledge_draw.py folder knowledge-src/wafer-probe --check`). No Verilog,
  no `run-record.json`; `scripts/knowledge_record.py` is never run on it.
- A recorded run: Verilog files byte-identical to the page's snippets, `run.toml` with the inputs, the
  steps and the pictures, the run record `knowledge_record.py` writes, and the pictures drawn from it.

Either way every drawn file is pasted into the page byte for byte (tests/test_knowledge_lesson_anatomy.py
checks it).

This folder is drawings only (blueprint row tcf-03: "Recorded run: none"). Files:

- `probe-map.toml`: the teaching wafer (radius 5, dies of 1 x 1, a die corner at the centre) with its nine
  failing dies given by `assign`, two bins, pass and fail. No defect points: probe sees only pass or fail.
  The nine dies are the ones whose centres hold the defects of `_example/teaching-wafer.toml` (tcf-04).
- `run.toml`: one picture, `probe-map.svg`, drawn by `knowledge_draw.py wafer`.
- `probe-map.svg`: the wafer map in the central picture.

Teaching model, not real data.

## The recomputation

Every count and share on the page (the 60 dies, 51 pass, 9 fail, 85% and 15%, the right-hand column's 5 of
6 against 4 of 54 in Try it, and the quiz numbers) is recomputed here with its own loop, not with the
drawer's code. Run with `python3 -I` (any Python 3; it imports only `fractions`). It exits 0 only when every
check holds, and prints what holds. Its output is recorded in the fact-check file.

```python
from fractions import Fraction as F

R = 5
FAIL = {(3, -3), (3, -2), (3, -1), (3, 0), (3, 1), (-3, 2), (-1, -1), (1, 3), (-4, -1)}

def whole(i, j):  # die (i, j) has its lower-left corner at (i, j); whole when all four corners are in the circle
    return all(x * x + y * y <= R * R for x in (i, i + 1) for y in (j, j + 1))

dies = [(i, j) for i in range(-R, R) for j in range(-R, R) if whole(i, j)]
fails = [d for d in dies if d in FAIL]
passes = len(dies) - len(fails)
pct = lambda a, b: F(100 * a, b)
checks = {
    "60 whole dies": len(dies) == 60,
    "all nine failing dies are whole": len(fails) == 9 and FAIL <= set(dies),
    "51 pass": passes == 51,
    "probe yield 51 / 60 = 85%": pct(passes, len(dies)) == 85,
    "failing share 9 / 60 = 15%": pct(len(fails), len(dies)) == 15,
}
col = [d for d in dies if d[0] == max(i for i, _ in dies)]  # the right-hand column
rest = [d for d in dies if d not in col]
col_f, rest_f = sum(d in FAIL for d in col), sum(d in FAIL for d in rest)
checks.update({
    "right-hand column is x = 3 to 4 with 6 dies": len(col) == 6 and col[0][0] == 3,
    "5 of the 6 failed, about 83%": col_f == 5 and round(pct(col_f, 6)) == 83,
    "rest: 4 of 54 failed, about 7%": len(rest) == 54 and rest_f == 4 and round(pct(rest_f, 54)) == 7,
    "column fails more than ten times as often": F(col_f, 6) / F(rest_f, 54) > 10,
    "Q1: 96 / 120 = 80%; 120 - 96 = 24 is 20%": pct(96, 120) == 80 and pct(120 - 96, 120) == 20,
})
for name, ok in checks.items():
    print("holds" if ok else "FAILS", name)
print("ratio column / rest =", float(F(col_f, 6) / F(rest_f, 54)), "; shares", float(pct(col_f, 6)), float(pct(rest_f, 54)))
raise SystemExit(0 if all(checks.values()) else 1)
```
