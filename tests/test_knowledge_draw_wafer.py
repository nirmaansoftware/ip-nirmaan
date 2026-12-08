"""The wafer map drawer in ``scripts/knowledge_draw.py`` (course "Testing chips in the factory",
docs/knowledge-blueprints/testing-chips-in-the-factory.md, "Gaps and planned drawers"; lessons tcf-03,
tcf-04, tcf-06 and tcf-08).

* Whole dies against an independent loop: a die is whole when its farthest corner from the centre is
  inside the circle or on it, worked out here in exact fractions, for several radii, die sizes and
  offsets. The teaching wafer is pinned: radius 5 holds 60 dies of 1 x 1 and 12 of 2 x 2.
* Bins against an independent count: a defect lies in the die found by flooring its coordinates;
  tcf-04's nine defects give 51 of 60 good dies and 7 of 12.
* The markup: one rect per die with an id and ``data-bin``, defect dots, a legend, no colours; bins
  told apart by hatching drawn as lines; a seeded wafer uses Python's ``random.Random(seed)`` and
  shows the seed and count; one group per state for the stepper.
* Bad specs fail cleanly, the HTML table holds the counts, and ``folder --check`` passes.
"""

from __future__ import annotations

import math
import random
import re
import xml.etree.ElementTree as ET
from fractions import Fraction as F
from pathlib import Path

import pytest

from test_knowledge_draw import ROOT, SVG, _assert_accessible, kd
from test_knowledge_kit import stepper_problems

EXAMPLE = ROOT / "knowledge-src" / "_example"
# tcf-04: one defect at the centre of each of tcf-03's nine failing dies (their lower-left corners).
FAILING = [(3, -3), (3, -2), (3, -1), (3, 0), (3, 1), (-3, 2), (-1, -1), (1, 3), (-4, -1)]
TEACHING = {"radius": 5, "die": [1, 1], "defects": [[x + 0.5, y + 0.5] for x, y in FAILING]}


def whole_by_farthest_corner(r: F, w: F, h: F, ox: F, oy: F) -> set[tuple[int, int]]:
    """Every die (i, j) whose farthest corner is within r: an independent loop over a wide box."""
    out = set()
    span = int(r / min(w, h)) + 3
    for i in range(-span, span + 1):
        for j in range(-span, span + 1):
            x0, y0 = ox + i * w, oy + j * h
            far_x = max(x0 * x0, (x0 + w) * (x0 + w))
            far_y = max(y0 * y0, (y0 + h) * (y0 + h))
            if far_x + far_y <= r * r:
                out.add((i, j))
    return out


def _dies(root: ET.Element) -> list[ET.Element]:
    return [e for e in root.iter(f"{SVG}rect") if "kd-wf-die" in (e.get("class") or "").split()]


def _bins(root: ET.Element) -> dict[str, int]:
    counts: dict[str, int] = {}
    for die in _dies(root):
        counts[die.get("data-bin")] = counts.get(die.get("data-bin"), 0) + 1
    return counts


def test_the_teaching_wafer_holds_60_small_dies_and_12_big_ones():
    assert len(kd.whole_dies(F(5), F(1), F(1), F(0), F(0))) == 60
    assert len(kd.whole_dies(F(5), F(2), F(2), F(0), F(0))) == 12


@pytest.mark.parametrize("r, w, h, ox, oy", [
    (5, 1, 1, 0, 0), (5, 2, 2, 0, 0), (5, 1, 1, F(1, 2), F(1, 2)), (5, F(3, 2), 1, F(1, 4), 0),
    (7, F(7, 10), F(13, 10), F(-3, 10), F(1, 3)), (F(5, 2), 1, 2, 0, 1), (10, 3, 2, 1, 1), (1, 2, 2, 0, 0),
])
def test_whole_dies_match_an_independent_loop(r, w, h, ox, oy):
    got = kd.whole_dies(F(r), F(w), F(h), F(ox), F(oy))
    assert len(got) == len(set(got))
    assert set(got) == whole_by_farthest_corner(F(r), F(w), F(h), F(ox), F(oy))


