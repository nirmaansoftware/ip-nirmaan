# Noise, and why digital uses margins: sources and runs

Not deployed. What the pictures on /knowledge/noise-margins/ are made from (council record 2026-12-07,
C10 and C17; `knowledge-src/README.md` has the commands).

This folder is drawings only: `run.toml` holds only `[[picture]]` entries, each drawn by
`scripts/knowledge_draw.py plot` from data alone
(`python3 scripts/knowledge_draw.py folder knowledge-src/noise-margins --check`). No Verilog, no
`run-record.json`; `scripts/knowledge_record.py` is never run on it (blueprint row ec-07: "Recorded run:
none; the noise is a fixed sum of sines"). Every drawn file is pasted into the page byte for byte
(tests/test_knowledge_lesson_anatomy.py checks it).

- `levels.toml`, `levels-plot.svg`: the central picture's question. A 0, 1, 0 sent at VOL = 0.1 V and
  VOH = 0.9 V with no noise (`steps`), the lines VOL, VIL = 0.35 V, VIH = 0.65 V and VOH, and the
  forbidden zone between VIL and VIH. Teaching model, not a real logic family.
- `noise.toml`, `noise-plot.svg`: the central picture's answer and Try it. The same 0, 1, 0 (`steps`,
  hidden) plus one sine of noise with a 1 ns period (`sines`, hidden), added point by point (`sum`), read
  at 0.25, 0.75, 1.25, 1.75, 2.25 and 2.75 ns against VIL and VIH (`[[read]]`), in three stored states:
  0.1, 0.2 and 0.3 V of noise. The read times fall on the sine's peaks and troughs, so each sample is the
  worst point of its half bit.
- `edge.toml`, `edge-plot.svg`: stop 5. A 0 to 1.0 V step through an RC with τ = 100 ps (`rc`, 1 kΩ and
  100 fF, values not shown on the page), with the times it crosses VIL and VIH solved by the model's
  inverse (`[[mark]]` at a y).

## Every number on the page, recomputed

The script below works every number on the page out again, independently of the drawer, and checks it
against the drawings' own `data-` attributes and against the page text. Run it from the repository root:
`python3 - < <(sed -n '/^```python$/,/^```$/p' knowledge-src/noise-margins/README.md | sed '1d;$d')`.
It prints what holds and exits 0, or stops at the first number that does not.

