"""The knowledge kit's state machine player, site/knowledge/kit/v1/fsm.js, and the ``fsm`` drawing of
scripts/knowledge_draw.py (council record 2026-12-07, C9 to C12; Wave 0 item W0-8).

* Budget and APIs: the file stays within its 3,000 bytes, a page with the player stays within the
  12,000 kit bytes it may load, and the script calls no banned API and reads only stored data.
* Stored steps: every clock the player can show is worked out by Python at build time. The steps
  are compared with references written here from what the machines are for, not from their state
  tables: a 1, 0, 1 detector as a Moore and as a Mealy machine (every input sequence of eight
  clocks) and a traffic light.
* The data is checked: a state with no way out, or two, for some input value is refused.
* Markup contract: a lesson's player is the drawn SVG and table of ``knowledge_draw.py fsm`` inside
  one ``data-kit="fsm"`` element with Back, Next and a readout, and optionally predict mode
  (``data-kit-predict``, ``data-kit-answer``, as for the stepper). Checked on the committed example
  (knowledge-src/_example/detector.toml), with broken copies that the check must catch.
* Predict mode, run under node (tests/kit_dom.py): the answers are hidden once the player is set up,
  shown at its first step and never hidden again; without the setup nothing is hidden.

Checked in a browser instead (recorded in a lesson's fact-check file): that the readout is
announced, that focus stays on a button at either end, and that the diagram reads at 390 px.
"""

from __future__ import annotations

import itertools
import re
import tomllib
from pathlib import Path

import kit_dom
import pytest

from test_knowledge_draw import _assert_accessible, kd
from test_knowledge_kit import (BANNED_JS, CEILINGS, CURRENT, PAGE_KIT, Node, _is_button, _kit, _kit_load,
                                answer_problems, parse, predict_problems)

ROOT = Path(__file__).resolve().parent.parent
EXAMPLE = ROOT / "knowledge-src" / "_example"
FSM_JS = CURRENT / "fsm.js"


def _read(path: Path) -> str:
    return path.read_text(encoding="utf-8")


# ---- Budget and APIs -------------------------------------------------------------------


FSM_CSS = CURRENT / "fsm.css"
# The kit a lesson with the player, a stepper and a quiz links, in order.
HEAD = "".join(f'<link rel="stylesheet" href="/knowledge/kit/v1/{n}">' for n in ("kit.css", "fsm.css")) + "".join(
    f'<script src="/knowledge/kit/v1/{n}" defer></script>' for n in ("core.js", "stepper.js", "quiz.js", "fsm.js"))


@pytest.mark.parametrize("path", [FSM_JS, FSM_CSS], ids=lambda p: p.name)
def test_fsm_files_stay_within_their_ceilings(path: Path) -> None:
    assert CEILINGS[path.name] == 3_000
    assert path.stat().st_size <= 3_000


def test_the_page_budget_counts_the_component_stylesheet() -> None:
    # The page budget test reads every kit file a page links, stylesheets included.
    names = [n for _, n in _kit_load(HEAD)]
    assert names == ["kit.css", "fsm.css", "core.js", "stepper.js", "quiz.js", "fsm.js"]
    load = sum((CURRENT / n).stat().st_size for n in names)
    assert load <= PAGE_KIT, load


def test_fsm_css_keeps_kit_css_untouched_and_moves_nothing() -> None:
    css = _read(FSM_CSS)
    assert "kd-fsm" not in _read(CURRENT / "kit.css")
    assert not re.search(r"\b(?:transition|animation)\b", css)


def test_fsm_js_uses_no_banned_api_and_never_runs_forever() -> None:
    js = _read(FSM_JS)
    for label, pattern in BANNED_JS.items():
        assert not re.search(pattern, js), label
    assert "Infinity" not in js and "setTimeout" not in js