def test_a_die_touching_the_circle_counts_as_whole():
    # Radius 5 passes exactly through the corners (3, 4) and (4, 3): exact arithmetic keeps those dies.
    dies = set(kd.whole_dies(F(5), F(1), F(1), F(0), F(0)))
    assert (2, 3) in dies and (3, 2) in dies and (-3, -4) in dies and (-4, -3) in dies
    assert (3, 3) not in dies  # its far corner (4, 4) is outside


def test_dies_are_listed_in_probe_order_row_by_row_from_the_top_turning_at_each_end():
    dies = kd.whole_dies(F(5), F(1), F(1), F(0), F(0))
    rows: list[list[tuple[int, int]]] = []
    for die in dies:
        if not rows or rows[-1][0][1] != die[1]:
            rows.append([])
        rows[-1].append(die)
    assert [r[0][1] for r in rows] == list(range(3, -5, -1))
    for k, row in enumerate(rows):
        xs = [i for i, _ in row]
        assert xs == (sorted(xs) if k % 2 == 0 else sorted(xs, reverse=True))


def _spec(**extra) -> dict:
    return {**TEACHING, **extra}


@pytest.mark.parametrize("die, good, total", [([1, 1], 51, 60), ([2, 2], 7, 12)])
def test_tcf04_defects_leave_51_of_60_and_7_of_12(die, good, total):
    wafer = kd.load_wafer(_spec(die=die))
    root = _assert_accessible(kd.wafer_svg(wafer, "wf", "Teaching wafer"), "Teaching wafer")
    assert _bins(root) == {"pass": good, "fail": total - good}
    side = die[0]
    for rect in _dies(root):
        i, j = map(int, rect.get("data-die").split(","))
        hit = any(math.floor(x / side) == i and math.floor(y / side) == j for x, y in TEACHING["defects"])
        assert rect.get("data-bin") == ("fail" if hit else "pass"), rect.get("data-die")


def test_counts_match_an_independent_loop_for_seeded_defects():
    spec = {"radius": 6, "die": [1.5, 1], "offset": [0.25, 0], "seed": 11, "count": 25}
    wafer = kd.load_wafer(spec)
    root = ET.fromstring(kd.wafer_svg(wafer, "wf", "Seeded"))
    defects = [(F(c.get("data-x")), F(c.get("data-y"))) for c in root.iter(f"{SVG}circle")
               if c.get("class") == "kd-wf-defect"]
    assert len(defects) == 25 and all(x * x + y * y <= 36 for x, y in defects)
    whole = whole_by_farthest_corner(F(6), F(3, 2), F(1), F(1, 4), F(0))
    bad = {(math.floor((x - F(1, 4)) / F(3, 2)), math.floor(y)) for x, y in defects} & whole
    assert _bins(root) == {"pass": len(whole) - len(bad), "fail": len(bad)}


def test_a_seeded_wafer_uses_pythons_own_generator_and_shows_seed_and_count():
    spec = {"radius": 5, "die": [1, 1], "seed": 7, "count": 9}
    text = kd.wafer_svg(kd.load_wafer(spec), "wf", "Seeded wafer")
    assert text == kd.wafer_svg(kd.load_wafer(spec), "wf", "Seeded wafer")
    root = ET.fromstring(text)
    words = "9 defects placed by Python's random.Random(7)"
    assert words in root.get("aria-label")
    assert any(words in (t.text or "") for t in root.iter(f"{SVG}text"))
    rng, want = random.Random(7), []
    while len(want) < 9:  # the documented recipe: uniform in the square, kept inside the circle
        x, y = (F(f"{(2 * rng.random() - 1) * 5:.2f}") for _ in range(2))
        if x * x + y * y <= 25:
            want.append((x, y))
    got = [(F(c.get("data-x")), F(c.get("data-y"))) for c in root.iter(f"{SVG}circle")
           if c.get("class") == "kd-wf-defect"]
    assert got == want
    assert "random.Random(7)" in kd.wafer_html(kd.load_wafer(spec), "wf", "Seeded wafer")


