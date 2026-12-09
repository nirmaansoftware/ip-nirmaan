"""Curves computed from an equation by ``scripts/knowledge_draw.py plot``
(docs/knowledge-blueprints/electricity-for-chips.md, "Gaps and planned drawers", part 1: ``rc``,
``line``, ``steps``, bands, lines, marks and states; council record 2026-12-07, C10).

* The ``rc`` model against its closed form: at one time constant the step is 1 - e^-1 done (1e-9
  relative); the inverse round-trips for every quantity; halfway is tau ln 2 and 10% to 90% is
  tau ln 9; a full charge ends at c vf^2 supplied, half of it stored and half of it heat.
* ec-04's and ec-05's numbers, read from the marks the drawer computes.
* Marks: an x is evaluated, a y is solved through the model's inverse; a model with no inverse,
  an unreachable y and a mark off the axes are refused.
* The registry: a test adds a model without editing the core.
* Both formats, 241 samples to 0.1 px, the caption, one group per state, byte-for-byte determinism,
  ``folder --check``, and every committed drawing under knowledge-src unchanged.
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
from test_knowledge_kit_gates import kd

ROOT = Path(__file__).resolve().parents[1]
EXAMPLE = ROOT / "knowledge-src" / "_example"
SVG = "{http://www.w3.org/2000/svg}"
NOTE = "Drawn to explain; not a simulation run"

AXES = """
[x]
quantity = "time"
unit = "s"
min = 0
max = 5e-10
tick = 1e-10

[y]
quantity = "voltage"
unit = "V"
min = 0
max = 1
tick = 0.2
"""


def rc(**given: object) -> dict:
    """An rc series' parameters, defaults filled in: 1.0 V step through 2 kOhm into 50 fF."""
    keys = {"vf": F(1), "r": F(2000), "c": F("50e-15"), **given}
    return kd.series_params("rc", keys, "s")


def at(p: dict, t: object) -> float:
    return float(kd.PLOT_MODELS["rc"].evaluate(p, F(t)))


def back(p: dict, y: object) -> float:
    return float(kd.PLOT_MODELS["rc"].inverse(p, F(y)))


def close(a: float, b: float, rel: float = 1e-9) -> bool:
    return math.isclose(a, b, rel_tol=rel, abs_tol=0)


def series(name: str = "v", model: str = "rc", **keys: object) -> str:
    def value(v: object) -> str:
        return json.dumps(v) if isinstance(v, str) else str(v)
    if model == "rc" and not keys:
        keys = {"vf": 1.0, "r": 2000, "c": 50e-15}
    return f'[[series]]\nname = "{name}"\nmodel = "{model}"\n' + "".join(f"{k} = {value(v)}\n" for k, v in keys.items())


def mark(series_name: str, label: str, **xy: object) -> str:
    return f'[[mark]]\nseries = "{series_name}"\nlabel = "{label}"\n' + "".join(f"{k} = {v}\n" for k, v in xy.items())


# ec-04's central picture: 1.0 V, 2 kOhm, 50 fF; marks at tau to 5 tau and halfway.
EC04 = AXES + series(vf=1.0, r=2000, c=50e-15) + "".join(
    mark("v", f"{k}τ" if k > 1 else "τ", x=f"{k}e-10") for k in range(1, 6)) + mark("v", "halfway", y=0.5)

# ec-04's Try it: R steps through 1, 2 and 4 kOhm; halfway moves.
TRY_R = AXES + series(vf=1.0, r=2000, c=50e-15) + mark("v", "halfway", y=0.5) + "".join(
    f'[[state]]\nname = "R = {r} kΩ"\nset = {{ v = {{ r = {r}000 }} }}\n' for r in (1, 2, 4))


def energy_axes(top: str = "2e-15", tick: str = "5e-16") -> str:
    return AXES.replace('quantity = "voltage"\nunit = "V"\nmin = 0\nmax = 1\ntick = 0.2',
                        f'quantity = "energy"\nunit = "J"\nmin = 0\nmax = {top}\ntick = {tick}')