def test_fsm_js_reads_only_what_the_draw_step_stores() -> None:
    js = _read(FSM_JS)
    direct = set(re.findall(r"dataset\.(\w+)", js))
    assert direct == {"kitSay", "kitStep", "state", "t"}, direct
    keys = re.search(r"const KEY = \{([^}]*)\}", js).group(1)
    assert set(re.findall(r"'(\w+)'", keys)) == {"clock", "state", "in", "out", "next"}
    table = _read(EXAMPLE / "detector-fsm.html")
    for attr in ("data-clock", "data-state", "data-in", "data-out", "data-t", "data-next"):
        assert f' {attr}="' in table, attr


# ---- References --------------------------------------------------------------------------

DETECTOR_MOORE = tomllib.loads(_read(EXAMPLE / "detector.toml"))

DETECTOR_MEALY = {
    "kind": "mealy", "inputs": ["x"], "outputs": ["y"], "reset": "A", "sequence": ["1"],
    "states": [{"name": "A"}, {"name": "B"}, {"name": "C"}],
    "transitions": [
        {"from": "A", "to": "A", "on": "0", "out": "0"},
        {"from": "A", "to": "B", "on": "1", "out": "0"},
        {"from": "B", "to": "B", "on": "1", "out": "0"},
        {"from": "B", "to": "C", "on": "0", "out": "0"},
        {"from": "C", "to": "A", "on": "0", "out": "0"},
        {"from": "C", "to": "B", "on": "1", "out": "1"},
    ],
}

# Green, then yellow, then red, then green again; t (the timer) moves it on, w (a walk button)
# is read but changes nothing, to exercise a don't-care in a pattern. Outputs are lamps r, y, g.
TRAFFIC = {
    "kind": "moore", "inputs": ["t", "w"], "outputs": ["r", "y", "g"], "reset": "G",
    "sequence": ["00", "10", "01", "11", "00", "10", "11", "00", "01", "10"],
    "states": [{"name": "G", "out": "001"}, {"name": "Y", "out": "010"}, {"name": "R", "out": "100"}],
    "transitions": [
        {"from": "G", "to": "G", "on": "0-"}, {"from": "G", "to": "Y", "on": "1-"},
        {"from": "Y", "to": "Y", "on": "0-"}, {"from": "Y", "to": "R", "on": ["10", "11"]},
        {"from": "R", "to": "R", "on": ["00", "01"]}, {"from": "R", "to": "G", "on": "1-"},
    ],
}


def _with(spec: dict, sequence: list[str]) -> dict:
    return {**spec, "sequence": sequence}


def _seen(history: list[str]) -> str:
    """How much of 1, 0, 1 the inputs so far end with (the detector's memory), as A, B, C or D."""
    tail = "".join(history)
    for k, state in ((3, "D"), (2, "C"), (1, "B")):
        if tail.endswith("101"[:k]):
            return state
    return "A"


SEQUENCES = [list(p) for p in itertools.product("01", repeat=8)]


@pytest.mark.parametrize("seq", SEQUENCES, ids="".join)
def test_moore_detector_matches_the_reference(seq: list[str]) -> None:
    steps = kd.fsm_steps(kd.load_fsm(_with(DETECTOR_MOORE, seq)))
    for k, step in enumerate(steps):
        before, after = seq[:k], seq[:k + 1]
        # Moore: the output in clock k depends only on the inputs before it.
        assert step["out"] == ("1" if "".join(before).endswith("101") else "0"), (seq, k)
        assert (step["state"], step["in"], step["next"]) == (_seen(before), seq[k], _seen(after)), (seq, k)
        assert step["clock"] == k + 1


@pytest.mark.parametrize("seq", SEQUENCES, ids="".join)
def test_mealy_detector_matches_the_reference(seq: list[str]) -> None:
    steps = kd.fsm_steps(kd.load_fsm(_with(DETECTOR_MEALY, seq)))
    # Mealy: the output in clock k also sees that clock's input, one clock sooner than Moore.
    assert [s["out"] for s in steps] == ["1" if "".join(seq[:k + 1]).endswith("101") else "0"
                                         for k in range(len(seq))]


