# Power and energy: where the heat comes from: sources and runs

Not deployed. What the pictures and code on /knowledge/power-and-energy/ are made from (council record 2026-12-07,
C10 and C17; `knowledge-src/README.md` has the commands). A lesson's folder is one of two kinds:

- Drawings only: `run.toml` holds only `[[picture]]` entries, each drawn by `scripts/knowledge_draw.py`
  from data alone (`python3 scripts/knowledge_draw.py folder knowledge-src/power-and-energy --check`). No Verilog,
  no `run-record.json`; `scripts/knowledge_record.py` is never run on it.
- A recorded run: Verilog files byte-identical to the page's snippets, `run.toml` with the inputs, the
  steps and the pictures, the run record `knowledge_record.py` writes, and the pictures drawn from it.

Either way every drawn file is pasted into the page byte for byte (tests/test_knowledge_lesson_anatomy.py
checks it).

This folder is drawings only: no simulator run applies to this lesson (blueprint row ec-05, "Recorded run:
none"). `cycle.toml` is the circuit (our own teaching values: V1 1.0 V, R1 and R2 5 kilohm, C1 2 fF), drawn
with `solve = false` while it charges (S1 closed, S2 open): `cycle-schematic.svg`. `charge.toml` and
`charge-2r.toml` are the energy plots, drawn by `knowledge_draw.py plot` with its `rc` model (quantities
`supply-energy`, `stored-energy` and `heat`) for R1 = 5 kilohm and 10 kilohm: `charge-plot.svg` is the
predict question in the central picture and `charge-2r-plot.svg` its answer (hidden until the first Next).

## The recomputation

Every number on the page is recomputed below, independently of the drawer: the energies of charging a
capacitor from their closed forms (supply C V^2 (1 - e^(-t/RC)), stored C V^2 (1 - e^(-t/RC))^2 / 2, and
their difference, the heat, C V^2 (1 - e^(-2t/RC)) / 2), every point of the plots' curves read back from
the SVG's own axes, the marks, and each worked number, stop number and quiz answer (and the numbers its
wrong options come from) with exact fractions. Each number is also looked up in the page as written. Run
from the repository root:

```
python3 - <<'X'
import re; s = open("knowledge-src/power-and-energy/README.md").read()
exec(re.search(r"```python\n(.*?)```", s, re.S).group(1))
X
```

It exits 0 and prints one line per number when everything holds; any mismatch raises.