# ec-05: 2 fF charged to 1.0 V through 2 kOhm, then 4 kOhm; supplied, stored and heat.
EC05 = (energy_axes().replace("max = 5e-10\ntick = 1e-10", "max = 2e-9\ntick = 5e-10")
        + "".join(series(n, quantity=q, vf=1.0, r=2000, c=2e-15)
                  for n, q in (("supply", "supply-energy"), ("stored", "stored-energy"), ("heat", "heat")))
        + "".join(mark(n, "end", x="2e-9") for n in ("supply", "stored", "heat"))
        + '[[state]]\nname = "R"\n[[state]]\nname = "2R"\n'
          'set = { supply = { r = 4000 }, stored = { r = 4000 }, heat = { r = 4000 } }\n')


def marks(text: str, state: int = 0) -> dict[str, tuple[float, float]]:
    plot = kd.plot_from_toml(text)
    return {m["label"]: (float(x), float(y)) for m, x, y in kd.plot_marks(plot, state)}


# --- the rc model -----------------------------------------------------------------------------------

@pytest.mark.parametrize("v0, vf, t0", [(0, 1, 0), (0, F("0.75"), F("2e-11")), (1, 0, 0), (F("0.2"), F("1.2"), F("1e-10"))])
def test_rc_at_one_time_constant_is_one_minus_e_to_the_minus_1_of_the_step(v0, vf, t0) -> None:
    p = rc(v0=F(v0), vf=F(vf), t0=F(t0))
    tau = F(2000) * F("50e-15")
    assert tau == F("1e-10")
    step = float(vf - v0)
    assert close(at(p, t0 + tau) - float(v0), step * (1 - math.exp(-1)))
    assert at(p, t0) == float(v0) and at(p, t0 - tau / 2) == float(v0), "before t0 nothing has moved"
    assert close(at(p, t0 + 5 * tau) - float(v0), step * (1 - math.exp(-5)))


def test_rc_current_starts_at_the_step_over_r_and_falls_by_e_each_time_constant() -> None:
    p = rc(quantity="current")
    assert close(at(p, 0), 0.5e-3) and close(at(p, F("1e-10")), 0.5e-3 * math.exp(-1))
    p = rc(quantity="current", v0=F(1), vf=F(0))
    assert close(at(p, 0), -0.5e-3), "discharging, the current flows the other way"


@pytest.mark.parametrize("quantity, ys", [
    ("voltage", ["0.001", "0.25", "0.5", "0.632", "0.9", "0.999"]),
    ("current", ["4.99e-4", "2.5e-4", "1e-6"]),
    ("supply-energy", ["1e-17", "2.5e-14", "4.9e-14"]),
    ("stored-energy", ["1e-18", "1.25e-14", "2.4e-14"]),
    ("heat", ["1e-18", "1e-14", "2.4e-14"]),
])
def test_the_rc_inverse_round_trips(quantity: str, ys: list[str]) -> None:
    p = rc(quantity=quantity)
    for y in ys:
        t = back(p, y)
        assert t >= 0 and close(at(p, F(t)), float(F(y)), 1e-9), (quantity, y)
    for p in (rc(quantity=quantity), rc(quantity=quantity, t0=F("3e-11"), v0=F("0.1"), vf=F("1.1"))):
        for t in ("4e-11", "1e-10", "3.3e-10"):
            assert close(back(p, F(at(p, t))), float(F(t)), 1e-9), (quantity, t)


def test_the_inverse_of_a_discharge() -> None:
    p = rc(v0=F(1), vf=F(0))
    assert close(back(p, "0.5"), 1e-10 * math.log(2))
    assert close(back(p, math.exp(-1)), 1e-10)


def test_halfway_is_tau_ln_2_and_ten_to_ninety_is_tau_ln_9() -> None:
    p, tau = rc(), 1e-10
    assert close(back(p, "0.5"), tau * math.log(2))
    assert close(back(p, "0.9") - back(p, "0.1"), tau * math.log(9))
    assert close(tau * math.log(9), 2.197224577e-10, 1e-9)


@pytest.mark.parametrize("y", ["1", "1.5", "-0.1"])
def test_a_level_the_curve_never_reaches_is_refused(y: str) -> None:
    with pytest.raises(ValueError, match="never reaches"):
        back(rc(), y)


