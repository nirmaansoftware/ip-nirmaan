# Resistance and Ohm's law: sources and runs

Not deployed. What the pictures and code on /knowledge/ohms-law/ are made from (council record 2026-12-07,
C10 and C17; `knowledge-src/README.md` has the commands). A lesson's folder is one of two kinds:

- Drawings only: `run.toml` holds only `[[picture]]` entries, each drawn by `scripts/knowledge_draw.py`
  from data alone (`python3 scripts/knowledge_draw.py folder knowledge-src/ohms-law --check`). No Verilog,
  no `run-record.json`; `scripts/knowledge_record.py` is never run on it.
- A recorded run: Verilog files byte-identical to the page's snippets, `run.toml` with the inputs, the
  steps and the pictures, the run record `knowledge_record.py` writes, and the pictures drawn from it.

Either way every drawn file is pasted into the page byte for byte (tests/test_knowledge_lesson_anatomy.py
checks it).

This folder is drawings only: no simulator run applies to this lesson (blueprint row ec-02, "Recorded run:
none"). `series.toml` is the central circuit (ec-02's own example): a 1.0 V source V1 across a 1 kohm resistor
R1 (top) and a 3 kohm resistor R2 (below it, down to ground) in series. `parallel.toml` puts the same parts
side by side, with an ammeter A1 on the wire both currents share. `knowledge_draw.py schematic` solves both
exactly at build time: `series-schematic.svg` is the predict answer in the central picture (hidden until the
first Next), `parallel-schematic.svg` is the second drawing there, and `series-schematic.html` and
`parallel-schematic.html` are the same values as tables in Try it. `series-blank.toml` is the series circuit
with `solve = false`, so no voltage or current shows: `series-blank-schematic.svg` is the predict question.

## The recomputation

Every number on the page is recomputed below with exact fractions, independently of the drawer: the series
current and middle voltage and the parallel currents by hand (ideal source, ideal wires, ohmic resistors),
checked against the drawer's committed tables, and each worked number, stop number and quiz answer (and the
numbers its wrong options come from). The wire uses the blueprint's teaching constant, copper's resistivity
1.68 x 10^-8 ohm metre at 20 degrees Celsius (Kuphaldt, chapter 12, gives 1.678 micro-ohm centimetres), and
the temperature note uses chapter 12's copper coefficient, 0.004041 per degree Celsius. Each number is also
looked up in the page as it is written there. Run from the repository root:

```
python3 - <<'X'
import re; s = open("knowledge-src/ohms-law/README.md").read()
exec(re.search(r"```python\n(.*?)```", s, re.S).group(1))
X
```

It exits 0 and prints one line per number when everything holds; any mismatch raises.

