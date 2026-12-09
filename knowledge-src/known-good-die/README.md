# Known good die: testing chiplets before stacking: sources and runs

Not deployed. What the pictures and code on /knowledge/known-good-die/ are made from (council record 2026-12-07,
C10 and C17; `knowledge-src/README.md` has the commands). A lesson's folder is one of two kinds:

- Drawings only: `run.toml` holds only `[[picture]]` entries, each drawn by `scripts/knowledge_draw.py`
  from data alone (`python3 scripts/knowledge_draw.py folder knowledge-src/known-good-die --check`). No Verilog,
  no `run-record.json`; `scripts/knowledge_record.py` is never run on it.
- A recorded run: Verilog files byte-identical to the page's snippets, `run.toml` with the inputs, the
  steps and the pictures, the run record `knowledge_record.py` writes, and the pictures drawn from it.

Either way every drawn file is pasted into the page byte for byte (tests/test_knowledge_lesson_anatomy.py
checks it).

This folder is drawings only (blueprint row tcf-08: "Recorded run: none"). No simulator can say anything
about stack yield, so there is no Verilog.

- `picks.toml`: the course's teaching wafer (radius 5 units, 1 x 1 dies, a die corner at the centre, nine
  defects at the centres of tcf-03's nine failing dies), drawn twice. State 0 (step 1): nothing probed yet,
  four dies in a row picked for a stack, `0,1` to `3,1`; die `3,1` holds the defect at (3.5, 1.5). State 1
  (step 3): every die probed, four passing dies picked, `0,2` to `3,2`.
- `picks.svg`: the two maps (`wafer`).
- `curve.svg`: stack yield y^n for n = 1 to 8 at the blueprint's teaching values
  y = 0.9 (untested dies) and y = 0.99 (known good dies), marked at 2, 4 and 8 dies (`curve --model
  stack-yield`). The curve is the predict moment's answer: the page wraps it in `<div data-kit-answer>`.
  Its six marked values are also Try it's values. No `--format html` table: the page's 45,000-byte budget
  does not hold it beside two wafer maps, and the curve's text alternative lists the same six values.

Teaching model, not real data: the defects were placed by hand, and 0.9 and 0.99 are the blueprint's
teaching values, not any real product's or process's.

## The recomputation

Every number on the page is worked out again by the script below, independently of the drawer: its own
whole-die test in integer arithmetic, its own defect count, the products by plain multiplication and
exactly in fractions, and the expected counts of the worked example both from the formula and by summing
over every way a stack can turn out (binomial counts), at the places the page shows them. It then reads the drawn files and checks that the
drawer stored the same dies, marks and values. Run it from the repository root with `python3 -I` (any
Python 3; it imports only `math`, `re`, `fractions` and `pathlib`); it prints each result and exits 0
only when every check holds. Its output is recorded in the fact-check file (Runs).