def test_a_full_charge_supplies_cv2_stores_half_and_heats_half() -> None:
    c, vf, end = 50e-15, 1.0, F("4e-9")  # 40 time constants: e^-40 is far below 1e-9
    supplied, stored, heat = (at(rc(quantity=q), end) for q in ("supply-energy", "stored-energy", "heat"))
    assert close(supplied, c * vf ** 2) and close(stored, c * vf ** 2 / 2) and close(heat, c * vf ** 2 / 2)
    p = rc(quantity="heat", r=F(8000))  # R only changes how long it takes
    assert close(at(p, F("1.6e-8")), c * vf ** 2 / 2)
    for t in ("0", "5e-11", "1e-10", "3e-10"):
        assert close(at(rc(quantity="heat"), t),
                     at(rc(quantity="supply-energy"), t) - at(rc(quantity="stored-energy"), t), 1e-12)


# --- ec-04 and ec-05 numbers, through the marks -----------------------------------------------------

def test_ec04_numbers() -> None:
    m = marks(EC04)
    assert kd.si(F(m["τ"][1]), "V") == "632 mV"
    assert [round(100 * m[k][1], 1) for k in ("τ", "2τ", "3τ", "4τ", "5τ")] == [63.2, 86.5, 95.0, 98.2, 99.3]
    assert kd.si(F(m["halfway"][0]), "s") == "69.3 ps"
    rise = back(rc(), "0.9") - back(rc(), "0.1")
    assert kd.si(F(rise), "s") == "220 ps" and round(rise * 1e12, 1) == 219.7
    assert kd.si(F(at(rc(quantity="current"), 0)), "A") == "500 µA"
    halfway = [marks(TRY_R, n)["halfway"][0] for n in range(3)]
    assert [round(t * 1e12, 1) for t in halfway] == [34.7, 69.3, 138.6]


def test_ec05_final_heat_is_the_same_with_twice_the_resistance() -> None:
    for n in (0, 1):
        m = {mk["series"]: y for mk, _, y in kd.plot_marks(kd.plot_from_toml(EC05), n)}
        assert kd.si(F(m["supply"]), "J") == "2 fJ" and kd.si(F(m["stored"]), "J") == "1 fJ"
        assert kd.si(F(m["heat"]), "J") == "1 fJ"


# --- line and steps ---------------------------------------------------------------------------------

def test_line_is_exact_and_has_an_inverse() -> None:
    p = kd.series_params("line", {"slope": F("2e-15")}, "q")
    line = kd.PLOT_MODELS["line"]
    assert line.evaluate(p, F("0.75")) == F("1.5e-15") and line.inverse(p, F("1.5e-15")) == F("0.75")
    p = kd.series_params("line", {"slope": F(-2), "intercept": F(1)}, "q")
    assert line.evaluate(p, F(3)) == -5 and line.inverse(p, F(-5)) == 3
    with pytest.raises(ValueError, match="never reaches"):
        line.inverse(kd.series_params("line", {"slope": F(0), "intercept": F(1)}, "q"), F(2))


def test_steps_are_ideal_levels_with_vertical_edges() -> None:
    text = AXES + series("s", "steps", at=[0, 1e-10, 3e-10], level=[0, 1, 0.25])
    plot = kd.plot_from_toml(text)
    p = kd.plot_series(plot, 0)[0]["params"]
    steps = kd.PLOT_MODELS["steps"]
    assert [steps.evaluate(p, F(t)) for t in ("0", "0.99e-10", "1e-10", "2e-10", "3e-10", "5e-10")] == \
        [0, 0, 1, 1, F("0.25"), F("0.25")]
    svg = kd.plot_svg(plot, "st", "Steps")
    pts = re.search(r'<polyline class="kd-pl-curve" points="([^"]+)"', svg).group(1).split()
    assert len(pts) == 241 + 2 * 2 - 2, "two corners per jump replace the sample at the jump"
    xs = [p.split(",")[0] for p in pts]
    for k in range(len(pts) - 1):
        if pts[k].split(",")[1] != pts[k + 1].split(",")[1] and xs[k] != xs[k + 1]:
            pytest.fail(f"a sloped edge between {pts[k]} and {pts[k + 1]}")


# --- marks ------------------------------------------------------------------------------------------

