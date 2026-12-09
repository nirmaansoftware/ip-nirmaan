# Yield: why big chips fail more often: sources and runs

Not deployed. What the pictures and code on /knowledge/yield-and-die-size/ are made from (council record 2026-12-07,
C10 and C17; `knowledge-src/README.md` has the commands). A lesson's folder is one of two kinds:

- Drawings only: `run.toml` holds only `[[picture]]` entries, each drawn by `scripts/knowledge_draw.py`
  from data alone (`python3 scripts/knowledge_draw.py folder knowledge-src/yield-and-die-size --check`). No Verilog,
  no `run-record.json`; `scripts/knowledge_record.py` is never run on it.
- A recorded run: Verilog files byte-identical to the page's snippets, `run.toml` with the inputs, the
  steps and the pictures, the run record `knowledge_record.py` writes, and the pictures drawn from it.

Either way every drawn file is pasted into the page byte for byte (tests/test_knowledge_lesson_anatomy.py
checks it).

This folder is drawings only (blueprint row tcf-04: "Recorded run: none; points from the Python
reference"). No simulator can say anything about yield, so there is no Verilog.

- `cut-1x1.toml`, `cut-2x2.toml`: the course's teaching wafer (radius 5 units, a die corner at the
  centre, nine defects at the centres of tcf-03's nine failing dies), cut into dies of 1 x 1 and of 2 x 2.
  Two drawings, not one drawing with two states, so the page can hold the 2 x 2 cut back as the predict
  moment's answer: the wafer drawer has no `--answer` option, and a page never edits a drawing.
- `cut-1x1.svg`, `cut-2x2.svg`: the two cuts (`wafer`).
- `curve.svg`, `curve-table.html`: Y = e^(-AD) at D = 0.2 defects per cm², marked at 0.5, 1, 2 and
  4 cm² (`curve --model poisson-yield`); the table is Try it's stored values.

Teaching model, not real data: the defects were placed by hand, one unit is 1 cm on the page, and D = 0.2
per cm² is the blueprint's teaching value, not a real process.

## The recomputation

Every number on the page is worked out again by the script below, independently of the drawer: its own
whole-die test in integer arithmetic, its own defect count, and `math.exp`. It then reads the drawn files
and checks that the drawer stored the same counts and values. Run it from the repository root with
`python3 -I` (any Python 3; it imports only `math`, `re` and `pathlib`); it prints each result and
exits 0 only when every check holds. Its output is recorded in the fact-check file (Runs).

```python
import math, re
from pathlib import Path

HERE = Path("knowledge-src/yield-and-die-size")
R = 5
DEFECTS = [(3.5, -2.5), (3.5, -1.5), (3.5, -0.5), (3.5, 0.5), (3.5, 1.5),
           (-2.5, 2.5), (-0.5, -0.5), (1.5, 3.5), (-3.5, -0.5)]
bad = []


def check(name, got, want, tol=0.0):
    ok = abs(got - want) <= tol if tol else got == want
    print(("holds " if ok else "FAILS ") + name + ":", got)
    if not ok:
        bad.append(name)


def cut(s):
    """Whole s x s dies (all four corners inside the circle or on it), each with its defects."""
    dies = {}
    for i in range(-R, R):
        for j in range(-R, R):
            xs, ys = (i * s, i * s + s), (j * s, j * s + s)
            if all(x * x + y * y <= R * R for x in xs for y in ys):
                dies[(i, j)] = [d for d in DEFECTS if xs[0] <= d[0] < xs[1] and ys[0] <= d[1] < ys[1]]
    return dies


small, big = cut(1), cut(2)
n1, g1 = len(small), sum(1 for v in small.values() if not v)
n2, g2 = len(big), sum(1 for v in big.values() if not v)
check("1 x 1: whole dies", n1, 60)
check("1 x 1: dies with a defect", n1 - g1, 9)
check("1 x 1: good dies", g1, 51)
check("1 x 1: good share", round(100 * g1 / n1, 1), 85.0)
check("2 x 2: whole dies", n2, 12)
check("2 x 2: dies with a defect", n2 - g2, 5)
check("2 x 2: good dies", g2, 7)
check("2 x 2: good share", round(100 * g2 / n2, 1), 58.3)
check("2 x 2: 60 / 4 would be", 60 // 4, 15)
check("2 x 2: defects inside whole dies", sum(len(v) for v in big.values()), 7)
check("2 x 2: dies holding two defects", sum(1 for v in big.values() if len(v) == 2), 2)
check("2 x 2: good dies if those 7 defects sat in 7 different dies", n2 - 7, 5)
check("0.85^4", round(0.85 ** 4, 2), 0.52)
check("wafer D = 9 defects / 60 cm2", 9 / 60, 0.15)
check("e^(-0.15), 1 cm2 at D = 0.15", round(math.exp(-0.15), 2), 0.86)
check("e^(-0.6), 4 cm2 at D = 0.15", round(math.exp(-0.6), 2), 0.55)

# Worked example and Try it: teaching model D = 0.2 per cm2.
y = {a: math.exp(-a * 0.2) for a in (0.5, 1, 2, 4)}
for a, want in ((0.5, 0.905), (1, 0.819), (2, 0.670), (4, 0.449)):
    check(f"Y at A = {a} cm2, D = 0.2", round(y[a], 3), want)
check("average defects per die, A = 1 and 4", (round(1 * 0.2, 1), round(4 * 0.2, 1)), (0.2, 0.8))
check("0.819^4 equals e^(-0.8)", y[1] ** 4, y[4], 1e-12)
m = 0.2
check("Poisson at mean 0.2: P(0), P(1), P(2 or more)", (round(math.exp(-m), 3), round(m * math.exp(-m), 3),
      round(1 - math.exp(-m) - m * math.exp(-m), 3)), (0.819, 0.164, 0.018))
check("0.819 / 4", round(y[1] / 4, 3), 0.205)
for a in (0.5, 1, 2):
    check(f"doubling {a} cm2 squares the yield", y[a] ** 2, y[2 * a], 1e-12)

# Warm-up, Check yourself and Go deeper.
check("warm-up: 150 / 200", 100 * 150 / 200, 75.0)
check("Q1: e^(-2 x 0.5)", round(math.exp(-2 * 0.5), 3), 0.368)
check("Q1 wrong option: 1 - 2 x 0.5", 1 - 2 * 0.5, 0.0)
check("Q1 wrong option: e^(-0.5)", round(math.exp(-0.5), 3), 0.607)
check("Q2: 0.9^2", round(0.9 ** 2, 2), 0.81)
check("Q2 wrong option: 0.9 / 2", 0.9 / 2, 0.45)
spread = 10 - 4            # 4 defects in 4 different dies of 10
clustered = 10 - 1         # the same 4 defects in one die
check("Q3: 10 dies, 4 defects spread / clustered: good dies", (spread, clustered), (6, 9))
check("Q5: single stuck-at faults on 7 lines, two per line", 2 * 7, 14)
negbin = (1 + 4 * 0.2 / 2) ** -2
check("Go deeper: (1 + 0.8 / 2)^(-2)", round(negbin, 3), 0.510)
check("Go deeper: (1 - 0.8 / n)^n at n = 1e6 tends to e^(-0.8)", (1 - 0.8 / 1e6) ** 1e6, math.exp(-0.8), 1e-6)
check("Go deeper: alpha = 1e6 tends to e^(-0.8)", (1 + 0.8 / 1e6) ** -1e6, math.exp(-0.8), 1e-6)

# The drawn files store the same values.
svg1 = (HERE / "cut-1x1.svg").read_text(encoding="utf-8")
svg2 = (HERE / "cut-2x2.svg").read_text(encoding="utf-8")
check("cut-1x1.svg dies / failing", (svg1.count('class="kd-wf-die'), svg1.count('data-bin="fail"')), (60, 9))
check("cut-2x2.svg dies / failing", (svg2.count('class="kd-wf-die'), svg2.count('data-bin="fail"')), (12, 5))
check("cut-1x1.svg defect dots", svg1.count('class="kd-wf-defect"'), 9)
table = (HERE / "curve-table.html").read_text(encoding="utf-8")
for x, yv in re.findall(r'data-x="([\d.]+)" data-y="([\d.]+)"', table):
    check(f"curve-table.html at A = {x}", float(yv), math.exp(-float(x) * 0.2), 1e-11)

print("all hold" if not bad else f"{len(bad)} FAIL")
raise SystemExit(1 if bad else 0)
```