```python
import math, re
from fractions import Fraction as F
from pathlib import Path

HERE = Path("knowledge-src/known-good-die")
R = 5
DEFECTS = [(3.5, -2.5), (3.5, -1.5), (3.5, -0.5), (3.5, 0.5), (3.5, 1.5),
           (-2.5, 2.5), (-0.5, -0.5), (1.5, 3.5), (-3.5, -0.5)]
bad = []


def check(name, got, want, tol=0.0):
    ok = abs(got - want) <= tol if tol else got == want
    print(("holds " if ok else "FAILS ") + name + ":", got)
    if not ok:
        bad.append(name)


# The teaching wafer: whole 1 x 1 dies (all four corners inside the circle or on it) and their defects.
dies = {}
for i in range(-R, R):
    for j in range(-R, R):
        if all(x * x + y * y <= R * R for x in (i, i + 1) for y in (j, j + 1)):
            dies[(i, j)] = sum(1 for dx, dy in DEFECTS if i <= dx < i + 1 and j <= dy < j + 1)
failing = {d for d, k in dies.items() if k}
check("wafer: whole dies", len(dies), 60)
check("wafer: dies holding a defect", len(failing), 9)
check("wafer: good dies and share", (len(dies) - len(failing), round(100 * (len(dies) - len(failing)) / len(dies))), (51, 85))
untested = [(0, 1), (1, 1), (2, 1), (3, 1)]
tested = [(0, 2), (1, 2), (2, 2), (3, 2)]
check("step 1: picked untested dies are whole dies", all(d in dies for d in untested), True)
check("step 1: the bad one is the rightmost, 3,1", [d for d in untested if d in failing], [(3, 1)])
check("step 1: good dies thrown away with it", sum(1 for d in untested if d not in failing), 3)
check("step 3: picked known good dies all pass", all(d in dies and d not in failing for d in tested), True)

# Stack yield y^n, by repeated multiplication and exactly.
def stack(y, n):
    p = 1.0
    for _ in range(n):
        p *= y
    return p

check("predict: 0.9^4", round(stack(0.9, 4), 3), 0.656)
check("predict: 0.9^4 exactly", F(9, 10) ** 4, F(6561, 10000))
check("predict: less than 70%", stack(0.9, 4) < 0.7, True)
check("stop 2: 0.9 x 0.8", round(0.9 * 0.8, 2), 0.72)
for y, n, want in ((0.9, 2, 0.81), (0.9, 4, 0.656), (0.9, 8, 0.430),
                   (0.99, 2, 0.980), (0.99, 4, 0.961), (0.99, 8, 0.923)):
    check(f"curve: {y}^{n}", round(stack(y, n), 3), want)
check("Try it: 8 untested dies, good less than half the time", stack(0.9, 8) < 0.5, True)
check("Try it: 8 known good dies, as a percentage", round(100 * stack(0.99, 8)), 92)

# Worked example: 100 stacks of 4. Expected counts by formula, then by summing the binomial cases.
def example(y, n=4, stacks=100):
    good_stacks = stacks * y ** n
    good_dies = stacks * n * y
    lost = good_dies - good_stacks * n
    by_cases = stacks * sum(math.comb(n, k) * y ** k * (1 - y) ** (n - k) * k for k in range(n))
    return good_stacks, stacks - good_stacks, good_dies, good_stacks * n, lost, by_cases

g, f, gd, ins, lost, cases = example(0.9)
check("example 0.9: good stacks, failing", (round(g, 2), round(f, 2)), (65.61, 34.39))
check("example 0.9: good dies, in good stacks, lost", (round(gd), round(ins, 2), round(lost, 2)), (360, 262.44, 97.56))
check("example 0.9: lost, summed over cases", cases, lost, 1e-9)
g, f, gd, ins, lost, cases = example(0.99)
check("example 0.99: 0.99^4 to four places, good stacks, failing", (round(0.99 ** 4, 4), round(g, 2), round(f, 2)), (0.9606, 96.06, 3.94))
check("example 0.99: good dies, in good stacks (96.06 x 4), lost", (round(gd), round(ins, 2), round(96.06 * 4, 2), round(lost, 2)), (396, 384.24, 384.24, 11.76))
check("example 0.99: lost, summed over cases", cases, lost, 1e-9)
check("stop 3: 1 - 0.9^4 as a percentage", round(100 * (1 - 0.9 ** 4)), 34)
check("stop 5: 1 in 100 passing dies bad, as per million", 1_000_000 // 100, 10_000)

# Warm-up, Check yourself and the course check's tcf-08 question.
check("warm-up: 0.8^3", round(0.8 ** 3, 3), 0.512)
check("Q1: 0.92^3", round(0.92 ** 3, 3), 0.779)
check("Q1 wrong option: 1 - 3 x 0.08", round(1 - 3 * 0.08, 2), 0.76)
g, f, gd, ins, lost, cases = example(0.9, n=2)
check("Q2: 100 stacks of 2 at 0.9: good dies, in good stacks, lost", (round(gd), round(ins), round(lost)), (180, 162, 18))
check("Q2 wrong options: failing stacks, bad dies", (round(f), round(200 - gd)), (19, 20))
check("course check Q10 (not on this page): 0.95^8, 0.995^8", (round(0.95 ** 8, 3), round(0.995 ** 8, 3)), (0.663, 0.961))
check("course check Q10 exactly", (F(95, 100) ** 8 > F(663, 1000) - F(1, 2000), F(995, 1000) ** 8 < F(961, 1000) + F(1, 2000)), (True, True))

# The drawn files store the same dies, marks and values.
svg = (HERE / "picks.svg").read_text(encoding="utf-8")
states = re.split(r'<g class="kd-wf-state"', svg)[1:]
check("picks.svg: two maps", len(states), 2)
for k, (st, picks) in enumerate(zip(states, (untested, tested))):
    check(f"picks.svg map {k}: dies", st.count('class="kd-wf-die'), 60)
    check(f"picks.svg map {k}: failing dies", len(re.findall(r'class="kd-wf-die[^"]*"[^>]*data-bin="fail"', st)), 9)
    marked = sorted(tuple(map(int, m.split(","))) for m in re.findall(r'class="kd-wf-mark" data-die="(-?\d+,-?\d+)"', st))
    check(f"picks.svg map {k}: marked dies", marked, sorted(picks))
check("picks.svg: stepper steps of the two maps", re.findall(r'data-kit-at="(\d)"', svg), ["0", "2"])
cv = (HERE / "curve.svg").read_text(encoding="utf-8")
check("curve.svg: states y = 0.9 at step 2, y = 0.99 at step 4",
      re.findall(r'data-kit-at="(\d)" data-params="(y=[\d.]+)"', cv), [("1", "y=0.9"), ("3", "y=0.99")])
pts = re.findall(r'class="kd-cv-pt kd-cv-mark"[^>]*data-x="(\d+)" data-y="([\d.]+)"', cv)
check("curve.svg: marked points", len(pts), 6)
for k, (x, yv) in enumerate(pts):
    y = (0.9, 0.99)[k // 3]
    check(f"curve.svg: {y}^{x}", float(yv), y ** int(x), 1e-11)
check("curve.svg: value labels, four places", re.findall(r'class="kd-cv-val"[^>]*>([\d.]+)<', cv),
      [f"{round(y ** n, 4):g}" for y in (0.9, 0.99) for n in (2, 4, 8)])

print("all hold" if not bad else f"{len(bad)} FAIL")
raise SystemExit(1 if bad else 0)
```
