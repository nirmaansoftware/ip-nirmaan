# RC charging: why every wire is slow: sources and runs

Not deployed. What the pictures and code on /knowledge/rc-charging/ are made from (council record 2026-12-07,
C10 and C17; `knowledge-src/README.md` has the commands). A lesson's folder is one of two kinds:

- Drawings only: `run.toml` holds only `[[picture]]` entries, each drawn by `scripts/knowledge_draw.py`
  from data alone (`python3 scripts/knowledge_draw.py folder knowledge-src/rc-charging --check`). No Verilog,
  no `run-record.json`; `scripts/knowledge_record.py` is never run on it.
- A recorded run: Verilog files byte-identical to the page's snippets, `run.toml` with the inputs, the
  steps and the pictures, the run record `knowledge_record.py` writes, and the pictures drawn from it.

Either way every drawn file is pasted into the page byte for byte (tests/test_knowledge_lesson_anatomy.py
checks it).

This folder is drawings only: no simulator run applies to this lesson (blueprint row ec-04, "Recorded run:
none"), and an RC curve is an analog curve no digital simulator draws, so every plot carries "Drawn to
explain; not a simulation run". The files:

- `first.toml`: the circuit just after S1 closes (1.0 V source V1, switch S1, 2 kOhm R1, 50 fF C1, empty).
  `knowledge_draw.py schematic` treats the empty C1 as a 0 V source at that instant and solves the loop:
  500 uA, C1's top plate at 0 V. `first-schematic.svg` is the left half of the predict question.
- `steady.toml`: the straight line C1 would follow if the first 500 uA kept flowing (slope 10^10 V/s, so
  1 V at 100 ps). `steady-plot.svg` is the right half of the predict question: the wrong idea the lesson fixes.
- `rc.toml`: the real curve, v = 1.0 (1 - e^(-t/RC)) with RC = 100 ps, marks at 1 to 5 tau and halfway.
  `rc-plot.svg` is the answer, hidden until the first Next.
- `try.toml`: three curves for R1 = 1, 2 and 4 kOhm, each with its halfway mark (`try-plot.svg`, Try it).

## The recomputation

Every number on the page is recomputed below, independently of the drawer: exact fractions where the
arithmetic is exact, and Python's `math.exp` and `math.log` for the curve, rounded to the figures the page
shows. It also reads the values the drawer wrote into the committed pictures (`data-at` and `data-value`
of each mark, the schematic's readings) and checks them, and looks up each number in the page as it is
written there. The one cited constant is copper's resistivity at 20 C, 1.678 x 10^-8 ohm m in K12, used
as 1.68 x 10^-8 as the blueprint does. Run from the repository root:

```
python3 - <<'X'
import re; s = open("knowledge-src/rc-charging/README.md").read()
exec(re.search(r"```python\n(.*?)```", s, re.S).group(1))
X
```

It exits 0 and prints one line per number when everything holds; any mismatch raises.

```python
from fractions import Fraction as F
from math import exp, log
import html, re
PAGE = open("site/knowledge/rc-charging/index.html", encoding="utf-8").read()
MAIN = PAGE[PAGE.index('<div class="top">'):PAGE.index('<section class="band sources"')]
TEXT = html.unescape(re.sub(r"<sup>(.*?)</sup>", r"^\1", re.sub(r"<svg.*?</svg>", "", MAIN, flags=re.S)))
TEXT = re.sub(r"<[^>]+>", "", TEXT).replace("−", "-").replace("×", "x")
DIR = "knowledge-src/rc-charging/"


def holds(what, got, want, *on_page):
    assert got == want, (what, got, want)
    for text in on_page:
        assert text in TEXT, (what, "not on the page as", text)
    print("holds:", what, "=", want, "| on the page as", " / ".join(on_page) if on_page else "(not printed)")


def r(x, n):  # x rounded to n decimals, as text
    return f"{x:.{n}f}"


def marks(name):  # the drawer's marks in a committed plot: label -> (at, value)
    svg = open(DIR + name, encoding="utf-8").read()
    return {html.unescape(m[0]): (html.unescape(m[1]), html.unescape(m[2])) for m in
            re.findall(r'data-label="([^"]*)" data-at="([^"]*)" data-value="([^"]*)"', svg)}


V, R, C = F(1), F(2000), F(50, 10**15)
TAU = R * C
holds("warm-up, 0.5 V / 2 kOhm (mA)", F("0.5") / 2000 * 1000, F("0.25"), "I = V / R = 0.5 V / 2000 Ω = 0.25 mA")
holds("first current V / R (uA)", V / R * 10**6, F(500), "I = 1.0 V / 2 kΩ = 0.5 mA, which is 500 µA")
sch = open(DIR + "first-schematic.svg", encoding="utf-8").read()
holds("drawer: R1 and C1 read 500 uA, C1's plate at 0 V",
      (sch.count("I = 500 µA"), '>0 V</text>' in sch), (3, True))
holds("charge to fill C1, C x V (fC)", C * V * 10**15, F(50), "Q = C x V = 50 fF x 1.0 V = 50 fC")
holds("time at a steady 500 uA (ps)", C * V / (V / R) * 10**12, F(100), "50 fC / 500 µA = 100 ps")
holds("steady line slope (V/s)", V / (C * V / (V / R)), F(10**10))
holds("drawer: steady line reaches 1 V at 100 ps", marks("steady-plot.svg")["100 ps"], ("100 ps", "1 V"))
holds("tau = 2 kOhm x 50 fF (ps)", TAU * 10**12, F(100), "τ = 2 kΩ x 50 fF = 100 ps",
      "2000 x 50 x 10^-15 s = 100 ps")
holds("steady line arrives at exactly RC", C * V / (V / R), TAU)
v = {k: 1 - exp(-k) for k in range(1, 6)}
holds("v at tau (mV)", r(1000 * v[1], 0), "632", "At 100 ps C1 is at 632 mV", "= 0.632 V")
holds("v at 2, 3, 4 tau (mV)", [r(1000 * v[k], 0) for k in (2, 3, 4)], ["865", "950", "982"],
      "C1 is at 865, 950 and 982 mV")
holds("v at 5 tau (mV), and what is left", (r(1000 * v[5], 0), r(1000 * (1 - v[5]), 0)), ("993", "7"),
      "C1 is at 993 mV, still 7 mV short of 1.0 V")
holds("percent after 1 to 4 tau", [r(100 * v[k], 0) for k in (1, 2, 3, 4)], ["63", "86", "95", "98"],
      "about 63%, 86%, 95%, 98% and 99.3%")
holds("percent after 5 tau, and short of full", (r(100 * v[5], 1), r(100 * (1 - v[5]), 1)), ("99.3", "0.7"),
      "99.3%", "0.7% short")
holds("each tau closes 1 - 1/e of the gap (%)", r(100 * (1 - exp(-1)), 0), "63", "closes about 63%")
holds("e", r(exp(1), 3), "2.718", "e is about 2.718")
m = marks("rc-plot.svg")
holds("drawer: marks tau to 5 tau", [m[k] for k in ("τ", "2τ", "3τ", "4τ", "5τ")],
      [("100 ps", "632 mV"), ("200 ps", "865 mV"), ("300 ps", "950 mV"), ("400 ps", "982 mV"), ("500 ps", "993 mV")])
half = log(2)
holds("ln 2, halfway as a multiple of RC", (r(half, 2), r(half, 3)), ("0.69", "0.693"), "0.69RC", "0.693")
holds("halfway at tau = 100 ps (ps)", r(100 * half, 1), "69.3", "500 mV, at 69.3 ps", "x ln 2 = 69.3 ps")
holds("drawer: halfway mark", m["halfway"], ("69.3 ps", "500 mV"))
holds("steady 500 uA reaches 0.5 V at (ps)", F("0.5") * C / (V / R) * 10**12, F(50), "got there at 50 ps")
holds("10% and 90% times as multiples of RC", (r(log(10 / 9), 3), r(log(10), 3)), ("0.105", "2.303"),
      "RC ln(10/9)", "RC ln 10")
holds("rise time RC ln 9 (ps), about 2.2RC", (r(100 * log(9), 1), r(log(9), 1)), ("219.7", "2.2"),
      "219.7 ps", "about 2.2RC")
holds("discharge: left after tau, 2 tau (%)", (r(100 * exp(-1), 0), r(100 * exp(-2), 0)), ("37", "14"),
      "about 37% is left, 0.37 V", "after 2 τ about 14%")
holds("wire R, 1.68e-8 x 1e-3 / (0.1e-6 x 0.2e-6) (ohm)", F("1.68e-8") * F("1e-3") / (F("0.1e-6") * F("0.2e-6")),
      F(840), "1.68 x 10^-8 x 10^-3 / (2 x 10^-14), about 840 Ω")
holds("wire cross-section (m2)", F("0.1e-6") * F("0.2e-6"), F("2e-14"))
holds("K12 copper 1.678e-8 used as 1.68e-8", r(1.678, 2), "1.68", "about 1.68 x 10^-8 Ωm")
holds("wire RC, 840 ohm x 0.2 pF (ps)", 840 * F("0.2e-12") * 10**12, F(168), "RC = 840 Ω x 0.2 pF = 168 ps")
holds("2 mm wire: R and C double (ohm, pF)", (2 * 840, 2 * F("0.2")), (1680, F("0.4")), "1680 Ω and 0.4 pF")
holds("2 mm wire RC (ps), four times", (1680 * F("0.4e-12") * 10**12, F(672) / 168), (F(672), 4), "RC = 672 ps")
holds("length x3: R x3, C x3, RC x9", 3 * 3, 9, "nine times the RC")
t = marks("try-plot.svg")
for k, rr, tau_ps, shown in ((1, 1000, 50, "34.7"), (2, 2000, 100, "69.3"), (4, 4000, 200, "139")):
    holds(f"Try it, R1 = {k} kOhm: tau (ps)", F(rr) * C * 10**12, F(tau_ps), f"τ = {tau_ps} ps")
    want = r(tau_ps * half, 1) if k < 4 else r(tau_ps * half, 0)
    holds(f"Try it, R1 = {k} kOhm: halfway (ps)", want, shown, f"halfway at {'about ' if k == 4 else ''}{shown} ps")
    holds(f"drawer: Try it {k} kOhm mark", t[f"{k} kΩ"], (f"{shown} ps", "500 mV"))
holds("Q1 tau, 5 kOhm x 20 fF (ps)", 5000 * F(20, 10**15) * 10**12, F(100), "5000 Ω x 20 x 10^-15 F = 10^-10 s = 100 ps")
holds("Q1 wrong b, 5 kOhm x 20 pF (ns)", 5000 * F(20, 10**12) * 10**9, F(100), "100 ns")
holds("Q1 wrong c, 20 fF / 5 kOhm (s)", F(20, 10**15) / 5000, F(4, 10**18), "4 x 10^-18 s")
holds("Q2 after 1 and 3 tau (V)", (r(v[1], 2), r(v[3], 2)), ("0.63", "0.95"), "about 0.63 V, and about 0.95 V after 3 τ")
holds("Q3 halfway at tau = 40 ps (ps)", r(40 * half, 1), "27.7", "40 ps x 0.693 = 27.7 ps")
holds("Q3 wrong a, tau / 2 (ps)", F(40) / 2, 20, "20 ps")
holds("Q3 wrong c, 2.2 tau (ps)", F("2.2") * 40, 88, "2.2 τ = 88 ps")
holds("Q4 30 ps x 9 (ps), wrong a 30 x 3", (30 * 9, 30 * 3), (270, 90), "9 x 30 ps = 270 ps", "90 ps")
holds("Q5 discharge after one tau (V)", r(exp(-1), 2), "0.37", "e^-1 ≈ 0.37 V", "1.0 - 0.63 = 0.37 V")
holds("Q6 L x2, A / 2: R x", F(2) / F(1, 2), 4, "R grows 2 x 2 = 4 times")
print("all hold")
```