def test_traffic_light_matches_the_reference() -> None:
    machine = kd.load_fsm(TRAFFIC)
    lamps = {"G": "001", "Y": "010", "R": "100"}
    for k, step in enumerate(kd.fsm_steps(machine)):
        moves = sum(v[0] == "1" for v in TRAFFIC["sequence"][:k])
        state = "GYR"[moves % 3]
        assert (step["state"], step["out"]) == (state, lamps[state]), k
        assert step["next"] == "GYR"[(moves + (TRAFFIC["sequence"][k][0] == "1")) % 3], k


def test_the_taken_transition_is_the_drawn_arrow_from_state_to_next() -> None:
    for spec in (DETECTOR_MOORE, DETECTOR_MEALY, TRAFFIC):
        machine = kd.load_fsm(spec)
        for step in kd.fsm_steps(machine):
            src, dst, pats, out = machine.transitions[step["t"]]
            assert (src, dst) == (step["state"], step["next"])
            assert any(all(p in ("-", b) for p, b in zip(pat, step["in"])) for pat in pats)
            if machine.kind == "mealy":
                assert out == step["out"]


@pytest.mark.parametrize(("change", "message"), [
    (lambda s: s["transitions"].pop(), "has 0 transitions"),
    (lambda s: s["transitions"][0].update(on="-"), "has 2 transitions"),
    (lambda s: s["transitions"].append({"from": "A", "to": "A", "on": "1"}), "one transition per pair"),
    (lambda s: s["states"][0].pop("out"), "a Moore state has out"),
    (lambda s: s["transitions"][0].update(on="01"), "each 'on' pattern has 1"),
    (lambda s: s.update(reset="Z"), "reset names one of the states"),
    (lambda s: s.update(sequence=["2"]), "each sequence entry"),
    (lambda s: s.update(kind="mixed"), "kind is"),
])
def test_bad_machines_are_refused(change, message: str) -> None:
    spec = tomllib.loads(_read(EXAMPLE / "detector.toml"))
    change(spec)
    with pytest.raises(ValueError, match=re.escape(message)):
        kd.load_fsm(spec)


def test_command_line_draws_the_same_bytes_and_refuses_a_bad_file(tmp_path, capsys) -> None:
    argv = ["fsm", "--spec", str(EXAMPLE / "detector.toml"), "--id", "det", "--label", "x"]
    assert kd.main([*argv, "-o", str(tmp_path / "one.svg")]) == 0
    assert kd.main([*argv, "-o", str(tmp_path / "two.svg")]) == 0
    assert (tmp_path / "one.svg").read_bytes() == (tmp_path / "two.svg").read_bytes()
    bad = tmp_path / "bad.toml"
    bad.write_text(_read(EXAMPLE / "detector.toml").replace('{ from = "A", to = "A", on = "0" },', ""),
                   encoding="utf-8")
    assert kd.main(["fsm", "--spec", str(bad), "--id", "b", "--label", "x"]) == 2
    assert "state A on input 0 has 0 transitions" in capsys.readouterr().err


# ---- The drawing -------------------------------------------------------------------------


@pytest.mark.parametrize("spec", [DETECTOR_MOORE, DETECTOR_MEALY, TRAFFIC], ids=["moore", "mealy", "traffic"])
def test_the_diagram_is_accessible_and_fits_its_view_box(spec: dict) -> None:
    machine = kd.load_fsm(spec)
    root = _assert_accessible(kd.fsm_svg(machine, "m", "A machine"), "A machine")
    size = float(root.get("viewBox").split()[2])
    # Legible at 390 px: a machine of up to four states is drawn at least 0.8 of its size.
    assert size <= 390 / 0.8
    svg = "{http://www.w3.org/2000/svg}"
    for el in root.iter():
        for attr in ("x", "y", "cx", "cy"):
            if el.get(attr) is not None:
                assert 0 <= float(el.get(attr)) <= size, (el.tag, attr, el.get(attr))
    states = [g for g in root.iter(f"{svg}g") if g.get("class") == "kd-state"]
    arcs = [g for g in root.iter(f"{svg}g") if g.get("class") == "kd-arc"]
    assert [g.get("data-state") for g in states] == [n for n, _ in machine.states]
    assert [(g.get("data-from"), g.get("data-to")) for g in arcs] == [(s, d) for s, d, _, _ in machine.transitions]
    centres = [(float(c.get("cx")), float(c.get("cy"))) for g in states for c in g if c.tag == f"{svg}circle"]
    for (ax, ay), (bx, by) in itertools.combinations(centres, 2):
        assert ((ax - bx) ** 2 + (ay - by) ** 2) ** 0.5 > 2 * 28 + 30


