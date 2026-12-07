# Setup time and hold time: sources and runs

Not deployed. What the pictures and code on /knowledge/setup-and-hold/ are made from (council record 2026-12-07,
C10 and C17; `knowledge-src/README.md` has the commands). A lesson's folder is one of two kinds:

- Drawings only: `run.toml` holds only `[[picture]]` entries, each drawn by `scripts/knowledge_draw.py`
  from data alone (`python3 scripts/knowledge_draw.py folder knowledge-src/setup-and-hold --check`). No Verilog,
  no `run-record.json`; `scripts/knowledge_record.py` is never run on it.
- A recorded run: Verilog files byte-identical to the page's snippets, `run.toml` with the inputs, the
  steps and the pictures, the run record `knowledge_record.py` writes, and the pictures drawn from it.

Either way every drawn file is pasted into the page byte for byte (tests/test_knowledge_lesson_anatomy.py
checks it).

This folder is a recorded run (no Verilog appears on the page; blueprint decision 7):

- `two_paths.v`: two paths between flip-flops on one clock, with fixed delays (a teaching model, not a real
  process). Path P: FF1, clock-to-q 0.3 ns (its longest), then 1.8 ns of logic to D2, FF2's input; and the
  same with 1.4 ns of logic (the second setup fix). Path Q: FF3, clock-to-q 0.10 ns (its shortest), wired
  straight to D4, FF4's input; FF4's clock arrives 0.15 ns late (the skew); and the same through 0.15 ns of
  buffers (the hold fix). Only arrival times are modelled: the capturing flip-flops and their setup and hold
  times are not, so the run never shows a failing capture.
- `setup_hold_tb.v`: the self-checking bench. Three copies of `two_paths`, on clocks of period 2.0, 2.5 and
  4.0 ns, all rising at 0 ns, where new data leaves FF1 and FF3. It prints the time of each signal's first
  rise and of each clock's next rising edge, checks all 21 against the times the lesson quotes, and prints
  PASS. Times are kept in units of 10 ps (`timescale 1ns / 10ps`), the precision the delays need; the
  drawer therefore labels times in ps.
- `run.toml`: the steps (Verilator lint, Icarus Verilog compile and run) and the pictures;
  `run-record.json`: the record `scripts/knowledge_record.py` wrote with the pinned OSS CAD Suite;
  `setup_hold.vcd`: the kept output.