def test_a_mark_at_an_x_is_evaluated_and_one_at_a_y_is_solved() -> None:
    m = marks(AXES + series() + mark("v", "τ", x="1e-10") + mark("v", "0.9", y=0.9))
    assert m["τ"][0] == 1e-10 and close(m["τ"][1], 1 - math.exp(-1))
    assert m["0.9"][1] == 0.9 and close(m["0.9"][0], 1e-10 * math.log(10))


def test_a_solved_mark_needs_a_model_with_an_inverse() -> None:
    text = AXES + series("s", "steps", at=[0, 1e-10], level=[0, 1]) + mark("s", "up", y=0.5)
    with pytest.raises(ValueError, match="steps has no inverse"):
        kd.plot_from_toml(text)
    kd.plot_from_toml(AXES + series("s", "steps", at=[0, 1e-10], level=[0, 1]) + mark("s", "up", x="2e-10"))


@pytest.mark.parametrize("extra, says", [
    (mark("v", "late", x="6e-10"), "late: x = 600 ps is outside the x axis"),
    (mark("v", "top", y=1.0), "top: rc never reaches 1 V"),
    (mark("v", "both", x="1e-10", y=0.5), "both: give x or y, not both"),
    (mark("w", "who", x="1e-10"), "who: no series named w"),
    (mark("v", "slow", y=0.999), "slow: solves to x = .* outside the x axis"),
])
def test_bad_marks_are_refused(extra: str, says: str) -> None:
    with pytest.raises(ValueError, match=says):
        kd.plot_from_toml(AXES + series() + extra)


# --- refusals ---------------------------------------------------------------------------------------

@pytest.mark.parametrize("text, says", [
    (AXES + series(model="sawtooth"), "unknown model 'sawtooth'; known: line, rc, sines, steps, sum"),
    (AXES + series(r=2000, c=50e-15), "v: rc needs vf"),
    (AXES + series(vf=1, r=0, c=50e-15), "v: r must be above 0"),
    (AXES + series(vf=1, r=2000, c=50e-15, colour="red"), "v: unknown key colour"),
    (AXES + series(vf=1, r=2000, c=50e-15, quantity="power"), "v: quantity is one of voltage, current"),
    (AXES + series(vf=2, r=2000, c=50e-15), "v leaves the y axis"),
    (AXES.replace("tick = 1e-10", "tick = 3e-10"), "the x axis: tick must divide max - min"),
    (AXES.replace("max = 1\n", "max = 0\n"), "the y axis: max must be above min"),
    (AXES + series() + series(), "two series named v"),
    (AXES + series("s", "steps", at=[0, 0], level=[0, 1]), "s: at must rise"),
    (AXES + series("s", "steps", at=[0], level=[0, 1]), "s: at and level are lists of the same length"),
    (AXES + series() + '[[state]]\nset = { v = { model = "line" } }\n', "state 0: v's model cannot change"),
    (AXES + series() + '[[state]]\nset = { w = { r = 1 } }\n', "state 0 sets w, which is not a series"),
    (AXES + series() + '[[hline]]\ny = 2\nlabel = "high"\n', "high: y = 2 V is outside the y axis"),
    (AXES + series() + '[[band]]\ny = [0.8, 0.2]\nlabel = "b"\n', "b: give y as \\[from, to\\], from below to"),
    ("samples = 1\n" + AXES + series(), "samples is a whole number from 2 to 2001"),
    (AXES.replace("[y]", "[z]"), "unknown key z"),
])
def test_bad_plots_are_refused(text: str, says: str) -> None:
    with pytest.raises(ValueError, match=says):
        kd.plot_from_toml(text)


def test_the_command_line_reports_a_refusal(tmp_path: Path, capsys) -> None:
    (tmp_path / "bad.toml").write_text(AXES + series(model="sawtooth"), encoding="utf-8")
    assert kd.main(["plot", "--spec", str(tmp_path / "bad.toml"), "--id", "p", "--label", "x"]) == 2
    assert "unknown model 'sawtooth'" in capsys.readouterr().err


# --- the registry: a new model needs no change to the core ------------------------------------------

