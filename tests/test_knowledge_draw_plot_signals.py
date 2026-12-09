"""Signals drawn by ``scripts/knowledge_draw.py plot``, part 2
(docs/knowledge-blueprints/electricity-for-chips.md, "Gaps and planned drawers": ``sines``, ``sum``
and ``read``, for ec-06 and ec-07; council record 2026-12-07, C10).

* ``sines``: offset plus amplitude, period and phase terms; exact at whole quarter and twelfth turns
  where the sine is 0, 1/2 or 1, the closed form elsewhere.
* ``sum`` of two series, which may be ``hidden``: the noisy signal is the sent levels plus the noise.
* ``read``: samples at given x. With VIL and VIH, v <= VIL reads 0, v >= VIH reads 1, between is
  "not certain"; with one line, v >= line reads 1. All three boundaries, exactly.
* ec-04's, ec-06's and ec-07's numbers; refusals; a model naming other series needs no core change;
  the svg (dots, a row of read values under the plot, one group per state) and the html table.
"""

from __future__ import annotations

import json
import math
import re
import xml.etree.ElementTree as ET
from fractions import Fraction as F
from pathlib import Path

import pytest

from test_knowledge_draw import _assert_accessible
from test_knowledge_draw_plot import AXES, EXAMPLE, NOTE, SVG, draw, mark
from test_knowledge_kit_gates import kd


def toml(v: object) -> str:
    if isinstance(v, bool):
        return "true" if v else "false"
    if isinstance(v, str):
        return json.dumps(v)
    if isinstance(v, list):
        return "[" + ", ".join(toml(i) for i in v) + "]"
    return str(v)


def series(name: str = "v", model: str = "rc", **keys: object) -> str:
    if model == "rc" and not keys:
        keys = {"vf": 1.0, "r": 2000, "c": 50e-15}
    return f'[[series]]\nname = "{name}"\nmodel = "{model}"\n' + "".join(f"{k} = {toml(v)}\n" for k, v in keys.items())


def read(name: str, label: str, xs: list, **levels: object) -> str:
    return (f'[[read]]\nseries = "{name}"\nlabel = "{label}"\nx = [{", ".join(str(x) for x in xs)}]\n'
            + "".join(f"{k} = {v}\n" for k, v in levels.items()))


def reads(text: str, state: int = 0) -> list[tuple[str, list[tuple[F, str]]]]:
    """Each read's label and its samples' (value, word)."""
    plot = kd.plot_from_toml(text)
    return [(item["label"], [(F(v), word) for _, v, word in got]) for item, got in kd.plot_reads(plot, state)]


def words(text: str, state: int = 0) -> list[str]:
    return [w for _, samples in reads(text, state) for _, w in samples]


def sines(**given: object) -> dict:
    return kd.series_params("sines", given, "n")


def wave(p: dict, x: object) -> object:
    return kd.PLOT_MODELS["sines"].evaluate(p, F(x))


# --- sines ------------------------------------------------------------------------------------------

def test_sines_are_exact_at_quarter_turns_and_the_closed_form_elsewhere() -> None:
    p = sines(offset=F("0.5"), amplitude=[F("0.12")], period=[F("4e-10")], phase=[F(0)])
    assert [wave(p, x) for x in ("0", "1e-10", "2e-10", "3e-10", "4e-10")] == \
        [F("0.5"), F("0.62"), F("0.5"), F("0.38"), F("0.5")]
    assert isinstance(wave(p, "1e-10"), F)
    for x in ("1.3e-11", "7.7e-11", "3.31e-10"):
        assert math.isclose(float(wave(p, x)), 0.5 + 0.12 * math.sin(2 * math.pi * float(F(x)) / 4e-10),
                            rel_tol=1e-12)
    assert wave(sines(amplitude=[F(1)], period=[F(12)], phase=[F(0)]), 1) == F(1, 2), "sin 30 degrees is 1/2"


def test_sines_add_their_terms_and_phase_is_in_degrees() -> None:
    p = sines(offset=F("0.1"), amplitude=[F("0.2"), F("0.05")], period=[F(1), F("0.25")], phase=[F(90), F(0)])
    assert wave(p, 0) == F("0.3"), "phase 90 is a cosine: the first term starts at its peak"
    assert wave(p, F("0.5")) == F("-0.1")
    for x in ("0.1", "0.37", "0.9"):
        t = float(F(x))
        assert math.isclose(float(wave(p, x)), 0.1 + 0.2 * math.cos(2 * math.pi * t) + 0.05 * math.sin(8 * math.pi * t),
                            rel_tol=1e-12)