BINNED = _spec(
    defects=[],
    bin=[{"name": "pass", "hard": "good"}, {"name": "continuity", "hard": "reject"},
         {"name": "leakage", "hard": "reject"}, {"name": "function", "hard": "reject"}],
    assign={"3,-3": "continuity", "3,-2": "continuity", "3,-1": "leakage", "3,0": "leakage", "3,1": "leakage",
            "-3,2": "function", "-1,-1": "function", "1,3": "function", "-4,-1": "function"})


def test_soft_bins_map_to_hard_bins_and_are_told_apart_without_colour():
    wafer = kd.load_wafer(BINNED)
    text = kd.wafer_svg(wafer, "wf", "Soft bins")
    root = _assert_accessible(text, "Soft bins")
    assert _bins(root) == {"pass": 51, "continuity": 2, "leakage": 3, "function": 4}
    # Each failing bin has its own hatching, drawn as lines over its dies; the first bin has none.
    hatch = {(e.get("class") or "").split()[-1]: e.get("d") for e in root.iter(f"{SVG}path")
             if "kd-wf-hatch" in (e.get("class") or "")}
    assert set(hatch) == {"kd-wf-b1", "kd-wf-b2", "kd-wf-b3"} and len(set(hatch.values())) == 3
    for rect in _dies(root):
        k = ["pass", "continuity", "leakage", "function"].index(rect.get("data-bin"))
        assert f"kd-wf-b{k}" in rect.get("class").split()
    legend = [t.text for t in root.iter(f"{SVG}text") if t.get("class") == "kd-wf-key"]
    assert legend == ["pass (hard bin good)", "continuity (hard bin reject)", "leakage (hard bin reject)",
                      "function (hard bin reject)"]
    table = kd.wafer_html(wafer, "wf", "Soft bins")
    assert '<tr data-state="0" data-bin="leakage" data-count="3" data-total="60">' in table
    assert re.search(r'data-hard="reject" data-count="9" data-total="60">.*?<td>15%</td>', table)
    assert re.search(r'data-bin="pass" data-count="51" data-total="60">.*?<td>85%</td>', table)


def test_states_are_one_group_each_for_the_stepper():
    spec = _spec(state=[{"die": [1, 1]}, {"die": [2, 2], "at": 3}])
    text = kd.wafer_svg(kd.load_wafer(spec), "wf", "Two cuts")
    root = ET.fromstring(text)
    groups = [g for g in root.iter(f"{SVG}g") if g.get("class") == "kd-wf-state"]
    assert [(g.get("data-state"), g.get("data-kit-at")) for g in groups] == [("0", "0"), ("1", "3")]
    assert [len(_dies(g)) for g in groups] == [60, 12]
    assert [g.get("data-good") for g in groups] == ["51", "7"]
    ids = [e.get("id") for e in root.iter() if e.get("id")]
    assert len(ids) == len(set(ids))
    texts = [t.text for t in root.iter(f"{SVG}text")]
    assert "60 dies of 1 x 1" in texts and "12 dies of 2 x 2" in texts
    assert "pass: 7 of 12, 58.3%" in texts
    stepper = (f'<div data-kit="stepper">{text}<ol data-kit-steps><li>Small dies.</li><li>One.</li><li>Two.</li>'
               '<li>Big dies.</li></ol><div class="kit-ctl"><button type="button" data-kit-back>Back</button>'
               '<button type="button" data-kit-next>Next</button></div>'
               '<p data-kit-readout aria-live="polite">Which cut keeps more good dies?</p></div>')
    assert [p for p in stepper_problems(stepper) if "every step has a part" not in p] == []


