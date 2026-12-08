"""The curve drawer in ``scripts/knowledge_draw.py`` (course "Testing chips in the factory",
docs/knowledge-blueprints/testing-chips-in-the-factory.md, "Gaps and planned drawers"; lessons tcf-04,
tcf-05, tcf-07 and tcf-08).

* Every stored value (each point's ``data-x`` and ``data-y``, each table row) equals the model's closed
  form, written again here, to 1e-9, for every model.
* The blueprint's numbers, read from the marked points: tcf-04's 0.905, 0.819, 0.670, 0.449 and the
  negative binomial 0.510; tcf-07's 22,070, 2,229 and 223 per million; tcf-08's 0.656 and 0.779.
* ``stack-yield`` takes whole n only and is drawn as points, not a line; ``bathtub`` always carries
  the caption "Drawn to explain; teaching model, not measured data".
* The registry: a test adds a model without editing the core.
* One group per state for the stepper, no colours, bad options exit 2, ``folder --check`` passes.
"""

from __future__ import annotations

import math
import re
import xml.etree.ElementTree as ET

import pytest

from test_knowledge_draw import ROOT, SVG, _assert_accessible, kd

EXAMPLE = ROOT / "knowledge-src" / "_example"
CAPTION = "Drawn to explain; teaching model, not measured data"

CLOSED = {
    "poisson-yield": lambda v: math.exp(-v["A"] * v["D"]),
    "negbin-yield": lambda v: (1 + v["A"] * v["D"] / v["alpha"]) ** -v["alpha"],
    "defect-level": lambda v: 1 - v["Y"] ** (1 - v["T"]),
    "stack-yield": lambda v: v["y"] ** v["n"],
    "bathtub": lambda v: (v["early"] * math.exp(-v["t"] / v["tau"]) + v["base"]
                          + v["wear"] * math.exp((v["t"] - v["life"]) / v["tau"])),
}
CASES = {
    "poisson-yield": ["--x", "A=0:4", "--param", "D=0.2", "--mark", "0.5,1,2,4"],
    "negbin-yield": ["--x", "A=0:4", "--param", "D=0.2", "--param", "alpha=2", "--mark", "4"],
    "defect-level": ["--x", "T=0.9:1", "--param", "Y=0.8", "--mark", "0.9,0.99,0.999"],
    "stack-yield": ["--x", "n=1:8", "--param", "y=0.9", "--mark", "2,4,8"],
    "bathtub": ["--x", "t=0:10", "--param", "early=4", "--param", "base=1", "--param", "wear=4",
                "--param", "tau=1.5", "--param", "life=10", "--mark", "1,5"],
}


def draw(argv) -> str:
    return kd.render(kd.parse(list(argv)), base=ROOT)


def curve(model: str, *extra: str, fmt: str = "svg") -> str:
    return draw(["curve", "--model", model, *CASES[model], *extra, "--id", "cv", "--label", "A curve",
                 "--format", fmt])


def _given(model: str, extra=()) -> dict[str, float]:
    argv = [*CASES[model], *extra]
    return {a.split("=")[0]: float(a.split("=")[1]) for k, a in zip(argv, argv[1:]) if k in ("--param", "--state")}


def _points(text: str) -> list[ET.Element]:
    root = ET.fromstring(text)
    return [e for e in root.iter(f"{SVG}circle") if "kd-cv-pt" in (e.get("class") or "").split()]


@pytest.mark.parametrize("model", sorted(CLOSED))
def test_every_stored_value_equals_the_closed_form(model):
    xname = CASES[model][1].split("=")[0]
    given = _given(model)
    pts = _points(curve(model))
    assert pts
    for p in pts:
        x, y = float(p.get("data-x")), float(p.get("data-y"))
        assert abs(y - CLOSED[model]({**given, xname: x})) <= 1e-9, (model, x)
    rows = re.findall(r'<tr data-x="([^"]+)" data-y="([^"]+)">', curve(model, fmt="html"))
    assert rows
    for x, y in rows:
        assert abs(float(y) - CLOSED[model]({**given, xname: float(x)})) <= 1e-9