```python
from fractions import Fraction as F
import html, re
PAGE = open("site/knowledge/ohms-law/index.html", encoding="utf-8").read()
TEXT = html.unescape(re.sub(r"<sup>(-?\d+)</sup>", r"^\1", re.sub(r"</?sub>", "", PAGE)))
TEXT = TEXT.replace("×", "x").replace("−", "-")
TABLES = {k: open(f"knowledge-src/ohms-law/{k}-schematic.html", encoding="utf-8").read() for k in ("series", "parallel")}


def holds(what, got, want, *on_page):
    assert got == want, (what, got, want)
    for text in on_page:
        assert text in TEXT, (what, "not on the page as", text)
    print("holds:", what, "=", want, "| on the page as", " / ".join(on_page) if on_page else "(not printed)")


def cell(table, item, col):
    m = re.search(rf'<tr data-state="0" data-item="{item}">(.*?)</tr>', TABLES[table])
    return html.unescape(re.findall(r"<t[dh][^>]*>(.*?)</t[dh]>", m.group(1))[col])


def r3(x):  # to 3 significant figures, as the drawer and the page write such values
    return float(f"{float(x):.3g}")


V, R1, R2 = F("1.0"), F(1000), F(3000)
# Series
Rs = R1 + R2
Is = V / Rs
holds("series total resistance (ohm)", Rs, F(4000), "1 kΩ + 3 kΩ = 4 kΩ")
holds("series current (A)", Is, F(1, 4000), "1.0 V / 4 kΩ = 0.25 mA", "0.25 mA (250 µA)")
holds("drawer's series currents: V1, R1, R2", (cell("series", "V1", 3), cell("series", "R1", 3), cell("series", "R2", 3)),
      ("250 µA, gnd to p", "250 µA, top to mid", "250 µA, mid to bot"), "250 µA, top to mid")
holds("voltage across R1 (V)", Is * R1, F(1, 4), "0.25 mA x 1 kΩ = 0.25 V")
holds("voltage across R2, the middle node (V)", Is * R2, F(3, 4), "0.25 mA x 3 kΩ = 0.75 V", "0.75 V above ground")
holds("drawer's middle node", cell("series", "node mid", 2), "750 mV", "750 mV")
holds("KVL round the series loop (V)", V - Is * R1 - Is * R2, 0, "+1.0 - 0.25 - 0.75 = 0", "0.25 + 0.75 = 1.0 V")
holds("R2's share of the loop's resistance", R2 / Rs, F(3, 4), "three quarters")
holds("divider, 1.0 x 3k / 4k (V)", V * R2 / Rs, F(3, 4), "1.0 V x 3 kΩ / 4 kΩ = 0.75 V")
holds("divider swapped, 1.0 x 1k / 4k (V)", V * R1 / Rs, F(1, 4), "1.0 V x 1 kΩ / 4 kΩ = 0.25 V")
holds("the same pair on 2.0 V (V)", 2 * R2 / Rs, F(3, 2), "on 2.0 V the same pair gives 1.5 V")
holds("1.0 V / 1 k is not R1's series current", (V / R1, V / R1 == Is), (F(1, 1000), False), "1.0 V / 1 kΩ = 1 mA is not R1's current")
# Parallel
Rp = R1 * R2 / (R1 + R2)
holds("parallel total resistance (ohm)", Rp, F(750), "1 kΩ x 3 kΩ / 4 kΩ = 750 Ω")
holds("parallel, 1 / R = 1 / R1 + 1 / R2", 1 / Rp, 1 / R1 + 1 / R2, "1 / R = 1 / R1 + 1 / R2")
I1, I2, Ip = V / R1, V / R2, V / Rp
holds("parallel R1 current (A)", I1, F(1, 1000), "1.0 V / 1 kΩ = 1 mA")
holds("parallel R2 current (mA, 3 figures)", r3(I2 * 1000), 0.333, "1.0 V / 3 kΩ, about 0.333 mA", "0.333 mA (333 µA)")
holds("KCL at the top junction: R1 + R2 = A1 (A)", I1 + I2, Ip, "1.33 mA splits into R1's 1 mA and R2's 0.333 mA")
holds("parallel source current, exact (A)", Ip, F(4, 3000), "1.0 V / 750 Ω is 4/3 mA")
holds("parallel source current (mA, 3 figures)", r3(Ip * 1000), 1.33, "1.0 V / 750 Ω = 4/3 mA, about 1.33 mA", "A1 reads their sum, about 1.33 mA")
holds("drawer's parallel values: A1, V1, R1, R2",
      (cell("parallel", "A1", 2), cell("parallel", "V1", 3), cell("parallel", "R1", 3), cell("parallel", "R2", 3)),
      ("1.33 mA", "1.33 mA, gnd to p", "1 mA, top1 to bot1", "333 µA, top2 to bot2"))
holds("drawer's node p, both circuits", (cell("series", "node p", 2), cell("parallel", "node p", 2)), ("1 V", "1 V"))
holds("parallel total below the smallest", Rp < min(R1, R2), True, "less than R1's 1 kΩ")
holds("parallel current over series current", Ip / Is, F(16, 3), "more than five times the series current")
holds("current divider, R1 (mA)", Ip * Rp / R1 * 1000, F(1), "4/3 mA x 750 Ω / 1 kΩ = 1 mA")
holds("current divider, R2 (mA)", Ip * Rp / R2 * 1000, F(1, 3), "4/3 mA x 750 Ω / 3 kΩ = 1/3 mA, about 0.333 mA")
# The wire (teaching model, bulk copper at 20 degrees C)
RHO = F("1.68e-8")
A = F("0.1e-6") * F("0.2e-6")
holds("blueprint constant: Kuphaldt's 1.678 micro-ohm cm to 3 figures (ohm m)", r3(F("1.678e-6") / 100), 1.68e-8, "1.68 x 10^-8 Ω·m")
holds("wire cross-section (m^2)", A, F(2, 10**14), "0.2 x 10^-6 m = 2 x 10^-14 m²")
holds("1 mm wire resistance (ohm)", RHO * F(1, 1000) / A, F(840), "(2 x 10^-14 m²) = 840 Ω", "A copper wire 1 mm long of that size then has about 840 Ω")
holds("copper at 70 C over 20 C (3 figures)", r3(1 + F("0.004041") * 50), 1.2, "(1 + 0.004041 x 50), about 1.20", "about 20% more")
# Check yourself
holds("Q1 current, 2 V / 500 ohm (A)", 2 / F(500), F(4, 1000), "2 V / 500 Ω = 0.004 A = 4 mA")
holds("Q1 wrong option b, 500 / 2 (taken as mA)", F(500) / 2, F(250), "250 mA")
holds("Q2 resistance, 0.6 V / 0.2 mA (ohm)", F("0.6") / F("0.0002"), F(3000), "0.6 V / 0.0002 A = 3,000 Ω = 3 kΩ")
holds("Q2 wrong option a, 0.6 / 0.2", F("0.6") / F("0.2"), F(3), "3 Ω")
holds("Q2 wrong option c, 0.6 x 0.2", F("0.6") * F("0.2"), F("0.12"), "0.12 Ω")
holds("Q3 2k in parallel with 2k (ohm)", F(2000) * 2000 / (2000 + 2000), F(1000), "(2 kΩ + 2 kΩ) = 1 kΩ")
holds("Q3 wrong option a, 2k + 2k in series (ohm)", F(2000) + 2000, F(4000), "4 kΩ is the two in series")
holds("Q4 middle voltage, 1.2 x 2k / 4k (V)", F("1.2") * 2000 / 4000, F("0.6"), "1.2 V x 2 kΩ / 4 kΩ = 0.6 V")
holds("Q4 wrong option c, 1.2 V / 4k in mA", F("1.2") / 4000 * 1000, F("0.3"), "0.3 mA x 2 kΩ = 0.6 V")
holds("Q5 0.5 mm wire (ohm)", RHO * F("0.5e-3") / A, F(420), "(2 x 10^-14) = 420 Ω")
holds("Q5 is half the 1 mm wire", RHO * F("0.5e-3") / A * 2, RHO * F("1e-3") / A, "half its 840 Ω")
print("all hold")
```
