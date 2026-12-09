# Test quality: coverage, escapes and defect level: sources and runs

Not deployed. What the pictures and code on /knowledge/test-quality/ are made from (council record 2026-12-07,
C10 and C17; `knowledge-src/README.md` has the commands). A lesson's folder is one of two kinds:

- Drawings only: `run.toml` holds only `[[picture]]` entries, each drawn by `scripts/knowledge_draw.py`
  from data alone (`python3 scripts/knowledge_draw.py folder knowledge-src/test-quality --check`). No Verilog,
  no `run-record.json`; `scripts/knowledge_record.py` is never run on it.
- A recorded run: Verilog files byte-identical to the page's snippets, `run.toml` with the inputs, the
  steps and the pictures, the run record `knowledge_record.py` writes, and the pictures drawn from it.

Either way every drawn file is pasted into the page byte for byte (tests/test_knowledge_lesson_anatomy.py
checks it).

This folder is drawings only (blueprint row tcf-07: "Recorded run: none; counts from the Python
reference"). No simulator can say anything about defect levels, and the circuit's faults are worked out
from its truth table, so there is no Verilog.

- `curve.svg`, `curve-table.html`: the teaching model DL = 1 - Y^(1-T) for fault coverage T from 0.9 to 1,
  marked at 0.9, 0.99 and 0.999, one stepper state for each yield (`curve --model defect-level`). The states
  are drawn in the order Y = 0.4, 0.8, 0.9 so that no key or value label lands on another curve's (drawn in
  the order 0.9, 0.8, 0.4 the key of Y = 0.8 is pushed under the x axis onto a tick label); `at=K` puts
  Y = 0.9 at stepper step 0, the order the predict question walks. The table is the same values, in Try it.
- `tt-marked.html`: tcf-02's circuit F = AB + C, (A AND B) OR C, as a truth table with the test set
  {110, 010} marked (`truth-table --mark 6,2`), for stop 1.

Teaching model, not real data: the yields 0.9, 0.8 and 0.4 and the coverages are teaching values, not a
real process.

## The recomputation

Every number on the page is worked out again by the script below, independently of the drawer: its own
evaluation of F = AB + C with each of the ten single stuck-at faults forced, its own detection test (a
pattern detects a fault when the faulty F differs from the good F), and `**` for the defect level. It then
reads the drawn files and checks that the drawer stored the same rows and values. Run it from the
repository root with `python3 -I` (any Python 3; it imports only `math`, `re` and `pathlib`); it prints
each result and exits 0 only when every check holds. Its output is recorded in the fact-check file (Runs).