@pytest.mark.parametrize("model", sorted(CLOSED))
def test_the_svg_follows_the_drawing_rules(model):
    text = curve(model)
    label = "A curve" + (f" {CAPTION}." if model == "bathtub" else "")
    root = _assert_accessible(text, label)
    assert root.get("class") == "kd kd-curve"
    assert text == curve(model)


def _marked(text: str) -> list[str]:
    return [p.get("data-y") for p in _points(text) if "kd-cv-mark" in p.get("class").split()]


def test_tcf04_numbers_come_from_the_marked_points():
    assert [f"{float(y):.3f}" for y in _marked(curve("poisson-yield"))] == ["0.905", "0.819", "0.670", "0.449"]
    assert [f"{float(y):.3f}" for y in _marked(curve("negbin-yield"))] == ["0.510"]
    html = curve("poisson-yield", fmt="html")
    assert "<td>0.8187</td>" in html and "<td>0.4493</td>" in html


def test_tcf07_defect_levels_per_million():
    ppm = [round(float(y) * 1e6) for y in _marked(curve("defect-level"))]
    assert ppm == [22067, 2229, 223]


def test_tcf08_stack_yield_is_points_at_whole_heights_not_a_line():
    text = curve("stack-yield", "--state", "y=0.9", "--state", "y=0.92")
    root = ET.fromstring(text)
    assert not list(root.iter(f"{SVG}polyline"))
    groups = [g for g in root.iter(f"{SVG}g") if g.get("class") == "kd-cv-state"]
    for g in groups:
        xs = [p.get("data-x") for p in g.iter(f"{SVG}circle")]
        assert xs == [str(n) for n in range(1, 9)]
    marked = [f"{float(p.get('data-y')):.3f}" for p in groups[1].iter(f"{SVG}circle") if p.get("data-x") == "3"]
    assert marked == ["0.779"]
    assert f"{float(_marked(curve('stack-yield'))[1]):.3f}" == "0.656"


@pytest.mark.parametrize("argv, says", [
    (["--x", "n=1:8", "--param", "y=0.9", "--mark", "2.5"], "whole"),
    (["--x", "n=1:8", "--param", "y=0.9", "--samples", "10"], "samples"),
    (["--x", "n=1.5:8", "--param", "y=0.9"], "whole"),
])
def test_stack_yield_refuses_parts_of_a_die(argv, says, capsys):
    assert kd.main(["curve", "--model", "stack-yield", *argv, "--id", "c", "--label", "x"]) == 2
    assert says in capsys.readouterr().err


def test_the_bathtub_always_carries_its_caption():
    svg, html = curve("bathtub"), curve("bathtub", fmt="html")
    root = ET.fromstring(svg)
    assert CAPTION in root.get("aria-label")
    assert [t.text for t in root.iter(f"{SVG}text") if t.get("class") == "kd-note"] == [CAPTION]
    assert f"<caption>A curve {CAPTION}.</caption>" in html
    assert CAPTION not in curve("poisson-yield")


def test_states_are_one_group_each_with_their_own_curve():
    text = draw(["curve", "--model", "defect-level", "--x", "T=0.9:1", "--param", "Y=0.8", "--mark", "0.99",
                 "--state", "Y=0.5", "--state", "Y=0.8,at=4", "--state", "Y=0.9", "--id", "dl", "--label", "DL"])
    root = _assert_accessible(text, "DL")
    groups = [g for g in root.iter(f"{SVG}g") if g.get("class") == "kd-cv-state"]
    assert [(g.get("data-state"), g.get("data-kit-at"), g.get("data-params")) for g in groups] == [
        ("0", "0", "Y=0.5"), ("1", "4", "Y=0.8"), ("2", "2", "Y=0.9")]
    assert [len(list(g.iter(f"{SVG}polyline"))) for g in groups] == [1, 1, 1]
    assert len(list(root.iter(f"{SVG}polyline"))) == 3  # no base curve beside the states
    ppm = [round(float(p.get("data-y")) * 1e6) for g in groups for p in g.iter(f"{SVG}circle")]
    assert ppm == [6908, 2229, 1053]
    html = draw(["curve", "--model", "defect-level", "--x", "T=0.9:1", "--param", "Y=0.8", "--mark", "0.99",
                 "--state", "Y=0.5", "--state", "Y=0.9", "--id", "dl", "--label", "DL", "--format", "html"])
    assert html.count("<tr data-x=") == 2 and "<th scope=\"row\">Y = 0.5</th>" in html