@pytest.mark.parametrize("given, says", [
    ({"amplitude": [F(1)], "period": [F(0)], "phase": [F(0)]}, "n: every period must be above 0"),
    ({"amplitude": [F(1), F(2)], "period": [F(1)], "phase": [F(0)]}, "n: amplitude, period and phase are lists"),
    ({"amplitude": [F(1)], "period": [F(1)]}, "n: sines needs phase"),
])
def test_bad_sines_are_refused(given: dict, says: str) -> None:
    with pytest.raises(ValueError, match=says):
        sines(**given)


# --- sum and hidden series --------------------------------------------------------------------------

NOISE_AXES = AXES.replace("max = 5e-10\ntick = 1e-10", "max = 3e-9\ntick = 5e-10").replace(
    "min = 0\nmax = 1\ntick = 0.2", "min = -0.2\nmax = 1.2\ntick = 0.2")
SAMPLES = ["2.5e-10", "7.5e-10", "1.25e-9", "1.75e-9", "2.25e-9", "2.75e-9"]

# ec-07's central picture: a 0, 1, 0 sent at VOL 0.1 and VOH 0.9 V, plus 0.2 V of noise; then 0.3 V.
EC07 = (NOISE_AXES
        + series("sent", "steps", at=[0, 1e-9, 2e-9], level=[0.1, 0.9, 0.1], hidden=True)
        + series("noise", "sines", amplitude=[0.2], period=[1e-9], phase=[0], hidden=True)
        + series("rx", "sum", of=["sent", "noise"])
        + '[[band]]\ny = [0.35, 0.65]\nlabel = "forbidden zone"\n'
        + read("rx", "read", SAMPLES, vil=0.35, vih=0.65)
        + '[[state]]\nname = "0.2 V of noise"\n'
        + '[[state]]\nname = "0.3 V of noise"\nset = { noise = { amplitude = [0.3] } }\n')


def test_a_sum_adds_two_series_and_keeps_their_jumps_upright(tmp_path: Path) -> None:
    plot = kd.plot_from_toml(EC07)
    rx = next(s for s in kd.plot_series(plot, 0) if s["name"] == "rx")
    model = kd.PLOT_MODELS["sum"]
    assert model.evaluate(rx["params"], F("2.5e-10")) == F("0.3") and model.evaluate(rx["params"], F("1e-9")) == F("0.9")
    assert model.jumps(rx["params"]) == [(F("1e-9"), F("0.1"), F("0.9")), (F("2e-9"), F("0.9"), F("0.1"))]
    svg = draw(EC07, "svg", tmp_path)
    assert svg.count('class="kd-pl-series"') == 2, "one drawn curve per state: sent and noise are hidden"
    assert 'data-series="sent"' not in svg and 'data-series="noise"' not in svg


def test_hidden_series_may_leave_the_axis_but_may_not_carry_marks_or_reads() -> None:
    hidden = NOISE_AXES + series("n", "sines", amplitude=[2], period=[1e-9], phase=[0], hidden=True) + \
        series("v", "line", slope=0, intercept=0.5)
    kd.plot_from_toml(hidden)
    with pytest.raises(ValueError, match="m: n is hidden"):
        kd.plot_from_toml(hidden + mark("n", "m", x="1e-9"))
    with pytest.raises(ValueError, match="bit: n is hidden"):
        kd.plot_from_toml(hidden + read("n", "bit", ["1e-9"], line=0.5))


@pytest.mark.parametrize("text, says", [
    (NOISE_AXES + series("rx", "sum", of=["a", "rx"]) + series("a", "line", slope=0), "rx: of goes round in a circle"),
    (NOISE_AXES + series("rx", "sum", of=["a", "b"]) + series("a", "line", slope=0), "rx: no series named b"),
    (NOISE_AXES + series("rx", "sum", of=["a"]) + series("a", "line", slope=0), "rx: of names two series"),
    (NOISE_AXES + series("rx", "sum", of=[1, 2]), "rx: of is a list of series names"),
    (NOISE_AXES + series("v", "line", slope=0, hidden=True), "every series is hidden"),
    (NOISE_AXES + series("v", "line", slope=0, hidden=1), "v: hidden is true or false"),
    (NOISE_AXES + series("v", "line", slope=0) + "[[state]]\nset = { v = { hidden = true } }\n",
     "state 0: v's hidden cannot change"),
])
def test_bad_sums_and_hidden_series_are_refused(text: str, says: str) -> None:
    with pytest.raises(ValueError, match=says):
        kd.plot_from_toml(text)


