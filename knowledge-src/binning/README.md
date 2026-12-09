# Binning: hard bins, soft bins, speed bins: sources and runs

Not deployed. What the pictures and code on /knowledge/binning/ are made from (council record 2026-12-07,
C10 and C17; `knowledge-src/README.md` has the commands). A lesson's folder is one of two kinds:

- Drawings only: `run.toml` holds only `[[picture]]` entries, each drawn by `scripts/knowledge_draw.py`
  from data alone (`python3 scripts/knowledge_draw.py folder knowledge-src/binning --check`). No Verilog,
  no `run-record.json`; `scripts/knowledge_record.py` is never run on it.
- A recorded run: Verilog files byte-identical to the page's snippets, `run.toml` with the inputs, the
  steps and the pictures, the run record `knowledge_record.py` writes, and the pictures drawn from it.

Either way every drawn file is pasted into the page byte for byte (tests/test_knowledge_lesson_anatomy.py
checks it).

This folder is drawings only (blueprint row tcf-06: "Recorded run: none"). Files:

- `probe-bins.toml`: the teaching wafer of tcf-03 (radius 5, dies of 1 x 1, a die corner at the centre, 60
  whole dies) with the same nine failing dies, each given its soft bin by `assign`: 2 continuity, 3 leakage,
  4 function. Four bins, pass first. No hard bins in the drawing: the soft-to-hard map is the page's own
  table, the answer of the predict moment, so the legend does not give it away.
- `run.toml`: one picture, `probe-bins.svg`, drawn by `knowledge_draw.py wafer`.
- `probe-bins.svg`: the wafer map in the central picture.

The bin names, the two frequencies (2.0 GHz and 1.6 GHz), the 36 and 15 parts and the top speeds in Try it
are this lesson's teaching model, not real data and not a standard's bin scheme.

## The recomputation

Every count and share on the page (the 60 dies, 51 pass, the 2, 3 and 4 failures and their shares, 9
rejects and 15%, 36 fast and 15 slow with their shares, the Try it counts and the quiz numbers) is
recomputed here with its own loop and its own data, not with the drawer's code. It also reads the committed
drawing and the page and checks that they say the same. Run from the repository root with `python3 -I`
(any Python 3; it imports only `fractions`, `math`, `re` and `pathlib`). It exits 0 only when every check
holds, and prints what holds. Its output is recorded in the fact-check file.

```python
import math
import re
from fractions import Fraction as F
from pathlib import Path

R = 5
SOFT = {(-3, 2): "continuity", (1, 3): "continuity",
        (3, -3): "leakage", (3, -2): "leakage", (3, -1): "leakage",
        (3, 0): "function", (3, 1): "function", (-1, -1): "function", (-4, -1): "function"}
HARD = {"pass": "good", "continuity": "reject", "leakage": "reject", "function": "reject"}

def whole(i, j):  # die (i, j) has its lower-left corner at (i, j); whole when all four corners are in the circle
    return all(x * x + y * y <= R * R for x in (i, i + 1) for y in (j, j + 1))

dies = [(i, j) for i in range(-R, R) for j in range(-R, R) if whole(i, j)]
soft = {d: SOFT.get(d, "pass") for d in dies}
count = {b: sum(v == b for v in soft.values()) for b in HARD}
hard = {h: sum(count[b] for b in HARD if HARD[b] == h) for h in set(HARD.values())}
pct = lambda a, b: F(100 * a, b)
one = lambda q: round(float(q), 1)
checks = {
    "60 whole dies": len(dies) == 60,
    "the nine failing dies are all whole": set(SOFT) <= set(dies),
    "soft bins: pass 51, continuity 2, leakage 3, function 4": [count[b] for b in HARD] == [51, 2, 3, 4],
    "drawing shares: 85%, 3.3%, 5%, 6.7%": [one(pct(count[b], 60)) for b in HARD] == [85.0, 3.3, 5.0, 6.7],
    "hard bins: good 51, reject 2 + 3 + 4 = 9": hard == {"good": 51, "reject": 9},
    "9 / 60 = 15% rejected; 60 - 9 = 51, 85%, packed": pct(9, 60) == 15 and 60 - 9 == 51 and pct(51, 60) == 85,
}
FAST, SLOW = 36, 15  # final test: pass at 2.0 GHz; fail there, pass at 1.6 GHz (teaching model)
checks.update({
    "final test: 36 + 15 = 51, none rejected": FAST + SLOW == 51,
    "36 / 51 is about 71%; 15 / 51 is about 29%": round(pct(FAST, 51)) == 71 and round(pct(SLOW, 51)) == 29,
    "of 60: 36 is 60%, 15 is 25%, 9 is 15%; 51 sold": (pct(FAST, 60), pct(SLOW, 60), pct(9, 60)) == (60, 25, 15)
        and FAST + SLOW == 51,
})
TOP = {F(22, 10): 20, F(20, 10): 16, F(18, 10): 9, F(16, 10): 6}  # Try it: top speed (2.2 means 2.2 or more)
def bins(fast_at, slow_at=F(16, 10)):
    fast = sum(n for s, n in TOP.items() if s >= fast_at)
    slow = sum(n for s, n in TOP.items() if slow_at <= s < fast_at)
    return fast, slow
checks.update({
    "Try it: 20 + 16 + 9 + 6 = 51": sum(TOP.values()) == 51,
    "fast at 2.0 GHz: 20 + 16 = 36 fast, 9 + 6 = 15 slow": bins(F(2)) == (36, 15),
    "fast at 2.2 GHz: 20 fast, 16 + 9 + 6 = 31 slow": bins(F(22, 10)) == (20, 31),
    "Q3: 210 + 60 = 270 sold of 300; 30 rejected": 210 + 60 == 270 and 300 - 270 == 30,
    "Q5: twice the area, same density: e^(-2AD) < e^(-AD) (A = 1, D = 0.2 and 0.5)":
        all(math.exp(-2 * d) < math.exp(-d) for d in (0.2, 0.5)),
})
svg = Path("knowledge-src/binning/probe-bins.svg").read_text()
drawn = {tuple(map(int, d.split(","))): b for d, b in re.findall(r'data-die="(-?\d+,-?\d+)" data-bin="(\w+)"', svg)}
page = Path("site/knowledge/binning/index.html").read_text()
parts = re.findall(r'<td data-label="Parts">(\d+)</td>', page)
checks.update({
    "the drawing has the same 60 dies and soft bins": drawn == soft,
    "the page table's parts column reads 51, 2, 3, 4, 36, 15, 0": parts == ["51", "2", "3", "4", "36", "15", "0"],
})
for name, ok in checks.items():
    print("holds" if ok else "FAILS", name)
raise SystemExit(0 if all(checks.values()) else 1)
```