def test_a_probe_state_fills_the_map_die_by_die_and_marks_dies():
    spec = {"radius": 5, "die": [1, 1], "state": [{"probed": 0}, {"probed": 10, "mark": ["0,3"]}, {}]}
    root = ET.fromstring(kd.wafer_svg(kd.load_wafer(spec), "wf", "Probing"))
    groups = [g for g in root.iter(f"{SVG}g") if g.get("class") == "kd-wf-state"]
    todo = [sum("kd-wf-todo" in r.get("class") for r in _dies(g)) for g in groups]
    assert todo == [60, 50, 0]
    order = kd.whole_dies(F(5), F(1), F(1), F(0), F(0))
    probed = [tuple(map(int, r.get("data-die").split(","))) for r in _dies(groups[1]) if "kd-wf-todo" not in r.get("class")]
    assert probed == order[:10]
    marks = [r.get("data-die") for r in root.iter(f"{SVG}rect") if r.get("class") == "kd-wf-mark"]
    assert marks == ["0,3"]
    assert "probed 10 of 60" in [t.text for t in groups[1].iter(f"{SVG}text")]


@pytest.mark.parametrize("spec, says", [
    ({"die": [1, 1]}, "radius"),
    ({"radius": 0, "die": [1, 1]}, "radius"),
    ({"radius": 5, "die": [0, 1]}, "die"),
    ({"radius": 5, "die": [9, 9]}, "no whole die"),
    ({"radius": 5, "die": [1, 1], "defects": [[9, 9]]}, "outside"),
    ({"radius": 5, "die": [1, 1], "seed": 3}, "seed and count"),
    ({"radius": 5, "die": [1, 1], "seed": 3, "count": 2, "defects": [[0, 0]]}, "either"),
    ({"radius": 5, "die": [1, 1], "bin": [{"name": "good"}], "defects": [[0.5, 0.5]]}, "no bin"),
    ({"radius": 5, "die": [1, 1], "assign": {"9,9": "fail"}}, "not a whole die"),
    ({"radius": 5, "die": [1, 1], "assign": {"0,0": "maybe"}}, "not a bin"),
    ({"radius": 5, "die": [1, 1], "bin": [{"name": "a", "hard": "x"}, {"name": "b"}]}, "hard"),
    ({"radius": 5, "die": [1, 1], "assign": {"0,0": "fail"}, "state": [{"die": [2, 2]}]}, "assign"),
    ({"radius": 5, "die": [1, 1], "state": [{"probed": 61}]}, "probed"),
    ({"radius": 5, "die": [1, 1], "state": [{"mark": ["7,7"]}]}, "not a whole die"),
    ({"radius": 5, "die": [1, 1], "state": [{}] * 5}, "states"),
    ({"radius": 5, "die": [1, 1], "colour": "red"}, "colour"),
])
def test_bad_specs_are_refused(spec, says):
    with pytest.raises(ValueError, match=says):
        kd.load_wafer(spec)


def test_the_example_is_drawn_from_its_run_toml(tmp_path):
    assert kd.run_folder(EXAMPLE, check=True) == 0
    text = (EXAMPLE / "teaching-wafer.svg").read_text(encoding="utf-8")
    root = ET.fromstring(text)
    groups = [g for g in root.iter(f"{SVG}g") if g.get("class") == "kd-wf-state"]
    assert [(g.get("data-dies"), g.get("data-good")) for g in groups] == [("60", "51"), ("12", "7")]
    table = (EXAMPLE / "teaching-wafer.html").read_text(encoding="utf-8")
    assert table.count("<tr data-state=") == 4
    assert kd.main(["wafer", "--spec", str(EXAMPLE / "teaching-wafer.toml"), "--id", "wf", "--label", "x",
                    "-o", str(tmp_path / "w.svg")]) == 0


def test_a_bad_spec_on_the_command_line_exits_2(tmp_path, capsys):
    (tmp_path / "w.toml").write_text("radius = 5\ndie = [1, 1]\ndefects = [[9, 0]]\n", encoding="utf-8")
    assert kd.main(["wafer", "--spec", str(tmp_path / "w.toml"), "--id", "wf", "--label", "x"]) == 2
    assert "outside" in capsys.readouterr().err


def test_every_committed_knowledge_src_drawing_is_unchanged():
    folders = [d for d in sorted((ROOT / "knowledge-src").iterdir()) if (d / "run.toml").is_file()]
    assert folders and all(kd.run_folder(d, check=True) == 0 for d in folders)