# --- read: the three boundaries ---------------------------------------------------------------------

LEVELS = ["0", "0.35", "0.35000001", "0.5", "0.64999999", "0.65", "1"]


def flat_levels(levels: list[str]) -> str:
    """A steps series holding each level (decimal text) for 1e-10 s, so the read at k x 1e-10 sees
    level k."""
    return (AXES.replace("max = 5e-10\ntick = 1e-10", "max = 7e-10\ntick = 1e-10")
            + f'[[series]]\nname = "v"\nmodel = "steps"\nat = [{", ".join(f"{k}e-10" for k in range(len(levels)))}]\n'
            + f'level = [{", ".join(levels)}]\n')


def test_read_with_vil_and_vih_at_and_between_the_boundaries() -> None:
    text = flat_levels(LEVELS) + read("v", "bit", [f"{k}e-10" for k in range(len(LEVELS))], vil=0.35, vih=0.65)
    got = reads(text)[0][1]
    assert [v for v, _ in got] == [F(v) for v in LEVELS], "each sample is read exactly, no rounding"
    assert [w for _, w in got] == ["0", "0", "not certain", "not certain", "not certain", "1", "1"]


def test_read_with_one_line_at_and_either_side_of_it() -> None:
    levels = ["0.49999999", "0.5", "0.50000001"]
    text = flat_levels(levels) + read("v", "bit", ["0", "1e-10", "2e-10"], line=0.5)
    assert words(text) == ["0", "1", "1"]


def test_read_is_exact_on_a_sine_at_its_quarter_turns() -> None:
    # 0.35 + 0.3 sin: at a half turn the sine is exactly 0, so v is exactly VIL and reads 0.
    text = AXES + series("v", "sines", offset=0.35, amplitude=[0.3], period=[4e-10], phase=[0]) + \
        read("v", "bit", ["0", "1e-10", "2e-10"], vil=0.35, vih=0.65)
    assert words(text) == ["0", "1", "0"]


@pytest.mark.parametrize("extra, says", [
    (read("v", "bit", ["1e-10"]), "bit: give line, or vil and vih"),
    (read("v", "bit", ["1e-10"], line=0.5, vil=0.3, vih=0.6), "bit: give line, or vil and vih"),
    (read("v", "bit", ["1e-10"], vil=0.3), "bit: give line, or vil and vih"),
    (read("v", "bit", ["1e-10"], vil=0.6, vih=0.6), "bit: vil must be below vih"),
    (read("v", "bit", ["6e-10"], line=0.5), "bit: x = 600 ps is outside the x axis"),
    (read("v", "bit", ["2e-10", "1e-10"], line=0.5), "bit: x must rise"),
    (read("v", "bit", ["1e-10", "1.1e-10"], line=0.5), "bit: samples at least 12.5 ps apart"),
    (read("v", "bit", [], line=0.5), "bit: x is a list of 1 to 24 numbers"),
    (read("w", "bit", ["1e-10"], line=0.5), "bit: no series named w"),
    (read("v", "the bits read", ["1e-10"], line=0.5), "the bits read: a read's label is at most 8 characters"),
    ("".join(read("v", f"r{k}", ["1e-10"], line=0.5) for k in range(5)), "at most 4 \\[\\[read\\]\\] entries"),
])
def test_bad_reads_are_refused(extra: str, says: str) -> None:
    with pytest.raises(ValueError, match=says):
        kd.plot_from_toml(AXES + series() + extra)


# --- the lessons' numbers ---------------------------------------------------------------------------

def test_ec06_numbers_one_line_at_half_the_supply() -> None:
    def bits(levels: list[str]) -> list[str]:
        return words(flat_levels(levels) + read("v", "bit", [f"{k}e-10" for k in range(len(levels))], line=0.5))
    assert bits(["0.12", "0.47", "0.53", "0.91"]) == ["0", "0", "1", "1"], "the worked example"
    assert bits(["0.31", "0.58", "0.49", "0.77"]) == ["0", "1", "0", "1"], "the course check, question 9"
    assert bits(["0.71", "0.94", "0.48"]) == ["1", "1", "0"], "check yourself 1 and 2, and ec-07's warm-up"
    # The central picture: a slowly changing voltage; the marked sample is 0.62 V and reads 1.
    slow = AXES.replace("max = 5e-10\ntick = 1e-10", "max = 8e-10\ntick = 1e-10") + \
        series("v", "sines", offset=0.5, amplitude=[0.12], period=[8e-10], phase=[0]) + \
        read("v", "bit", ["2e-10", "6e-10"], line=0.5)
    assert reads(slow)[0][1] == [(F("0.62"), "1"), (F("0.38"), "0")]