```python
import math, re
from pathlib import Path

HERE = Path("knowledge-src/test-quality")
LINES = ["A", "B", "C", "n1", "F"]
FAULTS = [(n, v) for n in LINES for v in (0, 1)]
ROWS = [f"{r:03b}" for r in range(8)]
bad = []


def check(name, got, want, tol=0.0):
    ok = abs(got - want) <= tol if tol else got == want
    print(("holds " if ok else "FAILS ") + name + ":", got)
    if not ok:
        bad.append(name)


def F(row, fault=None):
    """F = (A AND B) OR C, with one line forced to 0 or 1 when a fault is given."""
    v = dict(zip("ABC", map(int, row)))

    def hold(name, value):
        return fault[1] if fault and fault[0] == name else value

    a, b, c = hold("A", v["A"]), hold("B", v["B"]), hold("C", v["C"])
    n1 = hold("n1", a & b)
    return hold("F", n1 | c)


def name(f):
    return f"{f[0]}/{f[1]}"


def detects(row, f):
    return F(row, f) != F(row)


def caught(tests):
    return [f for f in FAULTS if any(detects(t, f) for t in tests)]


# Warm-up: rows exposing C stuck at 1.
check("warm-up: rows exposing C/1", [r for r in ROWS if detects(r, ("C", 1))], ["000", "010", "100"])

# Stop 1: the fault list, the test set {110, 010}, and the same patterns on a merged list.
check("good F, rows 000 to 111", "".join(str(F(r)) for r in ROWS), "01010111")
check("lines, single stuck-at faults", (len(LINES), len(FAULTS)), (5, 10))
check("110 detects", [name(f) for f in FAULTS if detects("110", f)], ["A/0", "B/0", "n1/0", "F/0"])
check("010 detects", [name(f) for f in FAULTS if detects("010", f)], ["A/1", "C/1", "n1/1", "F/1"])
two = caught(["110", "010"])
check("{110, 010}: detected, coverage %", (len(two), 100 * len(two) / len(FAULTS)), (8, 80.0))
check("{110, 010}: missed", [name(f) for f in FAULTS if f not in two], ["B/1", "C/0"])
check("every fault has a row that detects it (so test coverage = fault coverage here)",
      all(any(detects(r, f) for r in ROWS) for f in FAULTS), True)
groups = {}
for f in FAULTS:  # equivalent faults: detected by exactly the same rows
    groups.setdefault(tuple(detects(r, f) for r in ROWS), []).append(name(f))
merged = list(groups.values())
check("equivalent groups", sorted(merged), sorted([["A/0", "B/0", "n1/0"], ["A/1"], ["B/1"], ["C/0"],
                                                   ["C/1", "n1/1", "F/1"], ["F/0"]]))
hit = sum(1 for g in merged if g[0] in [name(f) for f in two])
check("{110, 010} on the merged list: groups detected, coverage %", (hit, len(merged), round(100 * hit / len(merged))),
      (4, 6, 67))

# Defect level, teaching model DL = 1 - Y^(1-T), and per million.
def dl(y, t):
    return 1 - y ** (1 - t)


def ppm(y, t):
    return round(dl(y, t) * 1e6)


for y, want in ((0.9, 1053), (0.8, 2229), (0.4, 9121)):
    check(f"picture: Y = {y}, T = 0.99, per million", ppm(y, 0.99), want)
check("picture: DL at T = 0.99 to 3 significant digits", tuple(float(f"{dl(y, 0.99):.3g}") for y in (0.9, 0.8, 0.4)),
      (0.00105, 0.00223, 0.00912))
check("picture: 9,121 / 1,053, almost nine times", round(9121 / 1053, 1), 8.7)
check("stop 3: 0.002 per million", round(0.002 * 1e6), 2000)
check("stop 4: T = 0 gives 1 - Y; T = 1 gives 0", (dl(0.8, 0), dl(0.8, 1)), (1 - 0.8, 0.0))
for t, want in ((0.9, 22067), (0.99, 2229), (0.999, 223)):
    check(f"worked example: Y = 0.8, T = {t}, per million", ppm(0.8, t), want)
check("worked example: each step divides DL by about ten", (round(ppm(0.8, 0.9) / ppm(0.8, 0.99), 1),
      round(ppm(0.8, 0.99) / ppm(0.8, 0.999), 1)), (9.9, 10.0))
check("worked example: 0.8^0.1, 0.8^0.01, 0.8^0.001", tuple(round(0.8 ** e, 6) for e in (0.1, 0.01, 0.001)),
      (0.977933, 0.997771, 0.999777))

# Go deeper: the clustered form, and its limit as beta grows.
def clustered(t, af, beta):
    return 1 - ((beta + t * af) / (beta + af)) ** beta


af = (0.8 ** -1 - 1) * 1  # beta = 1 and a yield (1 + Af / beta)^(-beta) of 0.8
check("Go deeper: beta = 1, yield 0.8 needs Af", round(af, 6), 0.25)
check("Go deeper: beta = 1, T = 0.99, per million", round(clustered(0.99, af, 1) * 1e6), 2000)
check("Go deeper: beta = 1e7 with Af = -ln 0.8 tends to 1 - 0.8^0.01",
      clustered(0.99, -math.log(0.8), 1e7), dl(0.8, 0.99), 1e-9)

# Try it: add 100.
three = caught(["110", "010", "100"])
check("Try it: 100 newly detects", [name(f) for f in three if f not in two], ["B/1"])
check("Try it: {110, 010, 100} coverage %", 100 * len(three) / len(FAULTS), 90.0)
check("Try it: rows exposing C/0", [r for r in ROWS if detects(r, ("C", 0))], ["001", "011", "101"])

# Check yourself.
check("Q1: 380 / 400 %, and the missed share", (100 * 380 / 400, 100 * 20 / 400), (95.0, 5.0))
check("Q2: Y = 0.9, T = 0.95, per million", ppm(0.9, 0.95), 5254)
check("Q2 wrong options: 1 - T and 1 - Y, per million", (round(0.05 * 1e6), round((1 - 0.9) * 1e6)), (50000, 100000))

# The drawn files store the same rows and values.
tt = (HERE / "tt-marked.html").read_text(encoding="utf-8")
check("tt-marked.html marked rows", re.findall(r'class="kd-marked" data-row="\d" data-in="(\d+)"', tt), ["010", "110"])
check("tt-marked.html F column", "".join(re.findall(r'data-out="(\d)"', tt)), "01010111")
table = (HERE / "curve-table.html").read_text(encoding="utf-8")
cells = re.findall(r'data-x="([\d.]+)" data-y="([\d.e-]+)" data-state="(\d)"><th scope="row">Y = ([\d.]+)<', table)
check("curve-table.html rows", len(cells), 9)
for x, yv, _, y in cells:
    check(f"curve-table.html Y = {y}, T = {x}", float(yv), dl(float(y), float(x)), 1e-12)
svg = (HERE / "curve.svg").read_text(encoding="utf-8")
check("curve.svg stepper steps by yield", re.findall(r'data-kit-at="(\d)" data-params="Y=([\d.]+)"', svg),
      [("2", "0.4"), ("1", "0.8"), ("0", "0.9")])

print("all hold" if not bad else f"{len(bad)} FAIL")
raise SystemExit(1 if bad else 0)
```
