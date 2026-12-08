"""K-maps drawn by ``scripts/knowledge_draw.py kmap`` for dl-05 (docs/knowledge-blueprints/digital-logic.md,
"Gaps and planned drawers"; council record 2026-12-07, C10).

* Every cell equals its truth table row, at the place a hand-written Gray order gives it, for every
  function of 2 and 3 inputs and a set of 4-input ones.
* Groups: every subset of the cells of a 3- and a 4-input map is accepted exactly when it is a
  subcube (worked out by algebra here, not on the map), and named by that subcube's term; the
  refusals (wrong size, not a rectangle, covering a 0) say why; wrapping groups are accepted.
* Both formats, byte-for-byte determinism, ``folder --check``, the predict mark and the stepper
  numbering, and the other drawers' default bytes unchanged.
* Where node is installed, the kit's stepper walks the truth table rows into their cells.
"""

from __future__ import annotations

import hashlib
import json
import re
import xml.etree.ElementTree as ET
from pathlib import Path

import pytest

import kit_dom
import test_knowledge_kit as kit
from test_knowledge_kit_gates import kd

ROOT = Path(__file__).resolve().parents[1]
EXAMPLE = ROOT / "knowledge-src" / "_example"
SVG = "{http://www.w3.org/2000/svg}"
# Gray order, written by hand: neighbours differ in one bit, and so do the two ends.
GRAY = {1: ["0", "1"], 2: ["00", "01", "11", "10"]}
WORKED = ["kmap", "--in", "A,B,C", "--out", "F=~A & ~B & ~C | ~A & B & ~C | ~A & B & C | A & B & C",
          "--expect", "F=10110001", "--group", "0,2", "--group", "3,7", "--id", "km", "--label", "x"]
BARE = ' data-kit-answer=""'


def draw(argv: list[str]) -> str:
    return kd.render(kd.parse(argv), base=ROOT)


def rows_of(n: int, column: int) -> list[tuple[str, str]]:
    """The truth table whose output column, read as a number with row 0 as the top bit, is ``column``."""
    bits = format(column, f"0{2 ** n}b")
    return kd.truth_rows([f"x{i}" for i in range(n)], {"y": lambda **env: int(bits[int(
        "".join(str(env[f"x{i}"]) for i in range(n)), 2)])})


def cells(svg: str) -> list[ET.Element]:
    """The drawn cells, top row first, left to right, by where their boxes are."""
    root = ET.fromstring(svg)
    found = [g for g in root.iter(f"{SVG}g") if g.get("class") == "kd-km-cell"]
    box = {id(g): g.find(f"{SVG}rect") for g in found}
    return sorted(found, key=lambda g: (float(box[id(g)].get("y")), float(box[id(g)].get("x"))))