def test_ec07_numbers_noise_turns_samples_not_certain() -> None:
    first, second = reads(EC07, 0)[0][1], reads(EC07, 1)[0][1]
    assert [v for v, _ in first] == [F(v) for v in ("0.3", "-0.1", "1.1", "0.7", "0.3", "-0.1")]
    assert [w for _, w in first] == ["0", "0", "1", "1", "0", "0"], "0.2 V of noise: a 1 dips to 0.7 V, still a 1"
    assert [w for _, w in second] == ["not certain", "0", "1", "not certain", "not certain", "0"], "0.3 V of noise"
    # The course check, question 10: VIH 1.2, VIL 0.6; a 0 at 0.2 V picks up 0.45 V.
    assert words(flat_levels(["0.65"]) + read("v", "bit", ["0"], vil=0.6, vih=1.2)) == ["not certain"]
    # Check yourself 2 and 3: 0.15 + 0.3 = 0.45 V above VIL 0.4; 0.55 V below VIH 0.65.
    assert words(flat_levels(["0.45"]) + read("v", "bit", ["0"], vil=0.4, vih=0.8)) == ["not certain"]
    assert words(flat_levels(["0.55"]) + read("v", "bit", ["0"], vil=0.35, vih=0.65)) == ["not certain"]


@pytest.mark.parametrize("r, inside", [(2000, "61.9 ps"), (4000, "124 ps")])
def test_ec07_a_slow_edge_spends_time_in_the_forbidden_zone(r: int, inside: str) -> None:
    text = AXES.replace("max = 5e-10\ntick = 1e-10", "max = 1e-9\ntick = 1e-10") + \
        series(vf=1.0, r=r, c=50e-15) + mark("v", "VIL", y=0.35) + mark("v", "VIH", y=0.65)
    m = {mk["label"]: F(x) for mk, x, _ in kd.plot_marks(kd.plot_from_toml(text), 0)}
    if r == 2000:
        assert kd.si(m["VIL"], "s") == "43.1 ps" and kd.si(m["VIH"], "s") == "105 ps"
    assert kd.si(m["VIH"] - m["VIL"], "s") == inside
    assert round(float(m["VIH"] - m["VIL"]) * 1e12, 1) == (61.9 if r == 2000 else 123.8)


def test_ec04_numbers_read_halfway_through_tau_ln_2() -> None:
    # 3 kOhm and 20 fF: tau = 60 ps, halfway at tau ln 2 = 41.6 ps; at 120 ps, 1 - e^-2 = 0.865 V.
    text = AXES + series(vf=1.0, r=3000, c=20e-15) + "".join(
        read("v", f"r{k}", [x], line=0.5) for k, x in enumerate(["4.1e-11", "4.2e-11", "1.2e-10"]))
    got = [samples[0] for _, samples in reads(text)]
    assert [w for _, w in got] == ["0", "1", "1"]
    assert kd.si(got[2][0], "V") == "865 mV"


# --- the registry: a model that names other series needs no core change ------------------------------

def test_a_new_model_over_other_series_needs_no_core_change(monkeypatch) -> None:
    def gap(p, x):
        a, b = p["of"]
        return kd.PLOT_MODELS[a["model"]].evaluate(a["params"], x) - kd.PLOT_MODELS[b["model"]].evaluate(b["params"], x)
    monkeypatch.setitem(kd.PLOT_MODELS, "gap", kd.PlotModel(gap, {}, uses=("of",)))
    text = AXES + series("hi", "line", slope=0, intercept=0.9, hidden=True) + \
        series("lo", "line", slope=0, intercept=0.65, hidden=True) + series("g", "gap", of=["hi", "lo"]) + \
        read("g", "margin", ["1e-10"], line=0.25)
    assert reads(text)[0][1] == [(F("0.25"), "1")], "NMH = VOH - VIH, exactly"


# --- drawings ---------------------------------------------------------------------------------------

