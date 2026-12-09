# Final test, burn-in and the bathtub curve: sources and runs

Not deployed. What the pictures and code on /knowledge/final-test-and-burn-in/ are made from (council record 2026-12-07,
C10 and C17; `knowledge-src/README.md` has the commands). A lesson's folder is one of two kinds:

- Drawings only: `run.toml` holds only `[[picture]]` entries, each drawn by `scripts/knowledge_draw.py`
  from data alone (`python3 scripts/knowledge_draw.py folder knowledge-src/final-test-and-burn-in --check`). No Verilog,
  no `run-record.json`; `scripts/knowledge_record.py` is never run on it.
- A recorded run: Verilog files byte-identical to the page's snippets, `run.toml` with the inputs, the
  steps and the pictures, the run record `knowledge_record.py` writes, and the pictures drawn from it.

Either way every drawn file is pasted into the page byte for byte (tests/test_knowledge_lesson_anatomy.py
checks it).

This folder is drawings only (blueprint row tcf-05: "Recorded run: none"). Its files:

- `run.toml`: the two pictures, both `curve --model bathtub`, which always carries the caption "Drawn to
  explain; teaching model, not measured data".
- `bathtub-picture.svg`: the central picture. Four stepper states shade early failures (ages 0 to 4),
  useful life (4 to 16), wear-out (16 to 20) and burn-in (0 to 2).
- `bathtub-try.svg`: Try it. The same curve; three states shade a short (0 to 1), medium (0 to 2) and long
  (0 to 3) burn-in.

## The teaching model (not a real process, not measured data)

rate(t) = early e^(-t/tau) + base + wear e^((t-life)/tau), with early = wear = 3, base = 1, life = 20 and
tau = 1/ln 2, so e^(-t/tau) = 2^(-t): the falling part halves with every unit of age, and the rising part
doubles. Ages and rates have no units. The region edges at 4 and 16 are our choice for the drawing, where
the falling (or rising) part has come down to 3/16 of the base rate; no source sets them.

Try it uses the same halving for the weak parts: each unit of age spent in burn-in removes half of the
weak parts still left, so a burn-in of length b removes 1 - 2^(-b) of them (50%, 75%, 87.5%). Of 40 weak
parts, 20, 30 and 35 are removed and 20, 10 and 5 ship. Wear-out begins at age 16, so use left after a
burn-in of length b is 16 - b: 15, 14, 13. The worked example and the quiz use their own stated shares
(90% and 75%), not this halving.

## The recomputation

Run with `python3 -I` (any Python 3; it imports only `math` and `fractions`). It does not read the page or
the drawings: it recomputes every number the page states from the model above, checks each one, prints
what holds and exits 0. Its output is recorded in the fact-check file (Runs).

```python
import math
from fractions import Fraction as F

tau = 1 / math.log(2)
def rate(t, early=3, base=1, wear=3, life=20):
    return early * math.exp(-t / tau) + base + wear * math.exp((t - life) / tau)
def same(a, b): return abs(a - b) < 1e-9

checks = []
def check(what, ok): checks.append((what, ok)); print(("holds  " if ok else "FAILS  ") + what)

# The curve: the falling part halves each unit of age; start, age 2 and the flat middle.
check("tau = 1 / ln 2 = %.4f, shown as 1.443" % tau, round(tau, 3) == 1.443)
check("falling part 3 at age 0, 0.75 at age 2 (a quarter)", same(3 * math.exp(-0 / tau), 3)
      and same(3 * math.exp(-2 / tau), 0.75))
check("rate at age 0 is about 4 (%.6f)" % rate(0), abs(rate(0) - 4) < 1e-5)
check("rate at age 2 is about 1.75 (%.6f)" % rate(2), abs(rate(2) - 1.75) < 1e-4)
check("age 2 is three quarters of the way down the early fall", same((3 - 0.75) / 3, 0.75))
check("rate at age 10 is about 1, the flat part (%.6f)" % rate(10), abs(rate(10) - 1) < 0.01)
check("edges at 4 and 16: rate %.4f and %.4f (equal, 3/16 above the base)" % (rate(4), rate(16)),
      abs(rate(4) - rate(16)) < 1e-9 and abs(rate(4) - 1 - 3 / 16) < 1e-4)
check("the curve falls to its middle, then rises", rate(0) > rate(2) > rate(10) < rate(18) < rate(20))

# Try it: 40 weak parts, half of those left removed per unit of burn-in; wear-out at age 16.
weak = 40
for b, removed, shipped, left in ((1, 20, 20, 15), (2, 30, 10, 14), (3, 35, 5, 13)):
    share = 1 - F(1, 2) ** b
    check("burn-in 0 to %d: share %s%%, removed %d, shipped %d, use left %d"
          % (b, float(share * 100), removed, shipped, left),
          share * weak == removed and weak - share * weak == shipped and 16 - b == left)
check("removed per step 20, 10, 5", (20, 30 - 20, 35 - 30) == (20, 10, 5))

# Worked example: 10,000 parts, 40 weak, burn-in fails 90% of them.
removed = F(9, 10) * 40
check("worked example: 0.9 x 40 = 36 removed, 40 - 36 = 4 ship, 9,960 never weak",
      removed == 36 and 40 - removed == 4 and 10000 - 40 == 9960)

# Check yourself.
check("Q2: 0.75 x 20 = 15 removed, 5 ship; 25% of 5,000 = 1,250",
      F(3, 4) * 20 == 15 and 20 - 15 == 5 and F(1, 4) * 5000 == 1250)
check("Q5: 68 / 80 = 85%; 12 of 80 failed = 15%", F(68, 80) == F(85, 100) and F(80 - 68, 80) == F(15, 100))

bad = [w for w, ok in checks if not ok]
print("%d of %d hold" % (len(checks) - len(bad), len(checks)))
raise SystemExit(1 if bad else 0)
```