- Drawn files, pasted into the page byte for byte: `period-2.svg` and `period-4.svg` (the central
  stepper: the 2.0 ns and 4.0 ns copies, with the setup window of FF2, the hold window of FF4 and the
  latest and earliest arrivals laid over them by `--window` and `--mark`), `hold-fix.svg` and `.html`
  (stop 5's waveform cursor: path Q with buffers). The windows and arrows are drawn from the stored
  numbers, not simulated; every drawing says so in its note line.

## The stored numbers (teaching model, not a real process)

Setup time 0.2 ns, hold time 0.05 ns, clock-to-q 0.10 ns (shortest) to 0.3 ns (longest), on every flip-flop.

| State | Setup slack, path P | Hold slack, path Q |
|---|---|---|
| T = 2.0 ns | (2.0 - 0.2) - (0.3 + 1.8) = -0.3 ns | (0.10 + 0) - (0.05 + 0.15) = -0.10 ns |
| T = 2.5 ns | 2.3 - 2.1 = +0.2 ns | -0.10 ns |
| T = 4.0 ns | 3.8 - 2.1 = +1.7 ns | -0.10 ns |
| 0.15 ns of buffers on Q, any T | as above | 0.25 - 0.20 = +0.05 ns |
| 1.4 ns of logic on P, T = 2.0 ns | 1.8 - 1.7 = +0.1 ns | as above |

## The recomputation

Run from the repository root with `python3 -I <this script> knowledge-src/setup-and-hold/setup_hold.vcd`
(any Python 3; it imports only `sys` and `fractions`). It works out every arrival time from the delays, checks
them against the VCD's own change times, and recomputes every slack, window and quiz answer on the page
(`docs/knowledge-factcheck/setup-and-hold.md`, Runs).

```python
# Independent recomputation for /knowledge/setup-and-hold/: exact fractions, no import from the repository.
# Arrival times are worked out from the teaching-model delays, then compared with the VCD's own change times
# (read here with a few lines of parsing, not with knowledge_draw.py).
import sys
from fractions import Fraction as F

ns = lambda x: F(str(x))
SETUP, HOLD = ns(0.2), ns(0.05)
CQ_MAX, CQ_MIN = ns(0.3), ns(0.10)
LOGIC_P, LOGIC_P_FIX, SKEW_Q, BUF_Q = ns(1.8), ns(1.4), ns(0.15), ns(0.15)

def setup_slack(T, s, cq, logic, setup=SETUP): return (T + s - setup) - (cq + logic)
def hold_slack(cq, logic, s, hold=HOLD): return (cq + logic) - (hold + s)

want = {}  # signal -> first rise (ns), for each copy of the paths
for T in (ns(2.0), ns(2.5), ns(4.0)):
    want[T] = {"q1": CQ_MAX, "p_end": CQ_MAX + LOGIC_P, "p_fix_end": CQ_MAX + LOGIC_P_FIX,
               "clk4": SKEW_Q, "q3": CQ_MIN, "q_fix_end": CQ_MIN + BUF_Q, "next_edge": T}

# The VCD: first rise of each signal after time 0, in units of 10 ps.
vcd = open(sys.argv[1]).read().split()
codes, i, now, first, clk_rises, scope = {}, 0, 0, {}, {}, ""
while vcd[i] != "$enddefinitions":
    if vcd[i] == "$scope": scope = vcd[i + 2]
    if vcd[i] == "$var": codes.setdefault(vcd[i + 3], []).append((scope, vcd[i + 4])); i += 4
    i += 1
for t in vcd[i:]:
    if t.startswith("#") and t[1:].isdigit(): now = int(t[1:])
    elif t[:1] == "1" and t[1:] in codes:
        for sc, name in codes[t[1:]]:
            if now > 0: first.setdefault((sc, name), now)
            if name.startswith("clk") and sc == "setup_hold_tb": clk_rises.setdefault(name, []).append(now)
copy = {ns(2.0): "20", ns(2.5): "25", ns(4.0): "40"}
for T, sig in want.items():
    for name, t in sig.items():
        got = clk_rises["clk" + copy[T]][1] if name == "next_edge" else first[("t" + copy[T], name)]
        assert F(got, 100) == t, (T, name, got, t)
print("VCD first rises match the delays at T = 2.0, 2.5 and 4.0 ns (18 signals, 3 next edges)")

rows = []
for T in (ns(2.0), ns(2.5), ns(4.0)):
    rows.append((T, setup_slack(T, 0, CQ_MAX, LOGIC_P), hold_slack(CQ_MIN, 0, SKEW_Q), hold_slack(CQ_MIN, BUF_Q, SKEW_Q)))
for T, su, h0, h1 in rows:
    print(f"T = {float(T)} ns: setup slack {float(su):+} ns; hold slack {float(h0):+} ns, with buffers {float(h1):+} ns")
assert [r[1] for r in rows] == [ns(-0.3), ns(0.2), ns(1.7)] and {r[2] for r in rows} == {ns(-0.10)} and {r[3] for r in rows} == {ns(0.05)}
# The hold slack again, from each copy's own VCD times: D4's change against FF4's edge plus the hold time.
vcd_hold = {T: F(first[("t" + c, "q3")], 100) - (HOLD + F(first[("t" + c, "clk4")], 100)) for T, c in copy.items()}
vcd_fix = {T: F(first[("t" + c, "q_fix_end")], 100) - (HOLD + F(first[("t" + c, "clk4")], 100)) for T, c in copy.items()}
assert set(vcd_hold.values()) == {ns(-0.10)} and set(vcd_fix.values()) == {ns(0.05)}, (vcd_hold, vcd_fix)
print("hold slack from the VCD at T = 2.0, 2.5, 4.0 ns:", [float(v) for v in vcd_hold.values()],
      "ns; with buffers", [float(v) for v in vcd_fix.values()], "ns")
print("fix two, logic 1.4 ns at T = 2.0:", float(setup_slack(ns(2.0), 0, CQ_MAX, LOGIC_P_FIX)), "ns; arrival", float(CQ_MAX + LOGIC_P_FIX))
print("required times:", [float(T - SETUP) for T in (ns(2.0), ns(2.5), ns(4.0))], "ns; hold limit", float(HOLD + SKEW_Q), "ns")
print("least buffer for hold slack 0:", float(HOLD + SKEW_Q - CQ_MIN), "ns; with no skew, hold slack", float(hold_slack(CQ_MIN, 0, 0)))
print("windows (ps): setup", [(int((T - SETUP) * 1000), int(T * 1000)) for T in (ns(2.0), ns(2.5), ns(4.0))],
      "hold FF4", (int(SKEW_Q * 1000), int((SKEW_Q + HOLD) * 1000)), "FF4 setup edge", int((SKEW_Q - SETUP) * 1000))
# Check yourself and warm-up
q1 = setup_slack(ns(5), 0, ns(0.4), ns(4.1), ns(0.3)); print("Q1", float(q1), "distractors: no setup", float(ns(5) - ns(4.5)), "no clock-to-q", float(ns(5) - ns(0.3) - ns(4.1)))
q2 = hold_slack(ns(0.12), ns(0.05), ns(0.13), ns(0.07)); print("Q2", float(q2), "distractors", float(ns(0.17) - ns(0.07)), float(ns(0.17) + ns(0.13) - ns(0.07)))
print("Q3 hold slack at any period", float(q2), "least extra delay", float(-q2))
print("Q6", float(ns(4) * F(1, 2)), "ns high; 25% would be", float(ns(4) * F(1, 4)))
print("warm-up", max(2, 3, 4), min(2, 3, 4))
assert (q1, q2) == (ns(0.2), ns(-0.03))
```