def check_cells(n: int, column: int) -> None:
    rows = rows_of(n, column)
    km = kd.KMap([f"x{i}" for i in range(n)], "y", rows)
    order = [int(r + c, 2) for r in GRAY[n // 2] for c in GRAY[n - n // 2]]
    drawn = cells(kd.kmap_svg(km, "k", "x"))
    assert [int(g.get("data-row")) for g in drawn] == order
    for g in drawn:
        m = int(g.get("data-row"))
        assert (g.get("data-in"), g.get("data-value")) == rows[m]
        assert [t.text for t in g.iter(f"{SVG}text")] == [f"m{m}", rows[m][1]]
    table = kd.kmap_html(km, "k", "x")
    tds = re.findall(r'<td data-row="(\d+)" data-in="([01]+)" data-value="([01])">m(\d+): ([01])</td>', table)
    assert [int(t[0]) for t in tds] == order
    assert all((t[1], t[2]) == rows[int(t[0])] and t[3] == t[0] and t[4] == t[2] for t in tds)


@pytest.mark.parametrize("n", [2, 3])
def test_every_cell_of_every_function_equals_its_truth_table_row(n: int) -> None:
    for column in range(2 ** 2 ** n):
        check_cells(n, column)


@pytest.mark.parametrize("column", [0, 0xFFFF, 0xA0A0, 0x8421, 0x6996, 0x1234, 0xFEDC, 0x0F0F])
def test_every_cell_of_a_four_input_map_equals_its_truth_table_row(column: int) -> None:
    check_cells(4, column)


def test_rows_and_columns_run_in_gray_order() -> None:
    assert kd.gray(1) == GRAY[1] and kd.gray(2) == GRAY[2]
    for n in (2, 3, 4):
        svg = kd.kmap_svg(kd.KMap([f"x{i}" for i in range(n)], "y", rows_of(n, 1)), "k", "x")
        codes = [(float(t.get("x")), float(t.get("y")), t.get("text-anchor"), t.text)
                 for t in ET.fromstring(svg).iter(f"{SVG}text") if t.get("class") == "kd-km-code"]
        assert [c[3] for c in sorted(codes) if c[2] == "middle"] == GRAY[n - n // 2]
        assert [c[3] for c in sorted(codes, key=lambda c: c[1]) if c[2] == "end"] == GRAY[n // 2]
    table = draw([*WORKED, "--format", "html"])
    assert re.findall(r'<th scope="col">BC = (\d+)</th>', table) == GRAY[2]
    assert re.findall(r'<th scope="row">A = (\d)</th>', table) == GRAY[1]


def subcube_term(n: int, members: set[int], names: list[str]) -> str | None:
    """The product term of a set of minterms when it is a subcube (by algebra), else None."""
    fixed = [(v, (min(members) >> (n - 1 - v)) & 1) for v in range(n)
             if len({(m >> (n - 1 - v)) & 1 for m in members}) == 1]
    if len(members) != 2 ** (n - len(fixed)):
        return None
    return "".join(names[v] + ("" if bit else "'") for v, bit in fixed) or "1"


@pytest.mark.parametrize("n", [2, 3, 4])
def test_a_group_is_accepted_exactly_when_it_is_a_subcube(n: int) -> None:
    names = "ABCD"[:n]
    km = kd.KMap(list(names), "F", kd.truth_rows(list(names), {"F": "1"}))
    for mask in range(1, 2 ** 2 ** n):
        members = {m for m in range(2 ** n) if mask >> m & 1}
        want = subcube_term(n, members, list(names))
        try:
            got = km.group(sorted(members))
        except ValueError:
            assert want is None, members
        else:
            assert (got[0], got[1]) == (sorted(members), want), members


@pytest.mark.parametrize("ins, out, group, term", [
    ("A,B,C", "F=~C", "0,2,4,6", "C'"),                 # dl-05's predict: columns 00 and 10, edges wrap
    ("A,B,C", "F=~A & ~C", "0,2", "A'C'"),              # the worked example's wrapping pair
    ("A,B,C,D", "F=~B & ~D", "0,2,8,10", "B'D'"),       # the four corners
    ("A,B,C,D", "F=~B & D", "1,3,9,11", "B'D"),         # wraps top to bottom
    ("A,B,C,D", "F=1", ",".join(map(str, range(16))), "1"),
])
def test_wrapping_groups_are_accepted(ins: str, out: str, group: str, term: str) -> None:
    svg = draw(["kmap", "--in", ins, "--out", out, "--group", group, "--id", "k", "--label", "x"])
    g = [e for e in ET.fromstring(svg).iter(f"{SVG}g") if e.get("class") == "kd-km-group"]
    assert [(e.get("data-cells"), e.get("data-term")) for e in g] == [(group.replace(",", " "), term)]


@pytest.mark.parametrize("group, says", [
    ("0,1,2", "has 3 cells; a group holds 1, 2, 4, 8 or 16"),
    ("0,1,2,3,4,5", "has 6 cells"),
    ("0,3", "is not a rectangle on the map, even with the edges wrapping"),
    ("0,7", "is not a rectangle"),
    ("0,2,3,7", "is not a rectangle"),
    ("2,3,6,7", "covers row 6, where F is 0"),
    ("1,3", "covers row 1, where F is 0"),
    ("0,1,4,5", "covers rows 1, 4, 5, where F is 0"),
    ("0,0", "give distinct truth table rows from 0 to 7"),
    ("0,8", "give distinct truth table rows from 0 to 7"),
    ("0,x", "whole numbers"),
])
def test_bad_groups_are_refused(group: str, says: str, capsys) -> None:
    assert kd.main([*WORKED, "--group", group]) == 2
    assert says in capsys.readouterr().err


@pytest.mark.parametrize("argv, says", [
    (["kmap", "--in", "A", "--out", "F=A", "--id", "k", "--label", "x"], "2, 3 or 4 inputs"),
    (["kmap", "--in", "A,B,C,D,E", "--out", "F=A", "--id", "k", "--label", "x"], "2, 3 or 4 inputs"),
    (["kmap", "--in", "A,B", "--out", "F=A & B", "--expect", "F=0111", "--id", "k", "--label", "x"], "disagrees"),
])
def test_bad_maps_are_refused(argv: list[str], says: str, capsys) -> None:
    assert kd.main(argv) == 2
    assert says in capsys.readouterr().err


def test_the_worked_example_reads_its_sum_and_stays_in_its_view_box() -> None:
    svg = draw(WORKED)
    root = ET.fromstring(svg)
    assert root.get("class") == "kd kd-kmap" and root.get("role") == "img" and root.get("aria-label") == "x"
    _, _, width, height = map(float, root.get("viewBox").split())
    read = [t for t in root.iter(f"{SVG}text") if t.get("class") == "kd-read"]
    assert [t.text for t in read] == ["F = A'C' + BC"]
    for el in root.iter():
        for key in ("x", "y"):
            if el.get(key) is not None:
                assert 0 <= float(el.get(key)) <= (width if key == "x" else height)
        # Every point a path moves or draws to (an arc's end point after its radii and flags).
        for x, y in re.findall(r"(?:[ML]|A\S+ \S+ \S+ \S+ \S+ )(-?[\d.]+) (-?[\d.]+)", el.get("d") or ""):
            assert 0 <= float(x) <= width and 0 <= float(y) <= height
    table = draw([*WORKED, "--format", "html"])
    assert table.startswith('<table class="kd-table kd-km-table" id="km-table"><caption>x</caption>')
    assert ('<ul class="kd-km-groups" id="km-groups"><li data-group="0" data-cells="0 2">A&#x27;C&#x27;: m0, m2</li>'
            '<li data-group="1" data-cells="3 7">BC: m3, m7</li></ul><p class="kd-read">F = A&#x27;C&#x27; + BC</p>'
            ) in table
    without = draw(WORKED[:7] + WORKED[11:])
    assert "kd-read" not in without and "kd-km-group" not in without


def test_same_input_gives_the_same_bytes(tmp_path: Path) -> None:
    for fmt in ("svg", "html"):
        assert kd.main([*WORKED, "--format", fmt, "-o", str(tmp_path / f"one.{fmt}")]) == 0
        assert kd.main([*WORKED, "--format", fmt, "-o", str(tmp_path / f"two.{fmt}")]) == 0
        assert (tmp_path / f"one.{fmt}").read_bytes() == (tmp_path / f"two.{fmt}").read_bytes()


def test_the_example_folder_lists_the_worked_k_map_and_passes_check() -> None:
    listed = {target.name: argv for target, argv in kd.pictures(EXAMPLE)}
    assert listed["worked-kmap.svg"][0] == "kmap" and listed["worked-kmap.html"][0] == "kmap"
    assert kd.main(["folder", str(EXAMPLE), "--check"]) == 0


def test_folder_check_regenerates_and_catches_a_changed_map(tmp_path: Path, capsys) -> None:
    pictures = [("km.svg", WORKED), ("km.html", [*WORKED, "--format", "html"]),
                ("ask.svg", [*WORKED, "--answer", "0", "--steps"])]
    (tmp_path / "run.toml").write_text("".join(
        f"[[picture]]\nout = {json.dumps(out)}\nargv = {json.dumps(argv)}\n" for out, argv in pictures),
        encoding="utf-8")
    assert kd.main(["folder", str(tmp_path)]) == 0
    assert kd.main(["folder", str(tmp_path), "--check"]) == 0
    (tmp_path / "km.svg").write_text(draw([*WORKED[:-4], "--id", "km", "--label", "y"]), encoding="utf-8")
    assert kd.main(["folder", str(tmp_path), "--check"]) == 1
    assert "differs: km.svg" in capsys.readouterr().out


# --- predict mark and stepper numbering -----------------------------------------------------------

def test_answer_marks_only_that_group_and_the_sum_line() -> None:
    plain, marked = draw(WORKED), draw([*WORKED, "--answer", "0"])
    found = [(e.tag.replace(SVG, ""), e.get("class"), e.get("data-group")) for e in ET.fromstring(marked).iter()
             if e.get("data-kit-answer") is not None]
    assert found == [("g", "kd-km-group", "0"), ("text", "kd-read", None)]
    assert marked.replace(BARE, "") == plain
    table = draw([*WORKED, "--format", "html", "--answer", "1", "--answer-for", "ask"])
    assert re.findall(r'<(\w+)( data-group="\d")?[^>]*data-kit-answer="ask"', table) == [
        ("li", ' data-group="1"'), ("p", "")]
    assert table.replace(' data-kit-answer="ask"', "") == draw([*WORKED, "--format", "html"])


@pytest.mark.parametrize("extra, says", [
    (["--answer", "2"], "--answer 2: not a group; give 0 to 1"),
    (["--answer", "x"], "invalid int value"),
    (["--answer-for", "ask"], "--answer-for needs --answer"),
    (["--steps", "--format", "html"], "--steps marks the parts of the svg picture"),
])
def test_bad_marks_are_refused(extra: list[str], says: str, capsys) -> None:
    with pytest.raises(SystemExit) as stop:
        kd.main([*WORKED, *extra])
    assert stop.value.code == 2 and says in capsys.readouterr().err
    with pytest.raises(SystemExit):
        kd.main(["kmap", "--in", "A,B", "--out", "F=A", "--answer", "0", "--id", "k", "--label", "x"])
    assert "there are no groups" in capsys.readouterr().err


def test_steps_number_each_row_its_cell_then_each_group() -> None:
    svg = draw([*WORKED, "--steps"])
    at = {(e.get("class"), e.get("data-row") or e.get("data-group")): e.get("data-kit-at")
          for e in ET.fromstring(svg).iter() if e.get("data-kit-at") is not None}
    assert at == {**{("kd-km-cell", str(m)): str(m) for m in range(8)},
                  ("kd-km-group", "0"): "8", ("kd-km-group", "1"): "9"}
    assert re.sub(r' data-kit-at="\d+"', "", svg) == draw(WORKED)
    table = draw(["truth-table", "--in", "A,B,C", "--out", "F=~C", "--id", "t", "--label", "x", "--steps"])
    rows = [e for e in ET.fromstring(table).iter(f"{SVG}g") if e.get("class") == "kd-tt-row"]
    assert [(e.get("data-row"), e.get("data-kit-at")) for e in rows] == [(str(r), str(r)) for r in range(8)]


# Today's bytes, from the drawers before kmap existed: the other drawers' defaults never move.
UNCHANGED_SHA256 = {
    ("truth-table", "--in", "a,b,c", "--out", "y=a&b|c", "--out", "z=a^b", "--id", "t", "--label", "x"):
        "cb0ee3318b98deb67171e82fd46c62e2ded0beb25708adcb0ecb7693aa47e7a0",
    ("truth-table", "--in", "a,b,c", "--out", "y=a&b|c", "--out", "z=a^b", "--id", "t", "--label", "x",
     "--format", "html"): "e1d31f8f54cfd5900f1e9d508017a1d9f76070fe8631e4ffba04b69e76e55c2a",
    ("gate", "--type", "nand", "--in", "a,b", "--id", "g", "--label", "x"):
        "75ddda3ff29d5f6797b10598d355aa3eaf4ebd2b68153987ce036c7be780c3c0",
    ("gate", "--type", "nand", "--in", "a,b", "--id", "g", "--label", "x", "--format", "html"):
        "a49c403d3f909e1f486a270c05e2b2713e0e251c9be5a243939125df5011244d",
}


@pytest.mark.parametrize("argv", list(UNCHANGED_SHA256))
def test_other_drawers_keep_their_default_bytes(argv: tuple[str, ...]) -> None:
    assert hashlib.sha256(draw(list(argv)).encode()).hexdigest() == UNCHANGED_SHA256[argv]


# dl-05's central picture in predict mode: the truth table beside its map, the stepper moving each
# row into its cell and then drawing the group, which waits (with the sum line) for the first step.
PREDICT = ["kmap", "--in", "A,B,C", "--out", "F=~C", "--expect", "F=10101010", "--group", "0,2,4,6",
           "--answer", "0", "--steps", "--id", "km", "--label", "K-map of F, 1 for rows 0, 2, 4 and 6"]


def stepper_page() -> str:
    table = draw(["truth-table", "--in", "A,B,C", "--out", "F=~C", "--steps", "--id", "tt",
                  "--label", "Truth table of F"])
    steps = [f"<li>Row {m} goes into cell m{m}.</li>" for m in range(8)] + ["<li>Columns 00 and 10 wrap: F = C'.</li>"]
    return (f'<div class="stepper" id="ask" data-kit="stepper" data-kit-predict data-kit-dim>{table}{draw(PREDICT)}'
            f'<ol data-kit-steps>{"".join(steps)}</ol><div class="kit-ctl"><div class="kit-btns" role="group" '
            'aria-label="Walk through the map"><button type="button" data-kit-back>Back</button>'
            '<button type="button" data-kit-next>Next</button></div><p data-kit-readout aria-live="polite">'
            "Can the cells in columns 00 and 10 be grouped? Predict, then press Next.</p></div></div>")


def test_the_predict_picture_follows_the_stepper_contract() -> None:
    html = stepper_page()
    assert kit.stepper_problems(html) == [] and kit.predict_problems(kit.parse(html)) == []


@pytest.mark.skipif(kit_dom.NODE is None, reason="node is not installed")
def test_the_stepper_moves_each_row_into_its_cell_then_draws_the_group(tmp_path: Path) -> None:
    scripts = [kit.CURRENT / "core.js", kit.CURRENT / "stepper.js"]
    load, *steps = kit_dom.run(stepper_page(), scripts, [("[data-kit-next]", 0)] * 9, tmp_path)
    hidden = [(n.tag, n.attrs.get("class")) for n in load.walk() if "kit-hidden" in n.classes()]
    assert hidden == [("g", "kd-km-group kit-hidden"), ("text", "kd-read kit-hidden")]
    for k, snap in enumerate(steps):
        on = sorted((n.attrs.get("id"), n.attrs.get("data-kit-at")) for n in snap.walk() if "is-on" in n.classes()
                    and n.attrs.get("data-kit-at") is not None)
        want = [("km-g0", "8")] if k == 8 else [(f"km-m{k}", str(k)), (f"tt-r{k}", str(k))]
        assert on == want, k
        assert not [n for n in snap.walk() if "kit-hidden" in n.classes()], k