# ---- Markup contract -------------------------------------------------------------------

READOUT_FIRST = "Press Next to run the first clock."
SAY = "Clock {k}: in state {s} with {i}, so {o}; at the clock edge it moves to {n}."


def lesson(svg: str | None = None, table: str | None = None) -> str:
    """How a lesson uses the player: the drawn diagram and table, its own buttons and words."""
    svg = _read(EXAMPLE / "detector-fsm.svg") if svg is None else svg
    table = _read(EXAMPLE / "detector-fsm.html") if table is None else table
    return f"""
<figure class="fsm" data-kit="fsm" data-kit-say="{SAY}">
{svg}<div class="kit-ctl">
<div class="kit-btns" role="group" aria-label="Step through the clocks">
<button type="button" data-kit-back>Back</button>
<button type="button" data-kit-next>Next</button>
</div>
<p data-kit-readout aria-live="polite">{READOUT_FIRST}</p>
</div>
{table}</figure>
"""


def _cls(node: Node, name: str) -> bool:
    return name in node.classes()


def _cells(row: Node) -> list[str]:
    return [c.words() for c in row.children if c.tag in {"th", "td"}]


def fsm_problems(html: str) -> list[str]:
    """What a page's state machine player markup breaks; [] when it follows the contract."""
    problems = []
    doc = parse(html)
    roots = doc.find(lambda n: _kit(n, "fsm"))
    if not roots:
        return ["no data-kit=fsm"]
    for root in roots:
        say = root.attrs.get("data-kit-say") or ""
        if not all(f"{{{c}}}" in say for c in "ksion"):
            problems.append("data-kit-say names {k}, {s}, {i}, {o} and {n}")
        svgs = root.find(lambda n: n.tag == "svg" and _cls(n, "kd-fsm"))
        if len(svgs) != 1:
            problems.append("one drawn svg.kd-fsm")
            continue
        svg = svgs[0]
        if svg.attrs.get("role") != "img" or not svg.attrs.get("aria-label") or not svg.children:
            problems.append("the picture has role=img, an aria-label and is drawn in the HTML")
        states = {g.attrs.get("data-state") for g in svg.find(lambda n: n.tag == "g" and _cls(n, "kd-state"))}
        arcs = {g.attrs.get("data-t"): (g.attrs.get("data-from"), g.attrs.get("data-to"))
                for g in svg.find(lambda n: n.tag == "g" and _cls(n, "kd-arc"))}
        tables = root.find(lambda n: n.tag == "table")
        rows = [r for t in tables for r in t.find(lambda n: n.tag == "tr" and n.has("data-step"))]
        if len(tables) != 1 or len(rows) < 2 or [r.attrs["data-step"] for r in rows] != [
                str(k) for k in range(len(rows))]:
            problems.append("one table with a tr[data-step] per clock, numbered 0, 1, 2 in order")
        elif tables[0].inside(lambda n: _cls(n, "kit-ctl")):
            problems.append("the table stays outside .kit-ctl (shown with scripts off)")
        for r in rows:
            a = r.attrs
            if a.get("data-state") not in states or a.get("data-next") not in states:
                problems.append("every row's state and next state are drawn")
                break
            if arcs.get(a.get("data-t")) != (a.get("data-state"), a.get("data-next")):
                problems.append("every row's transition is the drawn arrow from its state to its next")
                break
            bits = [v.partition("=")[2] for v in f"{a.get('data-in')}, {a.get('data-out')}".split(", ")]
            if _cells(r) != [a.get("data-clock"), a.get("data-state"), *bits, a.get("data-next")]:
                problems.append("each row shows the clock, state, input, output and next state it stores")
                break
        for attr in ("data-kit-back", "data-kit-next"):
            found = root.find(lambda n, a=attr: n.has(a))
            if len(found) != 1 or not _is_button(found[0]) or not found[0].words():
                problems.append(f"one native button with {attr} and a label")
            elif not found[0].inside(lambda n: _cls(n, "kit-ctl")):
                problems.append(f"{attr} sits inside .kit-ctl (hidden with scripts off)")
        out = root.find(lambda n: n.has("data-kit-readout"))
        if len(out) != 1 or out[0].attrs.get("aria-live") != "polite" or not out[0].words():
            problems.append("one data-kit-readout, aria-live=polite, with its first words")
        if any(k.startswith("on") for n in root.walk() for k in n.attrs):
            problems.append("no on* attributes")
        problems += answer_problems(root, doc)
    return problems + predict_problems(doc)


