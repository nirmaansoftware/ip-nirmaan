# Capacitors store charge: sources and runs

Not deployed. What the pictures and code on /knowledge/capacitors/ are made from (council record 2026-12-07,
C10 and C17; `knowledge-src/README.md` has the commands). A lesson's folder is one of two kinds:

- Drawings only: `run.toml` holds only `[[picture]]` entries, each drawn by `scripts/knowledge_draw.py`
  from data alone (`python3 scripts/knowledge_draw.py folder knowledge-src/capacitors --check`). No Verilog,
  no `run-record.json`; `scripts/knowledge_record.py` is never run on it.
- A recorded run: Verilog files byte-identical to the page's snippets, `run.toml` with the inputs, the
  steps and the pictures, the run record `knowledge_record.py` writes, and the pictures drawn from it.

Either way every drawn file is pasted into the page byte for byte (tests/test_knowledge_lesson_anatomy.py
checks it).

This folder is drawings only: no simulator run applies to this lesson (blueprint row ec-03, "Recorded run:
none"). `fill.toml` is the central circuit: a 1.0 V source V1, switch S1, a 10 kOhm resistor R1 and a 2 fF
capacitor C1, in three stored states (the moment S1 closes, with C1 still empty, given as `stored = 0`;
much later, C1 at 1 V, `stored = 1.0`; S1 open again). `knowledge_draw.py schematic` solves each state
exactly at build time; `fill-schematic.svg` shows voltages and currents only, no charge, because the charge
is the predict question. `qv.toml` is the answer: charge against voltage for 2 fF and 4 fF (`line` model),
with marks at 0.5 V and 1 V on the 2 fF line; `qv-plot.svg` is hidden until the first Next. `plates.toml` is
Try it: a 1.0 V source across C1, whose capacitance the drawer computes from `kappa`, `area` and `gap`
(C = kappa x 8.85e-12 x area / gap, K13) in four states; `plates-schematic.svg` labels C and Q.

## The recomputation

Every number on the page is recomputed below with exact fractions, independently of the drawers: the
circuit's currents and voltages by hand (one loop; a capacitor with no charge is at 0 V, a charged one with
no current through R1 is at the source's voltage), C = kappa x eps0 x area / gap with the course's teaching
value eps0 = 8.85 x 10^-12 F/m (K13: 0.0885 pF per cm), Q = C x V, the electron count with the teaching
constant 1.6 x 10^-19 C (K1), every worked number, stop number and quiz answer (and the numbers its wrong
options come from). Each drawn value is read from the committed drawings and compared, and each number is
looked up in the page as it is written there. Run from the repository root:

```
python3 - <<'X'
import re; s = open("knowledge-src/capacitors/README.md").read()
exec(re.search(r"```python\n(.*?)```", s, re.S).group(1))
X
```

It exits 0 and prints one line per number when everything holds; any mismatch raises.

```python
from fractions import Fraction as F
import html, re
PAGE = open("site/knowledge/capacitors/index.html", encoding="utf-8").read()
TEXT = html.unescape(re.sub(r"<sup>(-?\d+)</sup>", r"^\1", PAGE)).replace("×", "x").replace("−", "-")
DIR = "knowledge-src/capacitors/"
EPS0 = F("8.85e-12")  # F/m, the course's teaching value (K13: 0.0885 pF per cm)
E = F("1.6e-19")  # C per electron, the course's teaching constant (K1)


def holds(what, got, want, *on_page):
    assert got == want, (what, got, want)
    for text in on_page:
        assert text in TEXT, (what, "not on the page as", text)
    print("holds:", what, "=", want, "| on the page as", " / ".join(on_page) if on_page else "(not printed)")


def states(svg, cls):
    """The text of each stored state of a committed drawing, in order."""
    s = open(DIR + svg, encoding="utf-8").read()
    assert s in PAGE, (svg, "not pasted byte for byte")
    groups = re.split(rf'<g class="{cls}"', s)[1:]
    return [[html.unescape(t) for t in re.findall(r"<text[^>]*>([^<]*)</text>", g)] for g in groups]


# The central circuit: V1 1.0 V, R1 10 kOhm, C1 2 fF.
V, R, C1 = F("1.0"), F(10000), F("2e-15")
fill = states("fill-schematic.svg", "kd-sch-state")
i0 = (V - 0) / R  # the moment S1 closes: C1 still at 0 V, the whole 1 V across R1
holds("current the moment S1 closes, 1 V / 10 kOhm (A)", i0, F(1, 10**4), "100 µA flows through R1 into C1")
holds("drawer, state 1: three readings of 100 µA (V1, R1, C1)", fill[0].count("I = 100 µA"), 3)
holds("drawer, state 1: C1 still at 0 V", "0 V" in fill[0], True, "C1 is still at 0 V")
i1 = (V - V) / R  # much later: C1 at 1 V, nothing across R1
holds("current, C1 charged (A)", i1, 0, "no current flows")
holds("drawer, state 2: no current anywhere", fill[1].count("I = 0 A"), 3)
holds("drawer, state 3: S1 open, C1 still at 1 V, no current", (fill[2].count("I = 0 A"), fill[2].count("1 V") >= 2), (3, True))
holds("drawer captions", [s[0] for s in fill], ["1. The moment S1 closes", "2. Much later: C1 at 1 V", "3. S1 open again"])
q = C1 * V
holds("C1's charge at 1 V (C)", q, F(2, 10**15), "2 fF x 1 V = 2 fC", "holds 2 fC")
holds("C1's charge at 0.5 V (C)", C1 * F("0.5"), F(1, 10**15), "charged to 0.5 V it would hold 1 fC")
holds("4 fF at 1 V (C)", F("4e-15") * V, F(4, 10**15), "4 fC at 1 V")
marks = re.findall(r'data-label="([^"]*)" data-at="([^"]*)" data-value="([^"]*)"', open(DIR + "qv-plot.svg").read())
holds("plot marks", marks, [("0.5 V", "500 mV", "1 fC"), ("1 V", "1 V", "2 fC")])
holds("plot caption", "Drawn to explain; not a simulation run" in PAGE, True)

# Stops 2 and 3, and Try it: C = kappa x eps0 x area / gap, Q = C x 1 V.
holds("eps0 from K13's 0.0885 pF per cm (F/m)", F("0.0885e-12") * 100, EPS0, "8.85 x 10^-12 F/m")
base = dict(kappa=F(1), area=F("1e-10"), gap=F("1e-7"))
plates = [base, {**base, "area": F("2e-10")}, {**base, "gap": F("5e-8")}, {**base, "kappa": F("3.8")}]
want = ["8.85 fF", "17.7 fF", "17.7 fF", "33.6 fF"]
drawn = states("plates-schematic.svg", "kd-sch-state")
for n, (p, w) in enumerate(zip(plates, want)):
    c = p["kappa"] * EPS0 * p["area"] / p["gap"]
    shown = format(float(c * 10**15), ".3g") + " fF"
    holds(f"Try it state {n + 1}: C (to 3 figures)", shown, w, w)
    holds(f"drawer, Try it state {n + 1}: C and Q", ("C1 " + w in drawn[n], "Q = " + w.replace("F", "C") in drawn[n]), (True, True),
          w.replace("F", "C"))
holds("Try it state 1, exact (F)", F(1) * EPS0 * F("1e-10") / F("1e-7"), F("8.85e-15"), "C1 is 8.85 fF")
holds("area 100 µm^2 in m^2", F(10) ** -6 * F(10) ** -6 * 100, F("1e-10"), "100 µm^2")
holds("Try it state 4 over state 1", F("3.8"), F("3.8"), "about 33.6 fF and 33.6 fC, 3.8 times as much")

# Stop 4 and the worked example.
holds("worked example electrons, 2 fC / 1.6e-19 C", q / E, F(12500), "= 12,500", "about 12,500 extra electrons")
i = C1 * F("1.0") / F("20e-12")
holds("worked example current, 2 fF x 1.0 V / 20 ps (A)", i, F(1, 10**4), "= 10^-4 A = 0.1 mA")
c_air = F("1.0006") * EPS0 * F("1e-6") / F("1e-6")
holds("worked example plates, air (F)", c_air, F("8.85531e-12"))
holds("printed exactly, then about 8.86 pF", (c_air * 10**12, format(float(c_air * 10**12), ".3g")),
      (F("8.85531"), "8.86"), "= 8.85531 x 10^-12 F, about 8.86 pF")
holds("K13's practical form, 0.0885 x K x A(cm^2) / d(cm) (pF)", F("0.0885") * F("1.0006") * F("0.01") / F("1e-4"), c_air * 10**12)
c_vac = EPS0 * F("1e-6") / F("1e-6")
holds("plates in a vacuum (F)", c_vac, F("8.85e-12"), "gives 8.85 pF")
holds("air over vacuum is under 0.1% more", (c_air - c_vac) / c_vac < F(1, 1000), True, "under 0.1% less")
holds("half the gap (pF, 3 figures)", format(float(2 * c_air * 10**12), ".3g"), "17.7", "about 17.7 pF")

holds("Try it: twice 100 µm^2, half 0.1 µm", (2 * 100, F("0.1") / 2), (200, F("0.05")), "200 µm^2", "0.05 µm")
holds("1 mm^2 in m^2, 1 µm in m", (F(1, 10**3) ** 2, F(1, 10**6)), (F(1, 10**6), F(1, 10**6)), "1 mm^2 (10^-6 m^2)", "1 µm (10^-6 m)")
holds("10 kOhm in ohm", 10 * 1000, R, "10 kΩ, ten thousand ohms")

# Warm-up and Check yourself.
holds("warm-up, 2 mA x 3 µs (C)", F(2, 10**3) * F(3, 10**6), F(6, 10**9), "= 6 x 10^-9 C = 6 nC")
holds("Q1, 5 fF x 0.8 V (fC)", 5 * F("0.8"), F(4), "5 fF x 0.8 V = 4 fC")
holds("Q1 wrong b, 5 / 0.8", 5 / F("0.8"), F("6.25"), "6.25 fC")
holds("Q1 wrong c, 5 + 0.8", 5 + F("0.8"), F("5.8"), "5.8 fC")
holds("Q2, 3 pC / 1.5 V (pF)", 3 / F("1.5"), F(2), "3 pC / 1.5 V = 2 pF")
holds("Q2 wrong a, 3 x 1.5", 3 * F("1.5"), F("4.5"), "4.5 pF")
holds("Q2 wrong c, 1.5 / 3", F("1.5") / 3, F("0.5"), "0.5 pF")
holds("Q3, twice the area over half the gap", F(2) / F(1, 2), F(4), "2 x 2 = 4")
t = F("10e-15") * 1 / F("1e-4")
holds("Q4, 10 fF x 1 V / 0.1 mA (s)", t, F(1, 10**10), "= 10^-10 s = 100 ps")
holds("Q4 wrong c, 1 ps is a hundredth of it", t / F(1, 10**12), F(100), "1 ps")
holds("Q6, 4 mA x 5 s (mC)", 4 * 5, 20, "4 mA x 5 s = 20 mC")
holds("Q6 wrong a, 4 / 5", F(4, 5), F("0.8"), "0.8 mC")
print("all hold")
```