def test_a_new_model_needs_no_core_change(monkeypatch) -> None:
    square = kd.PlotModel(lambda p, x: p["k"] * x * x, {"k": None},
                          inverse=lambda p, y: F(math.sqrt(float(y / p["k"]))))
    monkeypatch.setitem(kd.PLOT_MODELS, "square", square)
    text = AXES.replace("max = 5e-10\ntick = 1e-10", "max = 1\ntick = 0.5") + \
        series("q", "square", k=0.5) + mark("q", "half", x=1) + mark("q", "root", y=0.125)
    plot = kd.plot_from_toml(text)
    assert [(m["label"], x, y) for m, x, y in kd.plot_marks(plot, 0)] == [("half", 1, F(1, 2)), ("root", F(1, 2), F(1, 8))]
    svg = kd.plot_svg(plot, "sq", "A square")
    assert 'data-model="square"' in svg and ">half: 500 mV<" in svg
    with pytest.raises(ValueError, match="q: square needs k"):
        kd.plot_from_toml(text.replace('"square"\nk = 0.5\n', '"square"\n'))


# --- drawings ---------------------------------------------------------------------------------------

def draw(text: str, fmt: str, tmp_path: Path, ident: str = "pl", label: str = "A curve") -> str:
    (tmp_path / "p.toml").write_text(text, encoding="utf-8")
    return kd.render(kd.parse(["plot", "--spec", "p.toml", "--id", ident, "--label", label, "--format", fmt]),
                     base=tmp_path)


DRAWN = {"ec04": EC04, "try-r": TRY_R, "ec05": EC05,
         "steps": AXES + series("s", "steps", at=[0, 1e-10], level=[0, 1]),
         "extras": AXES + series() + '[[hline]]\ny = 0.5\nlabel = "halfway"\n[[vline]]\nx = 1e-10\nlabel = "τ"\n'
                   '[[band]]\nx = [1.05e-11, 2.303e-10]\nlabel = "10% to 90%"\n[[band]]\ny = [0.8, 1]\nlabel = "high"\n'}


@pytest.mark.parametrize("name", sorted(DRAWN))
def test_the_svg_is_accessible_and_has_one_group_per_state(name: str, tmp_path: Path) -> None:
    svg = draw(DRAWN[name], "svg", tmp_path)
    root = _assert_accessible(svg, f"A curve. {NOTE}.")
    assert root.get("class") == "kd kd-plot"
    groups = [g for g in root.iter(f"{SVG}g") if "kd-pl-state" in (g.get("class") or "")]
    states = len(kd.plot_from_toml(DRAWN[name]).states)
    assert [g.get("id") for g in groups] == [f"pl-s{n}" for n in range(states)]
    assert all(c.startswith("kd") for e in root.iter() for c in (e.get("class") or "kd").split())
    assert svg.count(f">{NOTE}<") == 1
    assert draw(DRAWN[name], "svg", tmp_path) == svg


def test_a_curve_is_241_samples_to_a_tenth_of_a_pixel(tmp_path: Path) -> None:
    svg = draw(EC04, "svg", tmp_path)
    pts = re.search(r'<polyline class="kd-pl-curve" points="([^"]+)"', svg).group(1).split()
    assert len(pts) == 241
    assert all(re.fullmatch(r"\d+(\.\d)?,\d+(\.\d)?", p) for p in pts)
    assert all(re.fullmatch(r"-?\d+(\.\d)?", n) for n in re.findall(r'\s(?:x|y|cx|cy|r)="([^"]+)"', svg))
    xs = [float(p.split(",")[0]) for p in pts]
    assert xs == sorted(xs) and len(set(xs)) == 241
    fewer = draw("samples = 11\n" + EC04, "svg", tmp_path)
    assert len(re.search(r'points="([^"]+)"', fewer).group(1).split()) == 11


def test_the_curve_passes_through_its_marks(tmp_path: Path) -> None:
    root = ET.fromstring(draw(EC04, "svg", tmp_path))
    curve = [tuple(map(float, p.split(","))) for p in root.find(f".//{SVG}polyline").get("points").split()]
    for g in root.iter(f"{SVG}g"):
        if "kd-pl-mark" not in (g.get("class") or ""):
            continue
        dot = g.find(f"{SVG}circle")
        cx, cy = float(dot.get("cx")), float(dot.get("cy"))
        k = min(range(len(curve)), key=lambda j: abs(curve[j][0] - cx))
        assert abs(curve[k][1] - cy) < 4, g.get("data-label")