READOUT_PREDICT = "Predict the clock at which y first turns 1, then press Next."


def predict_lesson() -> str:
    """The player in predict mode: the table waits inside the player, a sentence after it names it."""
    table = _read(EXAMPLE / "detector-fsm.html")
    return lesson(table=f"<div data-kit-answer>\n{table}</div>\n").replace(
        '<figure class="fsm" data-kit="fsm"', '<figure class="fsm" id="dp" data-kit="fsm" data-kit-predict').replace(
        READOUT_FIRST, READOUT_PREDICT) + '<p data-kit-answer="dp">y turns 1 one clock after the inputs end in 1, 0, 1.</p>\n'


def test_the_example_follows_the_contract() -> None:
    assert fsm_problems(lesson()) == []


def test_the_example_in_predict_mode_follows_the_contract() -> None:
    page = predict_lesson()
    assert page.count("data-kit-answer") == 2 and "data-kit-predict" in page
    assert fsm_problems(page) == []


@pytest.mark.parametrize(("change", "problem"), [
    ((" data-kit-predict", ""), "a bare data-kit-answer sits inside a player with data-kit-predict"),
    (('data-kit-answer="dp"', 'data-kit-answer="dq"'), "every data-kit-answer=<id> names a player with data-kit-predict"),
    (('<div class="kit-btns"', '<div data-kit-answer class="kit-btns"'), "an answer never holds Next, Back or the readout"),
    (('<p data-kit-answer="dp">', '<p data-kit-answer="dp" style="display:none">'),
     "the HTML hides no answer: the script hides it, so scripts off shows it"),
    (('<div data-kit-answer>', '<div data-kit-answer class="kit-hidden">'),
     "kit-hidden is set only by the script, never in the HTML"),
])
def test_the_predict_contract_catches_a_broken_page(change: tuple[str, str], problem: str) -> None:
    page = predict_lesson()
    broken = page.replace(*change)
    assert broken != page
    assert problem in fsm_problems(broken)


def test_a_predicting_player_needs_an_answer() -> None:
    bare = predict_lesson().replace("<div data-kit-answer>", "<div>").replace('<p data-kit-answer="dp">', "<p>")
    assert "data-kit-predict hides at least one data-kit-answer" in fsm_problems(bare)