```python
from fractions import Fraction as F
import html, math, re
SRC = "knowledge-src/power-and-energy/"
PAGE = open("site/knowledge/power-and-energy/index.html", encoding="utf-8").read()
TEXT = html.unescape(re.sub(r"<sup>(-?\d+)</sup>", r"^\1", PAGE)).replace("×", "x").replace("−", "-")


def holds(what, got, want, *on_page):
    assert got == want, (what, got, want)
    for text in on_page:
        assert text in TEXT, (what, "not on the page as", text)
    print("holds:", what, "=", want, "| on the page as", " / ".join(on_page) if on_page else "(not printed)")


def near(what, got, want, rel, *on_page):
    assert abs(got - want) <= rel * abs(want), (what, got, want)
    holds(what, True, True, *on_page)


V, C, R = F(1), F(2, 10**15), F(5000)
tau = R * C
holds("tau = 5 kOhm x 2 fF (s)", tau, F(10, 10**12), "5 kΩ x 2 fF = 10 ps")
holds("tau with R1 doubled (s)", 2 * R * C, F(20, 10**12), "doubles τ to 20 ps")
holds("charge Q = C V (C)", C * V, F(2, 10**15), "Q = C x V = 2 fC")
holds("energy from V1, Q V (J)", C * V * V, F(2, 10**15), "V1 gives Q x V = 2 fJ", "V1 gives 2 fJ")
holds("stored, C V^2 / 2 (J)", C * V * V / 2, F(1, 10**15), "C1 stores 1 fJ", "C1 keeps 1 fJ")
holds("heat while charging, C V^2 - C V^2 / 2 (J)", C * V * V - C * V * V / 2, F(1, 10**15), "R1 gives off 1 fJ as heat")
holds("one full cycle from V1 and as heat (J)", C * V * V, F(2, 10**15), "took 2 fJ from V1")


def supply(t, r): return float(C * V * V) * (1 - math.exp(-t / float(r * C)))
def stored(t, r): return float(C * V * V) / 2 * (1 - math.exp(-t / float(r * C))) ** 2
def heat(t, r): return float(C * V * V) / 2 * (1 - math.exp(-2 * t / float(r * C)))


for r in (R, 2 * R):  # the heat as written is the supply less the stored, at every time
    for k in range(101):
        t = k * 1e-12
        assert abs(supply(t, r) - stored(t, r) - heat(t, r)) < 1e-30
print("holds: heat = given - stored, closed forms agree at 0 to 100 ps for both R1")
t9 = float(R * C) / 2 * math.log(10)  # heat = 0.9 fJ: 1 - e^(-2t/RC) = 0.9
near("heat reaches 0.9 fJ, R1 = 5 kOhm (s)", t9, 11.51e-12, 1e-3, "not about 11.5 ps")
near("heat reaches 0.9 fJ, R1 = 10 kOhm (s)", 2 * t9, 23.03e-12, 1e-3, "0.9 fJ at about 23 ps")
near("heat at 100 ps, 10 kOhm, rounds to 1 fJ (J)", heat(100e-12, 2 * R), 1e-15, 1e-4, "Still 1 fJ")
near("given at 100 ps, 10 kOhm, still heading for 2 fJ (J)", supply(100e-12, 2 * R), 1.9865e-15, 1e-4)

for name, r, label in (("charge-plot.svg", R, "11.5 ps"), ("charge-2r-plot.svg", 2 * R, "23 ps")):
    svg = open(SRC + name, encoding="utf-8").read()
    assert svg in PAGE, (name, "not pasted byte for byte")
    x0, y_top, y0, x1 = map(float, re.search(r'kd-pl-axis" d="M([\d.]+) ([\d.]+)V([\d.]+)H([\d.]+)"', svg).groups())
    for series, f in (("supply", supply), ("stored", stored), ("heat", heat)):
        pts = re.search(rf'data-series="{series}".*?points="([^"]+)"', svg).group(1).split()
        for p in pts:
            x, y = map(float, p.split(","))
            t = (x - x0) / (x1 - x0) * 100e-12
            want = y0 - f(t, r) / 2e-15 * (y0 - y_top)
            assert abs(y - want) <= 0.051, (name, series, p, want)
        print(f"holds: {name} {series}: {len(pts)} points within 0.05 units of the closed form")
    mark = re.search(r'data-label="0.9 fJ" data-at="([^"]+)"', svg).group(1)
    holds(f"{name} mark, heat at 0.9 fJ", mark, label)

holds("1 fJ in J", F(1, 10**15), F(10) ** -15, "1 fJ, a femtojoule, is 10^-15 J")
holds("warm-up, 4 fF x 1.0 V (C)", F(4, 10**15) * 1, F(4, 10**15), "4 fF x 1.0 V = 4 fC")
I = F(1) / 2000
holds("stop 2 current, 1.0 V / 2 kOhm (A)", I, F(5, 10**4), "I = 0.5 mA")
holds("stop 2 power, V x I (W)", 1 * I, F(5, 10**4), "P = 1.0 V x 0.5 mA = 0.5 mW")
holds("stop 2 power, V^2 / R (W)", F(1) / 2000, 1 * I, "V^2 / R = 1 / 2000 W gives the same")
holds("stop 2, double V: (2V)^2 / R over V^2 / R", (F(2) ** 2 / 2000) / (F(1) / 2000), 4, "the power grows four times")
holds("1 GHz in cycles per second", F(10) ** 9, 10**9, "1 GHz is 10^9 cycles")
holds("go deeper: two switches at C V^2 / 2 each", 2 * (C * V * V / 2), C * V * V, "2 x C x V^2 / 2 = C x V^2")
alpha = F(1, 10)
holds("C11's count: 2 alpha switches per cycle at C V^2 / 2 equals alpha C V^2", 2 * alpha * C * V * V / 2, alpha * C * V * V)
holds("worked 1, energy in an hour (J)", F(5, 10**4) * 3600, F(18, 10), "0.5 x 10^-3 W x 3600 s = 1.8 J")
holds("worked 2, per charge (J)", C * V * V, F(2, 10**15), "C x V^2 = 2 fJ")
Pn = alpha * C * V * V * 10**9
holds("worked 3, node power (W)", Pn, F(2, 10**7), "= 0.2 µW")
holds("worked 4, 10^8 nodes (W)", Pn * 10**8, 20, "= 20 W")
holds("worked 4, at 0.5 V (W)", alpha * C * F(1, 2) ** 2 * 10**9 * 10**8, 5, "a quarter, 5 W")
holds("worked 5, leakage 10^8 x 10 nA x 1.0 V (W)", 10**8 * F(10, 10**9) * 1, 1, "= 1 W")
for v, f, node, total, words in ((F(1), 10**9, "0.2 µW", 20, "1.0 V, 1 GHz: 0.2 µW per node, 20 W"),
                                 (F(1), 5 * 10**8, "0.1 µW", 10, "1.0 V, 0.5 GHz: 0.1 µW per node, 10 W"),
                                 (F(1, 2), 10**9, "0.05 µW", 5, "0.5 V, 1 GHz: 0.05 µW per node, 5 W"),
                                 (F(1, 2), 5 * 10**8, "0.025 µW", F(5, 2), "0.5 V, 0.5 GHz: 0.025 µW per node, 2.5 W")):
    p = alpha * C * v * v * f
    holds(f"try it, {v} V at {f} Hz, node (µW)", p * 10**6, F(node.split()[0]), words)
    holds(f"try it, {v} V at {f} Hz, 10^8 nodes (W)", p * 10**8, total)
holds("try it, last over first", F(5, 2) / 20, F(1, 8), "An eighth of the power")
holds("Q1, 3 mA^2 x 200 Ohm (W)", F(3, 1000) ** 2 * 200, F(18, 10**4), "= 1.8 x 10^-3 W = 1.8 mW")
holds("Q1 wrong a, 3 mA x 200 Ohm is a voltage (V)", F(3, 1000) * 200, F(6, 10), "3 mA x 200 Ω = 0.6 V", "0.6 mW")
holds("Q1 wrong a, then x 3 mA (W)", F(6, 10) * F(3, 1000), F(18, 10**4), "0.6 V x 3 mA = 1.8 mW")
holds("Q1 wrong c, 3 mA / 200 Ohm (in W as written, µW)", F(3, 1000) / 200 * 10**6, 15, "15 µW")
C2, V2 = F(5, 10**15), F(8, 10)
holds("Q2 V^2 (V^2)", V2 ** 2, F(64, 100), "5 fF x 0.64 V^2 = 3.2 fJ")
holds("Q2 given (fJ)", C2 * V2 ** 2 * 10**15, F(32, 10), "3.2 fJ given, 1.6 fJ heat")
holds("Q2 heat and stored (fJ)", C2 * V2 ** 2 / 2 * 10**15, F(16, 10), "half, 1.6 fJ, is stored")
holds("Q2 wrong c, the charge C V (fC)", C2 * V2 * 10**15, 4, "5 fF x 0.8 V = 4 fC", "4 fC x 0.8 V = 3.2 fJ")
holds("Q3, (0.6 / 1.2)^2", (F(6, 10) / F(12, 10)) ** 2, F(1, 4), "(0.6 / 1.2)^2 = 1/4")
P4 = F(2, 10) * F(10, 10**15) * 1 * 5 * 10**8
holds("Q4, alpha C V^2 f (W)", P4, F(1, 10**6), "= 10^-6 W = 1 µW")
holds("Q4 wrong a, with C V^2 / 2 (µW)", P4 / 2 * 10**6, F(1, 2), "0.5 µW")
holds("Q4 wrong b, without alpha (µW)", P4 / F(2, 10) * 10**6, 5, "5 µW")
holds("Q4 wrong b, alpha 0.2 is a fifth", F(2, 10), F(1, 5), "a fifth of the cycles")
holds("Q6, 6 fF x 0.5 V (fC)", 6 * F(1, 2), 3, "6 fF x 0.5 V = 3 fC")
holds("Q6 wrong b, 6 / 0.5 (fC)", 6 / F(1, 2), 12, "12 fC")
holds("Q6 wrong c, 6 fF x 0.5^2 V^2 (fJ)", 6 * F(1, 2) ** 2, F(3, 2), "6 fF x (0.5 V)^2 = 1.5 fJ")
print("all hold")
```