def test_the_svg_draws_each_sample_and_a_row_of_read_values(tmp_path: Path) -> None:
    svg = draw(EC07, "svg", tmp_path, ident="nz", label="Noise")
    root = _assert_accessible(svg, f"Noise. {NOTE}.")
    groups = [g for g in root.iter(f"{SVG}g") if "kd-pl-state" in (g.get("class") or "")]
    assert [g.get("id") for g in groups] == ["nz-s0", "nz-s1"]
    for n, state in enumerate(groups):
        rd = [g for g in state.iter(f"{SVG}g") if g.get("class") == "kd-pl-read"]
        assert [g.get("id") for g in rd] == [f"nz-s{n}-r0"]
        assert rd[0].get("data-vil") == "350 mV" and rd[0].get("data-vih") == "650 mV"
        samples = [g for g in rd[0].iter(f"{SVG}g") if g.get("class") == "kd-pl-sample"]
        assert [g.get("data-read") for g in samples] == words(EC07, n)
        assert [g.get("data-at") for g in samples] == ["250 ps", "750 ps", "1.25 ns", "1.75 ns", "2.25 ns", "2.75 ns"]
        bits = [t.text for g in samples for t in g.iter(f"{SVG}text")]
        assert bits == [{"0": "0", "1": "1", "not certain": "?"}[w] for w in words(EC07, n)]
        assert all(g.find(f"{SVG}circle") is not None for g in samples)
        row = {t.get("y") for g in samples for t in g.iter(f"{SVG}text")}
        assert len(row) == 1, "the read values are one row"
    assert svg.count(">?: not certain<") == 1
    assert draw(EC07, "svg", tmp_path, ident="nz", label="Noise") == svg


def test_a_sample_dot_sits_on_the_drawn_curve(tmp_path: Path) -> None:
    root = ET.fromstring(draw(EC07, "svg", tmp_path))
    state = next(g for g in root.iter(f"{SVG}g") if g.get("id") == "pl-s0")
    curve = [tuple(map(float, p.split(","))) for p in state.find(f".//{SVG}polyline").get("points").split()]
    for g in state.iter(f"{SVG}g"):
        if g.get("class") == "kd-pl-sample":
            dot = g.find(f"{SVG}circle")
            cx, cy = float(dot.get("cx")), float(dot.get("cy"))
            k = min(range(len(curve)), key=lambda j: abs(curve[j][0] - cx))
            assert abs(curve[k][1] - cy) < 4, g.get("data-at")


def test_one_line_reads_draw_no_legend(tmp_path: Path) -> None:
    svg = draw(flat_levels(["0.31", "0.58"]) + read("v", "bit", ["0", "1e-10"], line=0.5), "svg", tmp_path)
    assert 'data-line="500 mV"' in svg and "not certain" not in svg


def test_the_html_table_holds_marks_and_read_samples(tmp_path: Path) -> None:
    text = EC07 + mark("rx", "peak", x="1.25e-9")
    table = draw(text, "html", tmp_path, label="Reads")
    assert '<th scope="col">Mark or sample</th>' in table and '<th scope="col">read</th>' in table
    rows = re.findall(r"<tr ([^>]*)>(.*?)</tr>", table)
    cells = [re.findall(r"<t[dh][^>]*>(.*?)</t[dh]>", body) for _, body in rows]
    assert cells[0] == ["0.2 V of noise", "rx", "peak", "1.25 ns", "1.1 V", ""]
    assert cells[1] == ["0.2 V of noise", "rx", "read 1", "250 ps", "300 mV", "0"]
    assert cells[-3] == ["0.3 V of noise", "rx", "read 4", "1.75 ns", "600 mV", "not certain"]
    assert rows[1][0] == 'data-state="0" data-read="0" data-sample="0"'
    assert len(rows) == 2 * (1 + 6)


def test_the_committed_example_is_ec07_noise() -> None:
    plot = kd.plot_from_toml((EXAMPLE / "noise.toml").read_text(encoding="utf-8"))
    assert [[w for _, _, w in got] for _, got in kd.plot_reads(plot, 0)] == [["0", "0", "1", "1", "0", "0"]]
    assert [[w for _, _, w in got] for _, got in kd.plot_reads(plot, 1)][0].count("not certain") == 3
    picture = next(p for p in kd.pictures(EXAMPLE) if p[0].name == "noise-plot.svg")
    assert (EXAMPLE / "noise-plot.svg").read_text(encoding="utf-8") == kd.plot_svg(plot, "ec07-noise", picture[1][-1])