@pytest.mark.parametrize(("change", "problem"), [
    (("so {o};", "so;"), "data-kit-say names {k}, {s}, {i}, {o} and {n}"),
    (('<button type="button" data-kit-back>', '<button data-kit-back>'),
     "one native button with data-kit-back and a label"),
    (('<div class="kit-ctl">', '<div>'), "data-kit-next sits inside .kit-ctl (hidden with scripts off)"),
    (('aria-live="polite">Press', '>Press'), "one data-kit-readout, aria-live=polite, with its first words"),
    (('<tr data-step="3"', '<tr data-step="4"'), "one table with a tr[data-step] per clock, numbered 0, 1, 2 in order"),
    (('data-t="6" data-in="x=1"', 'data-t="2" data-in="x=1"'),
     "every row's transition is the drawn arrow from its state to its next"),
    (('data-next="B"><th scope="row">1</th>', 'data-next="Q"><th scope="row">1</th>'),
     "every row's state and next state are drawn"),
    (('data-out="y=1" data-next="B"><th scope="row">4</th><td>D</td><td>1</td><td>1</td>',
      'data-out="y=1" data-next="B"><th scope="row">4</th><td>D</td><td>1</td><td>0</td>'),
     "each row shows the clock, state, input, output and next state it stores"),
    (('<button type="button" data-kit-next>', '<button type="button" data-kit-next onclick="x()">'),
     "no on* attributes"),
])
def test_the_contract_catches_a_broken_page(change: tuple[str, str], problem: str) -> None:
    page = lesson()
    broken = page.replace(*change)
    assert broken != page
    assert problem in fsm_problems(broken)


def test_the_contract_wants_the_table_visible_with_scripts_off() -> None:
    table = _read(EXAMPLE / "detector-fsm.html")
    page = lesson(table="").replace(f"{READOUT_FIRST}</p>", f"{READOUT_FIRST}</p>{table}")
    assert "the table stays outside .kit-ctl (shown with scripts off)" in fsm_problems(page)


def test_the_committed_example_is_the_reference_detector() -> None:
    rows = parse(lesson()).find(lambda n: n.tag == "tr" and n.has("data-step"))
    seq = DETECTOR_MOORE["sequence"]
    assert len(rows) == len(seq)
    for k, r in enumerate(rows):
        assert r.attrs["data-state"] == _seen(seq[:k]) and r.attrs["data-next"] == _seen(seq[:k + 1])
        assert r.attrs["data-in"] == f"x={seq[k]}"
        assert r.attrs["data-out"] == f"y={1 if ''.join(seq[:k]).endswith('101') else 0}"


# ---- Predict mode, run under node ------------------------------------------------------------------

SCRIPTS = [CURRENT / "core.js", FSM_JS]


def _hidden(snap: Node) -> list[Node]:
    return [n for n in snap.walk() if "kit-hidden" in n.classes()]


def _readout(snap: Node) -> str:
    return snap.find(lambda n: n.has("data-kit-readout"))[0].words()


@pytest.mark.skipif(kit_dom.NODE is None, reason="node is not installed")
def test_predict_mode_hides_the_answers_until_the_first_step_and_never_again(tmp_path: Path) -> None:
    presses = [("[data-kit-next]", 0), ("[data-kit-next]", 0), ("[data-kit-back]", 0)]
    load, *steps = kit_dom.run(predict_lesson(), SCRIPTS, presses, tmp_path)
    assert [(n.tag, n.attrs.get("data-kit-answer")) for n in _hidden(load)] == [("div", None), ("p", "dp")]
    assert _readout(load) == READOUT_PREDICT and "data-kit-step" not in load.find(lambda n: _kit(n, "fsm"))[0].attrs
    for k, snap in enumerate(steps):
        assert _hidden(snap) == [], k
    assert _readout(steps[0]).startswith("Clock 1:") and _readout(steps[-1]).startswith("Clock 1:")


@pytest.mark.skipif(kit_dom.NODE is None, reason="node is not installed")
@pytest.mark.parametrize(("page", "scripts"), [
    (predict_lesson(), [CURRENT / "core.js"]),  # fsm.js missing or failed to load
    (predict_lesson(), []),  # scripts off
    (lesson(), SCRIPTS),  # no predict mode
], ids=["no-fsm-js", "scripts-off", "not-predicting"])
def test_without_the_setup_nothing_is_hidden(page: str, scripts: list[Path], tmp_path: Path) -> None:
    assert _hidden(kit_dom.run(page, scripts, [], tmp_path)[0]) == []
