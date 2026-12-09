# How a defect looks to a tester: fault models: sources and runs

Not deployed. What the pictures and code on /knowledge/fault-models/ are made from (council record 2026-12-07,
C10 and C17; `knowledge-src/README.md` has the commands). A lesson's folder is one of two kinds:

- Drawings only: `run.toml` holds only `[[picture]]` entries, each drawn by `scripts/knowledge_draw.py`
  from data alone (`python3 scripts/knowledge_draw.py folder knowledge-src/fault-models --check`). No Verilog,
  no `run-record.json`; `scripts/knowledge_record.py` is never run on it.
- A recorded run: Verilog files byte-identical to the page's snippets, `run.toml` with the inputs, the
  steps and the pictures, the run record `knowledge_record.py` writes, and the pictures drawn from it.

Either way every drawn file is pasted into the page byte for byte (tests/test_knowledge_lesson_anatomy.py
checks it).

Drawings only (no recorded run, no Verilog). `run.toml` lists three pictures, all of one circuit,
F = (A AND B) OR C, kept in `fault_models.toml` (the AND gate drives the wire n1; five lines A, B, C, n1, F):

- `stuck-n1-0.svg`, `stuck-n1-0.html`: the central picture, drawn by `circuit --stuck n1=0`: the faulty
  circuit with a cross on n1, and its table of every row with F good, F faulty and whether the row detects
  the fault (only 110). The gates player on the page steps this table.
- `all-faults.html`: the worked example's table, drawn by `truth-table`: F and, one column each, F with
  each of the ten single stuck-at faults, written as the equation with that line replaced by 0 or 1; every
  column is checked by `--expect`, and the four-pattern test set 001, 010, 100, 110 (rows 1, 2, 4, 6) is
  marked by `--mark`.

## The recomputation

Every row, fault and count on the page is recomputed independently below: a two-gate simulator with a
held line (it does not use `scripts/knowledge_draw.py`), compared cell by cell with the committed
drawings. Run it from the repository root with `python3`; it prints `all hold`.

```python
# Independent recomputation for /knowledge/fault-models/: run from the repository root.
import itertools, re
from pathlib import Path

LINES = ["A", "B", "C", "n1", "F"]
ROWS = [format(i, "03b") for i in range(8)]

def run(row, fault=None):
    """F = AB + C as two gates; fault = (line, value) holds that line for the whole row."""
    v = dict(zip("ABC", map(int, row)))
    hold = lambda name: fault[1] if fault and fault[0] == name else v[name]
    for name in "ABC":
        v[name] = hold(name)
    v["n1"] = v["A"] and v["B"]
    v["n1"] = hold("n1")
    v["F"] = v["n1"] or v["C"]
    v["F"] = hold("F")
    return v

good = "".join(str(run(r)["F"]) for r in ROWS)
assert good == "01010111", good
faults = [(l, s) for l in LINES for s in (0, 1)]
assert len(faults) == 2 * len(LINES) == 10
col, det = {}, {}
for f in faults:
    col[f] = "".join(str(run(r, f)["F"]) for r in ROWS)
    det[f] = {r for r, g, b in zip(ROWS, good, col[f]) if g != b}
want = {("A", 0): {"110"}, ("A", 1): {"010"}, ("B", 0): {"110"}, ("B", 1): {"100"},
        ("C", 0): {"001", "011", "101"}, ("C", 1): {"000", "010", "100"},
        ("n1", 0): {"110"}, ("n1", 1): {"000", "010", "100"},
        ("F", 0): {"001", "011", "101", "110", "111"}, ("F", 1): {"000", "010", "100"}}
assert det == want, det
# Activation and propagation for n1 stuck at 0: rows that set n1 to 1, and those where C = 0 lets it through.
act = {r for r in ROWS if run(r)["n1"] == 1}
assert act == {"110", "111"} and det[("n1", 0)] == {r for r in act if r[2] == "0"}
# Same faulty function, same tests: groups of faults.
groups = {}
for f in faults:
    groups.setdefault(col[f], []).append(f)
assert sorted(groups[col[("n1", 0)]]) == [("A", 0), ("B", 0), ("n1", 0)] and col[("n1", 0)] == "01010101"
assert sorted(groups["11111111"]) == [("C", 1), ("F", 1), ("n1", 1)]
assert len(groups) == 6  # the ten faults have six different faulty functions
# Smallest test sets: none of size 3 detects all ten; {001, 010, 100, 110} does.
covers = lambda s: all(det[f] & set(s) for f in faults)
assert not any(covers(s) for k in (1, 2, 3) for s in itertools.combinations(ROWS, k))
assert covers({"001", "010", "100", "110"})
fours = [s for s in itertools.combinations(ROWS, 4) if covers(s)]
assert sorted(fours) == [("001", "010", "100", "110"), ("010", "011", "100", "110"), ("010", "100", "101", "110")], fours
# Counting: two faults per line; multiple-fault combinations 3^n - 1.
assert 2 * 12 == 24 and 3 ** 5 - 1 == 242 and 3 ** 12 - 1 == 531440
# Quiz: A stuck at 1 shows only in 010; one row detecting A, B and n1 stuck at 0 is 110.
assert det[("A", 1)] == {"010"} and det[("A", 0)] & det[("B", 0)] & det[("n1", 0)] == {"110"}
# The drawings agree, cell by cell.
src = Path("knowledge-src/fault-models")
table = (src / "stuck-n1-0.html").read_text()
got = re.findall(r'<tr( class="kd-detect")? data-row="\d" data-in="(\d+)" data-out="(\d)" data-faulty="(\d)"', table)
assert [(i, o, b) for _, i, o, b in got] == [(r, g, c) for r, g, c in zip(ROWS, good, col[("n1", 0)])]
assert {i for d, i, _, _ in got if d} == det[("n1", 0)]
assert 'data-fault="n1" data-stuck="0"' in (src / "stuck-n1-0.svg").read_text()
alltab = (src / "all-faults.html").read_text()
rows = re.findall(r'<tr( class="kd-marked")? data-row="\d" data-in="(\d+)" data-out="(\d+)"', alltab)
for k, (m, i, outs) in enumerate(rows):
    assert i == ROWS[k] and outs == good[k] + "".join(col[f][k] for f in faults)
assert {i for m, i, _ in rows if m} == {"001", "010", "100", "110"}
print("all hold")
```

