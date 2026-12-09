# Charge, voltage and current: sources and runs

Not deployed. What the pictures and code on /knowledge/charge-voltage-current/ are made from (council record 2026-12-07,
C10 and C17; `knowledge-src/README.md` has the commands). A lesson's folder is one of two kinds:

- Drawings only: `run.toml` holds only `[[picture]]` entries, each drawn by `scripts/knowledge_draw.py`
  from data alone (`python3 scripts/knowledge_draw.py folder knowledge-src/charge-voltage-current --check`). No Verilog,
  no `run-record.json`; `scripts/knowledge_record.py` is never run on it.
- A recorded run: Verilog files byte-identical to the page's snippets, `run.toml` with the inputs, the
  steps and the pictures, the run record `knowledge_record.py` writes, and the pictures drawn from it.

Either way every drawn file is pasted into the page byte for byte (tests/test_knowledge_lesson_anatomy.py
checks it).

This folder is drawings only: no simulator run applies to this lesson (blueprint row ec-01, "Recorded run:
none"). `loop.toml` is the central loop (ec-01's own example, as in `_example/loop.toml`): a 1.5 V source V1,
switch S1, a 500 ohm resistor R1 and ammeters A1 (before R1), A2 (after it) and A3 (on the return wire), with
two stored states, switch closed and switch open. `knowledge_draw.py schematic` solves both states exactly
at build time: `loop-schematic.svg` is the predict answer in the central picture (hidden until the first
Next) and `loop-schematic.html` is the same values as a table in Try it. `loop-blank.toml` is the same
circuit, switch closed, with `solve = false`, so no meter shows a reading: `loop-blank-schematic.svg` is the
predict question.

## The recomputation

Every number on the page is recomputed below with exact fractions, independently of the drawer: the loop's
current by hand (one loop, one resistor, ideal wires and meters: I = V / R), checked against the drawer's
committed table, and each worked number, stop number and quiz answer (and the numbers its wrong options
come from). The teaching constant is the blueprint's: one electron carries about 1.6 x 10^-19 C (K1). Each
number is also looked up in the page as it is written there. Run from the repository root:

```
python3 - <<'X'
import re; s = open("knowledge-src/charge-voltage-current/README.md").read()
exec(re.search(r"```python\n(.*?)```", s, re.S).group(1))
X
```

It exits 0 and prints one line per number when everything holds; any mismatch raises.

```python
from fractions import Fraction as F
import html, re
PAGE = open("site/knowledge/charge-voltage-current/index.html", encoding="utf-8").read()
TEXT = html.unescape(re.sub(r"<sup>(-?\d+)</sup>", r"^\1", PAGE)).replace("×", "x").replace("−", "-")
TABLE = open("knowledge-src/charge-voltage-current/loop-schematic.html", encoding="utf-8").read()
E = F("1.6e-19")  # C per electron, the course's teaching constant (K1: about 1.6 x 10^-19 C)


def holds(what, got, want, *on_page):
    assert got == want, (what, got, want)
    for text in on_page:
        assert text in TEXT, (what, "not on the page as", text)
    print("holds:", what, "=", want, "| on the page as", " / ".join(on_page) if on_page else "(not printed)")


def row(state, item):
    m = re.search(rf'<tr data-state="{state}" data-item="{item}">(.*?)</tr>', TABLE)
    return [html.unescape(c) for c in re.findall(r"<t[dh][^>]*>(.*?)</t[dh]>", m.group(1))] if m else None


V, R = F("1.5"), F(500)
I = V / R
holds("loop current, S1 closed, 1.5 V / 500 ohm (A)", I, F(3, 1000), "reads 3 mA")
for meter in ("A1", "A2", "A3"):
    holds(f"drawer's {meter}, closed", row(0, meter)[2], "3 mA")
    holds(f"drawer's {meter}, open", row(1, meter)[2], "0 A", f"{meter} reads 0 A")
holds("drawer's R1 current, closed", row(0, "R1")[3], "3 mA, a to q", "3 mA, a to q")
holds("drawer's V1 current inside the source, closed", row(0, "V1")[3], "3 mA, gnd to p")
holds("drawer's node p, closed and open", (row(0, "node p")[2], row(1, "node p")[2]), ("1.5 V", "1.5 V"))
holds("drawer's node s, open", row(1, "node s")[2], "0 V", "the wire after it is at 0 V")
holds("voltage across the open switch (V)", F("1.5") - 0, F("1.5"), "the whole 1.5 V is across the gap")
holds("electrons in 1 C", 1 / E, F(625 * 10**16), "6.25 x 10^18 electrons")
holds("1 mA in A", F(1, 1000), F(10)**-3, "1 mA = 10^-3 A")
holds("electrons per second at 3 mA", I / E, F(1875 * 10**13), "1.875 x 10^16 electrons")
holds("energy per coulomb across 1.5 V (J)", 1 * V, F("1.5"), "gains 1.5 J")
holds("P to R, 1.2 - 0.5 (V)", F("1.2") - F("0.5"), F("0.7"), "1.2 - 0.5 = 0.7 V")
q = I * 2
holds("worked example charge, 3 mA x 2 s (C)", q, F(6, 1000), "= 6 x 10^-3 C = 6 mC")
holds("worked example electrons", q / E, F(375 * 10**14), "3.75 x 10^16 electrons")
holds("worked example energy, 6 mC x 1.5 V (J)", q * V, F(9, 1000), "9 x 10^-3 J = 9 mJ")
holds("Q1 charge, 0.5 mA x 4 s (mC)", F("0.5") * 4, F(2), "0.5 mA x 4 s = 2 mC")
holds("Q1 wrong option a, 0.5 / 4 (mC)", F("0.5") / 4, F("0.125"), "0.125 mC")
holds("Q1 wrong option c, 2 mC in C is a thousandth of 2 C", F(2, 1000) * 1000, F(2), "2 C")
holds("Q2 energy, 3 C x 1.2 V (J)", 3 * F("1.2"), F("3.6"), "3 C x 1.2 V = 3.6 J")
holds("Q2 wrong option b, 3 / 1.2", 3 / F("1.2"), F("2.5"), "2.5 J")
holds("Q2 wrong option c, 3 + 1.2", 3 + F("1.2"), F("4.2"), "4.2 J")
holds("Q3 current after the lamp, one loop (A)", F("0.3"), F("0.3"), "0.3 A")
holds("Q5 voltage between X and Y (V)", F("0.8") - F("0.3"), F("0.5"), "0.8 - 0.3 = 0.5 V")
holds("Q5 wrong option a, 0.8 + 0.3", F("0.8") + F("0.3"), F("1.1"), "1.1 V")
holds("VDD in the course's examples (teaching model, V)", F("1.0"), F(1), "VDD is 1.0 V")
print("all hold")
```
