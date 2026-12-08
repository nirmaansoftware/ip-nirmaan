# How fast can it run? The critical path: sources and runs

Not deployed. What the pictures and code on /knowledge/critical-path/ are made from (council record 2026-12-07,
C10 and C17; `knowledge-src/README.md` has the commands). A lesson's folder is one of two kinds:

- Drawings only: `run.toml` holds only `[[picture]]` entries, each drawn by `scripts/knowledge_draw.py`
  from data alone (`python3 scripts/knowledge_draw.py folder knowledge-src/critical-path --check`). No Verilog,
  no `run-record.json`; `scripts/knowledge_record.py` is never run on it.
- A recorded run: Verilog files byte-identical to the page's snippets, `run.toml` with the inputs, the
  steps and the pictures, the run record `knowledge_record.py` writes, and the pictures drawn from it.

Either way every drawn file is pasted into the page byte for byte (tests/test_knowledge_lesson_anatomy.py
checks it).

This folder is neither: the lesson has no drawing and no recorded run (blueprint row cft-07: "no drawer
needed: a stepper over a stored table"; "Recorded run: none"). So there is no `run.toml`. The page's two
steppers move over states written in the HTML: the table of three paths with its four steps, and the three
versions of path B in Try it. Every number in them is arithmetic on the teaching-model delays below, and
was recomputed with exact fractions by the script at the end of this file, not by hand
(`docs/knowledge-factcheck/critical-path.md`, Runs).

## The stored states (teaching model, not a real process)

Clock-to-q 0.3 ns and setup 0.2 ns on every path.

| Path | Clock-to-q | Logic | Setup | Total | Critical? |
|---|---|---|---|---|---|
| A | 0.3 | 1.2 | 0.2 | 1.7 | no |
| B | 0.3 | 2.6 | 0.2 | 3.1 | yes |
| C | 0.3 | 0.8 | 0.2 | 1.3 | no |

T<sub>min</sub> = 3.1 ns, f<sub>max</sub> = 1 / 3.1 ns = 322.58... MHz, shown as "about 322.6 MHz".

Try it, path B's three versions: logic 2.6 ns (T<sub>min</sub> 3.1 ns, about 322.6 MHz), 2.0 ns (2.5 ns,
400 MHz), and 1.3 ns in each half after the split (1.8 ns, 555.55... MHz, shown as "about 555.6 MHz").
The split is after carry stage 4, with 0.1 ns of the 0.2 ns of other logic on each side, so each half is
4 x 0.3 + 0.1 = 1.3 ns. Path A's 1.7 ns stays below 1.8 ns; latency 2 x 1.8 = 3.6 ns.

## The recomputation

Run with `python3 -I` (any Python 3; it imports only `fractions`). Its output is recorded in the fact-check
file.

```python
from fractions import Fraction as F
def tmin(cq, logic, su): return cq + logic + su
def mhz(t_ns): return 1000 / t_ns
cq, su = F("0.3"), F("0.2")
paths = {"A": F("1.2"), "B": F("2.6"), "C": F("0.8")}
tot = {k: tmin(cq, v, su) for k, v in paths.items()}
for k, v in tot.items(): print("path", k, float(v))
crit = max(tot, key=tot.get); print("critical", crit, float(tot[crit]), "MHz", float(mhz(tot[crit])))
print("carry 8 x 0.3 =", float(8 * F("0.3")), "+ 0.2 =", float(8 * F("0.3") + F("0.2")))
print("16-bit logic", float(16 * F("0.3") + F("0.2")))
for logic in ("2.6", "2.0", "1.3"):
    t = tmin(cq, F(logic), su); print("version", logic, "Tmin", float(t), "MHz", float(mhz(t)))
half = 4 * F("0.3") + F("0.2") / 2  # 4 carry stages plus 0.1 ns of the other logic on each side of the cut
print("each half 4 x 0.3 + 0.1 =", float(half), "; two halves", float(2 * half), "; faster carry 2.0 - 0.2 =",
      float(F("2.0") - F("0.2")))
print("after the split, slowest path", float(max(tot["A"], tmin(cq, half, su), tot["C"])))
print("latency 2 x 1.8 =", float(2 * tmin(cq, half, su)), "vs", float(tot["B"]))
print("B at T = 2.6: arrives", float(cq + F("2.6")), "required by", float(F("2.6") - su),
      "late by", float(cq + F("2.6") - (F("2.6") - su)))
q1 = max(tmin(F("0.25"), F(x), F("0.25")) for x in ("2.0", "3.5", "1.5"))
print("Q1", float(q1), float(mhz(q1)), "; logic only", float(mhz(F("3.5"))),
      "; all summed", float(F("2.0") + F("3.5") + F("1.5") + F("0.5")), float(mhz(F("7.5"))))
q2 = tmin(F("0.5"), F(3), F("0.5")); print("Q2", float(q2), float(mhz(q2)), "; 3 ns", float(mhz(3)),
                                           "; 3.5 ns", float(mhz(F("3.5"))))
print("Q2 at T = 3: arrives", float(F("0.5") + 3), "required by", float(3 - F("0.5")), "late by",
      float(F("0.5") + 3 - (3 - F("0.5"))))
print("Q3 A 1.1, B", float(F("0.9") + F("0.7")), ", C 1.4")
print("Q4", float(F(4) + F("0.5")), "->", float(F(2) + F("0.5")), "; latency", float(2 * (F(2) + F("0.5"))),
      "; halving both", float((F(4) + F("0.5")) / 2))
print("Q5 min", min(2, 3, 5), "max", max(2, 3, 5), "sum", 2 + 3 + 5)
```