def test_ticks_and_labels_are_si(tmp_path: Path) -> None:
    svg = draw(EC04, "svg", tmp_path)
    for text in ("0 s", "100 ps", "500 ps", "0 V", "200 mV", "1 V", "τ: 632 mV", "halfway: 69.3 ps", "time", "voltage"):
        assert f">{text}<" in svg, text


def test_lines_and_bands_are_drawn_with_their_labels(tmp_path: Path) -> None:
    svg = draw(DRAWN["extras"], "svg", tmp_path)
    for cls in ("kd-pl-hline", "kd-pl-vline", "kd-pl-band"):
        assert f'class="{cls}"' in svg
    assert ">halfway, 500 mV<" in svg and ">τ, 100 ps<" in svg and ">10% to 90%<" in svg and ">high<" in svg


def test_the_html_is_a_table_of_marks(tmp_path: Path) -> None:
    table = draw(TRY_R, "html", tmp_path, label="Halfway")
    assert table.startswith(f'<table class="kd-table kd-pl-table" id="pl-table"><caption>Halfway. {NOTE}.</caption>')
    rows = re.findall(r'<tr data-state="(\d)" data-mark="(\d)">(.*?)</tr>', table)
    cells = [re.findall(r"<t[dh][^>]*>(.*?)</t[dh]>", body) for _, _, body in rows]
    assert cells == [["R = 1 kΩ", "v", "halfway", "34.7 ps", "500 mV"], ["R = 2 kΩ", "v", "halfway", "69.3 ps", "500 mV"],
                     ["R = 4 kΩ", "v", "halfway", "139 ps", "500 mV"]]
    assert '<th scope="col">time</th><th scope="col">voltage</th>' in table
    svg = draw(TRY_R, "svg", tmp_path)
    assert ">halfway: 34.7 ps<" in svg and ">halfway: 139 ps<" in svg and ">R = 4 kΩ<" in svg


def test_folder_check_regenerates_a_plot_and_catches_a_change(tmp_path: Path, capsys) -> None:
    (tmp_path / "rc.toml").write_text(EC04, encoding="utf-8")
    pictures = [("rc.svg", ["plot", "--spec", "rc.toml", "--id", "rc", "--label", "A curve"]),
                ("rc.html", ["plot", "--spec", "rc.toml", "--id", "rc", "--format", "html", "--label", "Marks"])]
    (tmp_path / "run.toml").write_text("".join(
        f"[[picture]]\nout = {json.dumps(out)}\nargv = {json.dumps(argv)}\n" for out, argv in pictures),
        encoding="utf-8")
    assert kd.run_folder(tmp_path, check=False) == 0
    assert kd.main(["folder", str(tmp_path), "--check"]) == 0
    (tmp_path / "rc.toml").write_text(EC04.replace("r = 2000", "r = 3000"), encoding="utf-8")
    assert kd.main(["folder", str(tmp_path), "--check"]) == 1
    out = capsys.readouterr().out
    assert "differs: rc.svg" in out and "differs: rc.html" in out


def test_the_committed_example_is_an_rc_charge_with_marks_at_tau_and_0_9() -> None:
    plot = kd.plot_from_toml((EXAMPLE / "rc.toml").read_text(encoding="utf-8"))
    m = {mk["label"]: (x, y) for mk, x, y in kd.plot_marks(plot, 0)}
    assert set(m) == {"τ", "0.9"}
    assert close(float(m["τ"][1]), 1 - math.exp(-1)) and close(float(m["0.9"][0]), 1e-10 * math.log(10))
    picture = next(p for p in kd.pictures(EXAMPLE) if p[0].name == "rc-plot.svg")
    assert (EXAMPLE / "rc-plot.svg").read_text(encoding="utf-8") == kd.plot_svg(plot, "ec04-rc", picture[1][-1])


@pytest.mark.parametrize("folder", sorted(p.parent.name for p in (ROOT / "knowledge-src").glob("*/run.toml")))
def test_every_committed_drawing_is_unchanged(folder: str) -> None:
    assert kd.run_folder(ROOT / "knowledge-src" / folder, check=True) == 0
