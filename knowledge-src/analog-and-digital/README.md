# A signal is a voltage: analog and digital: sources and runs

Not deployed. What the pictures and code on /knowledge/analog-and-digital/ are made from (council record 2026-12-07,
C10 and C17; `knowledge-src/README.md` has the commands). A lesson's folder is one of two kinds:

- Drawings only: `run.toml` holds only `[[picture]]` entries, each drawn by `scripts/knowledge_draw.py`
  from data alone (`python3 scripts/knowledge_draw.py folder knowledge-src/analog-and-digital --check`). No Verilog,
  no `run-record.json`; `scripts/knowledge_record.py` is never run on it.
- A recorded run: Verilog files byte-identical to the page's snippets, `run.toml` with the inputs, the
  steps and the pictures, the run record `knowledge_record.py` writes, and the pictures drawn from it.

Either way every drawn file is pasted into the page byte for byte (tests/test_knowledge_lesson_anatomy.py
checks it).

This folder is drawings only: no simulator run applies to this lesson (blueprint row ec-06, "Recorded run:
none"). Every curve is computed by `knowledge_draw.py plot` from the equations in the TOML files, never drawn
by hand, and every picture says "Drawn to explain; not a simulation run".

- `signal.toml`: the central picture's voltage on one wire, a fixed sum of two sines over 12 ms (our own
  choice, picked so that all six samples land on whole twelfths of a turn of both sines and so are exact), the
  dashed 0.5 V line and a `[[read]]` row that reads the six samples against it. Drawn as `signal-plot.svg`, the
  predict answer, hidden until the first Next.
- `signal-q.toml`: the same voltage and line with no read row and one `[[mark]]` at 3 ms, labelled `?`, which
  the drawer writes as `?: 620 mV`. Drawn as `signal-q-plot.svg`, the predict question.
- `copies.toml`: the second view, in Try it: two `steps` series, an analog chain and a digital chain starting
  at 0.40 V, each wire adding 0.03 V, with one read row each for stages 1 to 5. Drawn as `copies-plot.svg`.

## The recomputation