```python
import math, re
from fractions import Fraction as F
from pathlib import Path

page = Path("site/knowledge/noise-margins/index.html").read_text(encoding="utf-8")
src = Path("knowledge-src/noise-margins")
VOL, VIL, VIH, VOH = F("0.1"), F("0.35"), F("0.65"), F("0.9")


def read(v, vil=VIL, vih=VIH):
    return "0" if v <= vil else "1" if v >= vih else "not certain"


def on_page(*texts):
    for t in texts:
        assert t in page, t


# Stop 4 and the worked example: the margins.
NMH, NML = VOH - VIH, VIL - VOL
assert NMH == NML == F("0.25")
on_page("NMH = 0.9 &minus; 0.65 = 0.25 V", "NML = 0.35 &minus; 0.1 = 0.25 V")
print("margins: NMH = NML = 0.25 V")

# The worked example: a 0 at 0.1 V with a 0.2 V bump.
v = VOL + F("0.2")
assert v == F("0.3") and read(v) == "0" and VIL - v == F("0.05")
on_page("0.3 V, at or below VIL, so still a 0, with 0.05 V to spare")
print("bump: 0.3 V reads 0, 0.05 V to spare")

# The picture: samples at the sine's peaks and troughs, sin = +1, -1, +1, -1, +1, -1.
times = ["250 ps", "750 ps", "1.25 ns", "1.75 ns", "2.25 ns", "2.75 ns"]
sent = [VOL, VOL, VOH, VOH, VOL, VOL]
sign = [1, -1, 1, -1, 1, -1]
svg = (src / "noise-plot.svg").read_text(encoding="utf-8")
drawn = re.findall(r'data-at="([^"]+)" data-value="([^"]+)" data-read="([^"]+)"', svg)
assert len(drawn) == 18


def mv(x):
    """The drawer's SI label: volts from 1 V up, millivolts below, 0 V for zero."""
    return f"{float(x):g} V" if abs(x) >= 1 or x == 0 else f"{float(x * 1000):g} mV"


for k, a in enumerate([F("0.1"), F("0.2"), F("0.3")]):
    values = [s + g * a for s, g in zip(sent, sign)]
    reads = [read(x) for x in values]
    got = drawn[6 * k:6 * k + 6]
    for (at, value, word), t, x, r in zip(got, times, values, reads):
        assert at == t and word == r, (at, t, word, r)
        assert value == mv(x), (value, mv(x))
    print(f"{float(a):g} V of noise:", ", ".join(f"{float(x):g} V {r}" for x, r in zip(values, reads)))
    if a == F("0.2"):
        assert min(values[2:4]) == F("0.7") and max(values[0:2]) == F("0.3")
        assert reads == ["0", "0", "1", "1", "0", "0"]
        on_page("0.9 &minus; 0.2 = 0.7 V", "0.1 + 0.2 = 0.3 V", "All six samples read right: 0, 0, 1, 1, 0, 0")
    if a == F("0.3"):
        assert [i for i, r in enumerate(reads) if r == "not certain"] == [0, 3, 4]
        assert values[3] == F("0.6") and values[0] == values[4] == F("0.4")
        on_page("the 1 dips to 0.6 V and the 0s rise to 0.4 V", "at 0.4, 0.6 and 0.4 V")
    if a == F("0.1"):
        assert min(values[2:4]) == F("0.8") and max(values[0:2]) == F("0.2")
        assert all(r != "not certain" for r in reads)

# Try it: up to 0.25 V every sample reads right (on VIL and VIH exactly at 0.25 V); above it, not.
for a, ok in ((F("0.25"), True), (F("0.2501"), False)):
    values = [s + g * a for s, g in zip(sent, sign)]
    assert all(read(x) != "not certain" for x in values) == ok
assert VOL + F("0.25") == VIL and VOH - F("0.25") == VIH
on_page("Up to 0.25 V, the noise margin")
print("Try it: largest noise with every sample right is 0.25 V, the margin")

# Stop 2 and Check yourself 3: 0.55 V with the picture's levels.
assert read(F("0.55")) == "not certain" and F("0.55") > F("0.5")
print("0.55 V: above half the supply, yet not certain")


# Stop 5, the worked example and Check yourself 5: an RC edge from 0 V towards 1.0 V.
def cross(tau, v):
    return tau * math.log(1 / (1 - v))


for tau, t_il, t_ih, inside in ((100, "43.1", "105.0", "61.9"), (200, "86.2", "210.0", "123.8")):
    a, b = cross(tau, 0.35), cross(tau, 0.65)
    assert f"{a:.1f}" == t_il and f"{b:.1f}" == t_ih and f"{b - a:.1f}" == inside
    assert abs((b - a) - tau * math.log(0.65 / 0.35)) < 1e-9
    print(f"tau {tau} ps: VIL at {a:.3f} ps, VIH at {b:.3f} ps, {b - a:.3f} ps in the zone")
on_page("about 43.1 ps", "about 105.0 ps", "about 61.9 ps", "About 123.8 ps", "About 210.0 ps", "about 86.2 ps")
edge = (src / "edge-plot.svg").read_text(encoding="utf-8")
assert 'data-at="43.1 ps" data-value="350 mV"' in edge and 'data-at="105 ps" data-value="650 mV"' in edge
print("edge drawing marks: 43.1 ps and 105 ps")

# Check yourself 1 and 2: VOH 1.1, VIH 0.8, VIL 0.4, VOL 0.15.
assert F("1.1") - F("0.8") == F("0.3") and F("0.4") - F("0.15") == F("0.25") and F("0.8") - F("0.4") == F("0.4")
assert F("0.15") + F("0.3") == F("0.45") and read(F("0.45"), F("0.4"), F("0.8")) == "not certain"
print("Q1: NMH 0.3 V, NML 0.25 V (zone 0.4 V wide); Q2: 0.45 V not certain")

# Check yourself 6 (Power and energy): 4 fF charged from 0 to 1.0 V.
C, V = F(4, 10**15), F(1)
assert C * V * V == F(4, 10**15) and C * V * V / 2 == F(2, 10**15) and C * V == F(4, 10**15)
print("Q6: supply gives C V^2 = 4 fJ; stored 2 fJ; charge 4 fC")

# Warm-up: one line at 0.5 V; 0.48 V reads 0, and 0.02 V more reaches the line, which reads 1.
assert F("0.48") < F("0.5") and F("0.48") + F("0.02") >= F("0.5")
print("warm-up: 0.48 V reads 0; 0.02 V of noise makes it 0.5 V, a 1")
print("all numbers hold")
```