def test_a_shade_state_keeps_one_base_curve_and_says_the_shade_in_words():
    text = draw(["curve", "--model", "bathtub", *CASES["bathtub"], "--state", "shade=0:1:burn-in",
                 "--state", "shade=0:2:burn-in", "--id", "bt", "--label", "Bathtub"])
    root = ET.fromstring(text)
    assert len(list(root.iter(f"{SVG}polyline"))) == 1
    groups = [g for g in root.iter(f"{SVG}g") if g.get("class") == "kd-cv-state"]
    assert [len([p for p in g.iter(f"{SVG}path") if p.get("class") == "kd-cv-shade"]) for g in groups] == [1, 1]
    assert "Shaded: burn-in from 0 to 1 (state 1); burn-in from 0 to 2 (state 2)." in root.get("aria-label")


@pytest.mark.parametrize("argv, says", [
    (["--model", "poisson-yield", "--x", "A=0:4"], "D"),
    (["--model", "poisson-yield", "--x", "A=0:4", "--param", "D=0.2", "--param", "Q=1"], "Q"),
    (["--model", "poisson-yield", "--x", "B=0:4", "--param", "D=0.2"], "B"),
    (["--model", "poisson-yield", "--x", "A=4:0", "--param", "D=0.2"], "before"),
    (["--model", "poisson-yield", "--x", "A=0:4", "--param", "D=0.2", "--mark", "5"], "outside"),
    (["--model", "poisson-yield", "--x", "A=0:4", "--param", "D=zero"], "number"),
    (["--model", "poisson-yield", "--x", "A=0:4", "--param", "D=0.2", "--samples", "1"], "samples"),
    (["--model", "poisson-yield", "--x", "A=0:4", "--param", "D=0.2", "--state", "A=1"], "A"),
    (["--model", "poisson-yield", "--x", "A=0:4", "--param", "D=0.2", "--state", "shade=3:1:x"], "shade"),
])
def test_bad_options_exit_2(argv, says, capsys):
    assert kd.main(["curve", *argv, "--id", "c", "--label", "x"]) == 2
    assert says in capsys.readouterr().err


def test_an_unknown_model_is_refused(capsys):
    with pytest.raises(SystemExit):
        kd.parse(["curve", "--model", "gaussian", "--x", "x=0:1", "--id", "c", "--label", "x"])
    assert "gaussian" in capsys.readouterr().err


def test_a_new_model_needs_no_change_to_the_core(monkeypatch):
    monkeypatch.setitem(kd.CURVE_MODELS, "half-life", kd.CurveModel(
        variables=("t", "h"), evaluate=lambda t, h: 0.5 ** (t / h), y="left", formula="left = 0.5^(t/h)"))
    text = draw(["curve", "--model", "half-life", "--x", "t=0:10", "--param", "h=2", "--mark", "2,4",
                 "--id", "hl", "--label", "Half-life"])
    assert [float(y) for y in _marked(text)] == [0.5, 0.25]
    assert "left = 0.5^(t/h)" in text


def test_the_example_is_drawn_from_its_run_toml():
    assert kd.run_folder(EXAMPLE, check=True) == 0
    text = (EXAMPLE / "poisson-yield-curve.svg").read_text(encoding="utf-8")
    assert [f"{float(y):.3f}" for y in _marked(text)] == ["0.905", "0.819", "0.670", "0.449"]
    assert (EXAMPLE / "poisson-yield-curve.html").read_text(encoding="utf-8").count("<tr data-x=") == 4