Every number on the page is recomputed below, independently of the drawer: the sines by hand with exact
fractions at the samples (and in floating point on a fine grid for the curve's range), the reads with the
lesson's rule (at or above the line reads 1), the copies, the misconception's voltages, the worked example,
stop 5's binary number and every quiz answer with the numbers its wrong options come from. The drawer's own
sample values and reads are then read from the committed SVGs and compared. Each number is also looked up in
the page as it is written there. Run from the repository root:

```
python3 - <<'X'
import re; s = open("knowledge-src/analog-and-digital/README.md").read()
exec(re.search(r"```python\n(.*?)```", s, re.S).group(1))
X
```

It exits 0 and prints one line per check when everything holds; any mismatch raises.

```python
from fractions import Fraction as F
import html, math, re
PAGE = open("site/knowledge/analog-and-digital/index.html", encoding="utf-8").read()
TEXT = html.unescape(re.sub(r"<sup>(-?\d+)</sup>", r"^\1", PAGE)).replace("×", "x")
SVG = {k: open(f"knowledge-src/analog-and-digital/{k}-plot.svg", encoding="utf-8").read()
       for k in ("signal", "signal-q", "copies")}
N = 0


def holds(what, got, want, *on_page):
    global N
    assert got == want, (what, got, want)
    for text in on_page:
        assert text in TEXT, (what, "not on the page as", text)
    N += 1
    print("holds:", what, "=", want, "| on the page as", " / ".join(on_page) if on_page else "(not printed)")


def bit(v, line=F(1, 2)):  # the lesson's rule: at or above the line reads 1, below it 0
    return 1 if v >= line else 0


def mv(v):  # the drawer's label for an exact voltage under 1 V, as in "620 mV"
    return f"{int(v * 1000)} mV"


VDD = F("1.0")
LINE = VDD / 2
holds("the line is half the 1.0 V supply (V)", LINE, F(1, 2), "dividing line at half the supply, 0.5 V", "VDD is 1.0 V")

# The central voltage: v(t) = 0.47 + 0.42 sin(30 t + 60) + 0.06 sin(60 t + 90), t in ms, angles in degrees.
SIN = {0: F(0), 30: F(1, 2), 90: F(1), 150: F(1, 2), 180: F(0), 210: F(-1, 2), 270: F(-1), 330: F(-1, 2)}


def v_exact(t_ms):
    return F("0.47") + F("0.42") * SIN[(30 * t_ms + 60) % 360] + F("0.06") * SIN[(60 * t_ms + 90) % 360]


def v_float(t_ms):
    return 0.47 + 0.42 * math.sin(math.radians(30 * t_ms + 60)) + 0.06 * math.sin(math.radians(60 * t_ms + 90))


toml = open("knowledge-src/analog-and-digital/signal.toml").read()
for key, want in (("offset", "0.47"), ("amplitude", "[0.42, 0.06]"), ("period", "[12e-3, 6e-3]"), ("phase", "[60, 90]")):
    assert f"{key} = {want}" in toml, key
TIMES = [1, 3, 5, 7, 9, 11]
VALUES = [v_exact(t) for t in TIMES]
holds("the six samples (V)", VALUES, [F("0.92"), F("0.62"), F("0.29"), F("0.08"), F("0.20"), F("0.71")],
      "0.92, 0.62, 0.29, 0.08, 0.20 and 0.71 V")
for t, v in zip(TIMES, VALUES):
    assert abs(v_float(t) - float(v)) < 1e-12, (t, v)
holds("their bits against the 0.5 V line", [bit(v) for v in VALUES], [1, 1, 0, 0, 0, 1],
      "0.92 V and 0.62 V read 1, then 0.29, 0.08 and 0.20 V read 0, then 0.71 V reads 1")
got = re.findall(r'data-at="(\d+) ms" data-value="(\d+) mV" data-read="(\d)"', SVG["signal"])
holds("the drawer's samples and reads", got, [(str(t), mv(v)[:-3], str(bit(v))) for t, v in zip(TIMES, VALUES)])
holds("three samples read 1 and three read 0", ([bit(v) for v in VALUES].count(1), [bit(v) for v in VALUES].count(0)),
      (3, 3), "Three different voltages are each read as 1, and three as 0")
holds("the marked sample at 3 ms (V)", v_exact(3), F("0.62"), "The marked sample, at 3 ms, is 0.62 V")
holds("the drawer's mark", re.findall(r">(\?: \d+ mV)<", SVG["signal-q"]), ["?: 620 mV"])
holds("the marked sample's bit", bit(v_exact(3)), 1, "The receiver reads 1. 0.62 V is above the 0.5 V line")
grid = [v_float(12 * k / 12000) for k in range(12001)]
holds("the curve stays between 0 V and 1 V (min, max to 3 places)", (round(min(grid), 3), round(max(grid), 3)),
      (0.064, 0.93))
assert 0 < min(grid) and max(grid) < 1
holds("the plot spans 12 ms", F("12e-3"), F(12, 1000), "over 12 ms")

# The misconception: a logic level is a range.
holds("0.94 V and 0.88 V on a 1.0 V chip", (bit(F("0.94")), bit(F("0.88"))), (1, 1), "0.94 V and one at 0.88 V are both 1")
holds("0.05 V and 0.12 V", (bit(F("0.05")), bit(F("0.12"))), (0, 0), "0.05 V and 0.12 V are both 0")
holds("0.499 V and 0.501 V sit either side of the line", (bit(F("0.499")), bit(F("0.501"))), (0, 1), "0.499 V or 0.501 V")

# Go deeper, stop 2: 2^N voltages for N bits.
holds("2 bits need 4 voltages", 2 ** 2, 4, "4 for 2 bits")
holds("10 bits need 1,024 voltages", 2 ** 10, 1024, "1,024 for 10 bits")
gap = VDD / (2 ** 10 - 1)
holds("1,024 voltages over 0 to 1.0 V are about 1 mV apart (mV, to 2 places)", round(float(gap) * 1000, 2), 0.98,
      "sit about 1 mV apart")

# Copies: 0.40 V through five stages, each wire adding 0.03 V.
START, ERR = F("0.40"), F("0.03")
analog = [START + k * ERR for k in range(6)]
holds("analog chain (V)", analog, [F(x) for x in ("0.40", "0.43", "0.46", "0.49", "0.52", "0.55")],
      "0.43, 0.46, 0.49, 0.52, then 0.55 V", "0.40 + 5 x 0.03 = 0.55 V")
holds("analog error after five stages (V)", analog[5] - START, F("0.15"), "0.15 V wrong", "0.15 V too high",
      "0.15 V from where it started")
holds("stage 3 is 0.01 V below the line (V)", LINE - analog[3], F("0.01"), "0.49 V, only 0.01 V below the line")
holds("analog reads at stages 1 to 5", [bit(v) for v in analog[1:]], [0, 0, 0, 1, 1], "0.52 V, above the line")
digital = [START]
sent = START
for k in range(1, 6):
    received = sent + ERR
    digital.append(received)
    sent = VDD if bit(received) else F(0)  # a digital stage sends a fresh full level
holds("digital chain (V)", digital, [F(x) for x in ("0.40", "0.43", "0.03", "0.03", "0.03", "0.03")],
      "stage 1 receives 0.43 V, reads 0 and sends 0 V", "0 + 0.03 = 0.03 V")
holds("digital reads at stages 1 to 5", [bit(v) for v in digital[1:]], [0, 0, 0, 0, 0])
drawn = {}
for part in SVG["copies"].split('<g class="kd-pl-read"')[1:]:
    name = re.search(r'data-series="(\w+)"', part).group(1)
    drawn[name] = re.findall(r'data-at="(\d) stage" data-value="(\d+) mV" data-read="(\d)"', part)
holds("the drawer's analog reads", drawn["analog"],
      [(str(k), mv(analog[k])[:-3], str(bit(analog[k]))) for k in range(1, 6)])
holds("the drawer's digital reads", drawn["digital"],
      [(str(k), mv(digital[k])[:-3], str(bit(digital[k]))) for k in range(1, 6)])
toml = open("knowledge-src/analog-and-digital/copies.toml").read()
assert "level = [0.40, 0.43, 0.46, 0.49, 0.52, 0.55]" in toml and "level = [0.40, 0.43, 0.03, 0.03, 0.03, 0.03]" in toml

# Worked example.
WS = [F("0.12"), F("0.47"), F("0.53"), F("0.91")]
holds("worked samples' bits", [bit(v) for v in WS], [0, 0, 1, 1], "samples 0.12, 0.47, 0.53 and 0.91 V")
holds("0.47 and 0.53 V are 0.06 V apart", WS[2] - WS[1], F("0.06"), "only 0.06 V apart")
holds("0.53 and 0.91 V are 0.38 V apart", WS[3] - WS[2], F("0.38"), "0.38 V apart")
holds("the first digital stage receives (V)", START + ERR, F("0.43"), "0.40 + 0.03 = 0.43 V")

# Stop 5: four wires.
holds("1011 in binary", 8 * 1 + 4 * 0 + 2 * 1 + 1 * 1, int("1011", 2), "8 + 2 + 1 = 11")
holds("four wires have 16 patterns, 0 to 15", (2 ** 4, 2 ** 4 - 1), (16, 15), "= 16 patterns, the numbers 0 to 15")

# Check yourself.
holds("Q1: 0.71 V against 0.5 V", bit(F("0.71")), 1, "A sample is 0.71 V")
holds("Q2: 0.94 V on a 1.0 V chip", bit(F("0.94")), 1, "an output sits at 0.94 V")
holds("Q3: analog 0.20 V after four wires of 0.05 V (V)", F("0.20") + 4 * F("0.05"), F("0.40"),
      "0.20 + 4 x 0.05 = 0.40 V")
holds("Q3 option b: one wire only (V)", F("0.20") + F("0.05"), F("0.25"), "0.25 V counts only one wire")
holds("Q3 option b: four wires add (V)", 4 * F("0.05"), F("0.20"), "4 x 0.05 = 0.20 V")
holds("Q3: the digital 0 receives at most 0.05 V, still read 0", bit(F("0.05")), 0, "at most one wire's 0.05 V")
tau = F(4000) * F(25, 10 ** 15)
holds("Q6: 4 kOhm x 25 fF (s)", tau, F(1, 10 ** 10), "4 x 10^3 Ω x 25 x 10^-15 F = 100 x 10^-12 s = 100 ps")
holds("Q6 option b: kilo x femto is pico", F(10 ** 3) * F(1, 10 ** 15), F(1, 10 ** 12), "10^3 x 10^-15 is 10^-12")
holds("Q6 option c: 25 / 4", F(25, 4), F("6.25"), "6.25 is 25 / 4")
print(N, "checks; all hold")
```
