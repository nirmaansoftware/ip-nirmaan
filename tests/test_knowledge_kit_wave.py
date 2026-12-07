"""The knowledge kit's waveform cursor, site/knowledge/kit/v1/wave.js (council record 2026-12-07,
C9 to C12 and C17; Wave 0 item W0-8).

* Budget and APIs: the file stays within its 3,000 bytes, a page with the cursor stays within the
  12,000 kit bytes it may load, and the script calls no banned API.
* Markup contract: a lesson's cursor is the drawn SVG and table of ``knowledge_draw.py wave`` inside
  one ``data-kit="wave"`` element with Previous and Next and a readout, and optionally predict mode
  (``data-kit-predict``, ``data-kit-answer``, as for the stepper). Checked on the committed half
  adder example (knowledge-src/_example), with broken copies that the check must catch.
* Predict mode, run under node (tests/kit_dom.py): the answers are hidden once the cursor is set up,
  shown at its first move and never hidden again; without the setup nothing is hidden.
* Stored states: every time point and every value the cursor can show is in the HTML. They are
  compared here with the example's recorded VCD, read by a parser written for this test, not by
  the draw script's own reader.

Checked in a browser instead (recorded in a lesson's fact-check file): that the readout is
announced, that focus stays on a button at either end, and that the cursor does not glide under
reduced motion.
"""

from __future__ import annotations

import re
import tomllib
from pathlib import Path

import kit_dom
import pytest

from test_knowledge_kit import (BANNED_JS, CEILINGS, CURRENT, PAGE_KIT, Node, _is_button, _kit, _kit_load,
                                answer_problems, parse, predict_problems)

ROOT = Path(__file__).resolve().parent.parent
EXAMPLE = ROOT / "knowledge-src" / "_example"
WAVE_JS = CURRENT / "wave.js"


def _read(path: Path) -> str:
    return path.read_text(encoding="utf-8")


# ---- Budget and APIs -------------------------------------------------------------------


WAVE_CSS = CURRENT / "wave.css"
# The kit a lesson with the cursor, a stepper and a quiz links, in order.
HEAD = "".join(f'<link rel="stylesheet" href="/knowledge/kit/v1/{n}">' for n in ("kit.css", "wave.css")) + "".join(
    f'<script src="/knowledge/kit/v1/{n}" defer></script>' for n in ("core.js", "stepper.js", "quiz.js", "wave.js"))


@pytest.mark.parametrize("path", [WAVE_JS, WAVE_CSS], ids=lambda p: p.name)
def test_wave_files_stay_within_their_ceilings(path: Path) -> None:
    assert CEILINGS[path.name] == 3_000
    assert path.stat().st_size <= 3_000


def test_the_page_budget_counts_the_component_stylesheet() -> None:
    # The page budget test reads every kit file a page links, stylesheets included.
    names = [n for _, n in _kit_load(HEAD)]
    assert names == ["kit.css", "wave.css", "core.js", "stepper.js", "quiz.js", "wave.js"]
    load = sum((CURRENT / n).stat().st_size for n in names)
    assert load <= PAGE_KIT, load


def test_wave_css_keeps_kit_css_untouched_and_its_motion_off_when_reduced() -> None:
    css = _read(WAVE_CSS)
    assert "kd-wave" not in _read(CURRENT / "kit.css")
    assert re.search(r"@media \(prefers-reduced-motion: reduce\) \{\s*\.motion \.kd-cursor \{ transition: none; \}", css)
    assert "infinite" not in css


def test_wave_js_uses_no_banned_api_and_never_runs_forever() -> None:
    js = _read(WAVE_JS)
    for label, pattern in BANNED_JS.items():
        assert not re.search(pattern, js), label
    assert "Infinity" not in js and "setTimeout" not in js


def test_wave_js_reads_only_what_the_draw_step_stores() -> None:
    # The script moves between stored states: the only data it reads are the drawn attributes and
    # the page's own template; it writes only its step number. (In wave.js, p is a point's dataset.)
    used = set(re.findall(r"(?:dataset|\bp)\.(\w+)", _read(WAVE_JS)))
    assert used == {"kitSay", "kitStep", "x0", "time", "values", "cycle"}, used
    svg = _read(EXAMPLE / "half_adder-wave.svg")
    for attr in ("data-x0", "data-time", "data-values", "data-cycle"):
        assert f' {attr}="' in svg, attr


# ---- Markup contract -------------------------------------------------------------------

READOUT_FIRST = "Press Next to put the cursor on the first time point."


def lesson(svg: str | None = None, table: str | None = None) -> str:
    """How a lesson uses the cursor: the drawn picture and table, its own buttons and words."""
    svg = _read(EXAMPLE / "half_adder-wave.svg") if svg is None else svg
    table = _read(EXAMPLE / "half_adder-wave.html") if table is None else table
    return f"""
<figure class="wave" data-kit="wave" data-kit-say="At {{t}}: {{v}}.">
{svg}<div class="kit-ctl">
<div class="kit-btns" role="group" aria-label="Move the cursor">
<button type="button" data-kit-back>Previous</button>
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


def wave_problems(html: str) -> list[str]:
    """What a page's waveform cursor markup breaks; [] when it follows the contract."""
    problems = []
    doc = parse(html)
    roots = doc.find(lambda n: _kit(n, "wave"))
    if not roots:
        return ["no data-kit=wave"]
    for root in roots:
        say = root.attrs.get("data-kit-say") or ""
        if "{t}" not in say or "{v}" not in say:
            problems.append("data-kit-say names {t} and {v}")
        svgs = root.find(lambda n: n.tag == "svg" and _cls(n, "kd-wave"))
        if len(svgs) != 1:
            problems.append("one drawn svg.kd-wave")
            continue
        svg = svgs[0]
        if svg.attrs.get("role") != "img" or not svg.attrs.get("aria-label") or not svg.children:
            problems.append("the picture has role=img, an aria-label and is drawn in the HTML")
        points = svg.find(lambda n: n.tag == "g" and _cls(n, "kd-cycle"))
        if len(points) < 2:
            problems.append("at least two time points")
        if [p.attrs.get("data-cycle") for p in points] != [str(k) for k in range(len(points))]:
            problems.append("time points are numbered 0, 1, 2 in order")
        xs = [p.attrs.get("data-x0") or "" for p in points]
        if not all(re.fullmatch(r"\d+(\.\d)?", x) for x in xs) or [float(x) for x in xs] != sorted(
                {float(x) for x in xs}):
            problems.append("every point has a data-x0, left to right")
        for p in points:
            values = (p.attrs.get("data-values") or "").split(";")
            if not p.attrs.get("data-time") or not all(re.fullmatch(r"[^\s=;]+=[^\s=;]+", v) for v in values):
                problems.append("every point stores its data-time and data-values (name=value;...)")
                break
        if len(svg.find(lambda n: _cls(n, "kd-cursor"))) != 1:
            problems.append("one .kd-cursor in the picture")
        tables = root.find(lambda n: n.tag == "table")
        rows = [r for t in tables for r in t.find(lambda n: n.tag == "tr" and n.has("data-cycle"))]
        if len(tables) != 1 or [r.attrs["data-cycle"] for r in rows] != [p.attrs.get("data-cycle") for p in points]:
            problems.append("one table with a tr[data-cycle] per time point")
        elif tables[0].inside(lambda n: _cls(n, "kit-ctl")):
            problems.append("the table stays outside .kit-ctl (shown with scripts off)")
        else:
            for p, r in zip(points, rows):
                values = [v.partition("=")[2] for v in (p.attrs.get("data-values") or "").split(";")]
                if _cells(r)[1:] != [p.attrs.get("data-time"), *values]:
                    problems.append("each row holds the same time and values as its point")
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


READOUT_PREDICT = "Predict the carry when a and b are both 1, then press Next."


def predict_lesson() -> str:
    """The cursor in predict mode: the table waits inside the player, a sentence after it names it."""
    table = _read(EXAMPLE / "half_adder-wave.html")
    return lesson(table=f"<div data-kit-answer>\n{table}</div>\n").replace(
        '<figure class="wave" data-kit="wave"', '<figure class="wave" id="ha" data-kit="wave" data-kit-predict').replace(
        READOUT_FIRST, READOUT_PREDICT) + '<p data-kit-answer="ha">The carry is 1 only when both inputs are 1.</p>\n'


def test_the_example_follows_the_contract() -> None:
    assert wave_problems(lesson()) == []


def test_the_example_in_predict_mode_follows_the_contract() -> None:
    page = predict_lesson()
    assert page.count("data-kit-answer") == 2 and "data-kit-predict" in page
    assert wave_problems(page) == []


@pytest.mark.parametrize(("change", "problem"), [
    ((" data-kit-predict", ""), "a bare data-kit-answer sits inside a player with data-kit-predict"),
    (('data-kit-answer="ha"', 'data-kit-answer="hb"'), "every data-kit-answer=<id> names a player with data-kit-predict"),
    (('<p data-kit-readout', '<p data-kit-answer data-kit-readout'), "an answer never holds Next, Back or the readout"),
    (('<div data-kit-answer>', '<div data-kit-answer hidden>'),
     "the HTML hides no answer: the script hides it, so scripts off shows it"),
    (('<div data-kit-answer>', '<div data-kit-answer class="kit-hidden">'),
     "kit-hidden is set only by the script, never in the HTML"),
])
def test_the_predict_contract_catches_a_broken_page(change: tuple[str, str], problem: str) -> None:
    page = predict_lesson()
    broken = page.replace(*change)
    assert broken != page
    assert problem in wave_problems(broken)


def test_a_predicting_cursor_needs_an_answer() -> None:
    bare = predict_lesson().replace("<div data-kit-answer>", "<div>").replace('<p data-kit-answer="ha">', "<p>")
    assert "data-kit-predict hides at least one data-kit-answer" in wave_problems(bare)


@pytest.mark.parametrize(("change", "problem"), [
    (('data-kit-say="At {t}: {v}."', 'data-kit-say="At {t}."'), "data-kit-say names {t} and {v}"),
    (('<button type="button" data-kit-back>', '<button data-kit-back>'),
     "one native button with data-kit-back and a label"),
    (('<div class="kit-ctl">', '<div>'), "data-kit-next sits inside .kit-ctl (hidden with scripts off)"),
    (('aria-live="polite">Press', '>Press'), "one data-kit-readout, aria-live=polite, with its first words"),
    ((' class="kd-cursor"', ' class="kd-mark"'), "one .kd-cursor in the picture"),
    ((' data-x0="160"', ' data-x0="60"'), "every point has a data-x0, left to right"),
    ((' data-time="10 ns"', ''), "every point stores its data-time and data-values (name=value;...)"),
    (('data-values="a=0;b=1;', 'data-values="a=0;b=0;'), "each row holds the same time and values as its point"),
    (('<tr data-cycle="3">', '<tr>'), "one table with a tr[data-cycle] per time point"),
    (('<button type="button" data-kit-next>', '<button type="button" data-kit-next onclick="x()">'),
     "no on* attributes"),
])
def test_the_contract_catches_a_broken_page(change: tuple[str, str], problem: str) -> None:
    page = lesson()
    broken = page.replace(*change)
    assert broken != page
    assert problem in wave_problems(broken)


def test_the_contract_wants_the_table_visible_with_scripts_off() -> None:
    table = _read(EXAMPLE / "half_adder-wave.html")
    page = lesson(table="").replace(f"{READOUT_FIRST}</p>", f"{READOUT_FIRST}</p>{table}")
    assert "the table stays outside .kit-ctl (shown with scripts off)" in wave_problems(page)


# ---- Stored states against the recorded run --------------------------------------------


def read_vcd(text: str) -> tuple[str, dict[str, list[tuple[int, str]]]]:
    """A second, minimal VCD reader for this test: timescale and each full name's changes."""
    timescale = re.search(r"\$timescale\s+(.*?)\s*\$end", text, re.S).group(1).replace(" ", "")
    names: dict[str, list[str]] = {}
    scope: list[str] = []
    for kind, rest in re.findall(r"\$(scope|upscope|var)\b(.*?)\$end", text, re.S):
        words = rest.split()
        if kind == "scope":
            scope.append(words[1])
        elif kind == "upscope":
            scope.pop()
        else:
            names.setdefault(words[2], []).append(".".join([*scope, words[3]]))
    changes: dict[str, list[tuple[int, str]]] = {n: [] for ns in names.values() for n in ns}
    body = text.split("$enddefinitions", 1)[1].split("$end", 1)[1]
    now = 0
    lines = iter(body.split())
    for word in lines:
        if word.startswith("#"):
            now = int(word[1:])
        elif word[0] in "bB":
            code, value = next(lines), word[1:]
            for n in names.get(code, []):
                changes[n].append((now, value))
        elif word[0] in "01xXzZ":
            for n in names.get(word[1:], []):
                changes[n].append((now, word[0]))
    return timescale, changes


def _value(changes: list[tuple[int, str]], t: int) -> str:
    """The value at time t, read in decimal for buses (the example draws with --radix dec)."""
    bits = [v for when, v in changes if when <= t][-1].lower()
    return bits if len(bits) == 1 or set(bits) - {"0", "1"} else str(int(bits, 2))


def _example_wave_args() -> tuple[list[tuple[str, str]], str]:
    recipe = tomllib.loads(_read(EXAMPLE / "run.toml"))
    argv = next(p["argv"] for p in recipe["picture"] if p["out"] == "half_adder-wave.svg")
    pairs = [s.split("=") for s in argv[argv.index("--signals") + 1].split(",")]
    return [(n, label) for n, label in pairs], argv[argv.index("--radix") + 1]


def test_every_stored_point_and_value_matches_the_recorded_vcd() -> None:
    timescale, changes = read_vcd(_read(EXAMPLE / "half_adder.vcd"))
    assert timescale == "1ns"
    signals, radix = _example_wave_args()
    assert radix == "dec"
    root = parse(lesson())
    points = root.find(lambda n: n.tag == "g" and _cls(n, "kd-cycle"))
    rows = root.find(lambda n: n.tag == "tr" and n.has("data-cycle"))
    # One point per time a drawn signal changes (the example draws no clock).
    times = sorted({t for name, _ in signals for t, _ in changes[name]})
    assert [int(p.attrs["data-t0"]) for p in points] == times
    assert len(points) == len(rows) == 4
    for p, row, t in zip(points, rows, times):
        want = [(label, _value(changes[name], t)) for name, label in signals]
        assert p.attrs["data-time"] == f"{t} ns"
        assert p.attrs["data-values"] == ";".join(f"{label}={v}" for label, v in want)
        assert _cells(row) == [p.attrs["data-cycle"], f"{t} ns", *(v for _, v in want)]


def test_the_stored_values_are_the_half_adder() -> None:
    # A second reference, from the circuit itself rather than the run: sum = a xor b, carry = a and b.
    for p in parse(lesson()).find(lambda n: n.tag == "g" and _cls(n, "kd-cycle")):
        v = dict(item.split("=") for item in p.attrs["data-values"].split(";"))
        a, b = int(v["a"]), int(v["b"])
        assert (int(v["sum"]), int(v["carry"]), int(v["total"])) == (a ^ b, a & b, a + b)


def test_the_cursor_points_land_on_the_drawn_time_ticks() -> None:
    svg = _read(EXAMPLE / "half_adder-wave.svg")
    ticks = [int(x) for x in re.findall(r"M(\d+) \d+v6", re.search(r'class="kd-tick" d="([^"]+)"', svg).group(1))]
    xs = [int(x) for x in re.findall(r' data-x0="(\d+)"', svg)]
    assert xs == ticks[:-1]
    assert re.search(r'<path class="kd-cursor" id="ha-wave-cursor" d="M0 \d+V\d+"/>', svg)


# ---- Predict mode, run under node ------------------------------------------------------------------

SCRIPTS = [CURRENT / "core.js", WAVE_JS]


def _hidden(snap: Node) -> list[Node]:
    return [n for n in snap.walk() if "kit-hidden" in n.classes()]


def _readout(snap: Node) -> str:
    return snap.find(lambda n: n.has("data-kit-readout"))[0].words()


@pytest.mark.skipif(kit_dom.NODE is None, reason="node is not installed")
def test_predict_mode_hides_the_answers_until_the_first_step_and_never_again(tmp_path: Path) -> None:
    presses = [("[data-kit-next]", 0), ("[data-kit-next]", 0), ("[data-kit-back]", 0)]
    load, *steps = kit_dom.run(predict_lesson(), SCRIPTS, presses, tmp_path)
    hidden = _hidden(load)
    assert [(n.tag, n.attrs.get("data-kit-answer")) for n in hidden] == [("div", None), ("p", "ha")]
    assert _readout(load) == READOUT_PREDICT and "data-kit-step" not in load.find(lambda n: _kit(n, "wave"))[0].attrs
    for k, snap in enumerate(steps):
        assert _hidden(snap) == [], k
    assert _readout(steps[0]).startswith("At 0 ns:") and _readout(steps[-1]).startswith("At 0 ns:")


@pytest.mark.skipif(kit_dom.NODE is None, reason="node is not installed")
def test_a_tap_on_a_time_point_shows_the_answers_too(tmp_path: Path) -> None:
    load, tapped = kit_dom.run(predict_lesson(), SCRIPTS, [("g.kd-cycle", 2)], tmp_path)
    assert len(_hidden(load)) == 2 and _hidden(tapped) == []
    assert tapped.find(lambda n: _kit(n, "wave"))[0].attrs["data-kit-step"] == "2"


@pytest.mark.skipif(kit_dom.NODE is None, reason="node is not installed")
@pytest.mark.parametrize(("page", "scripts"), [
    (predict_lesson(), [CURRENT / "core.js"]),  # wave.js missing or failed to load
    (predict_lesson(), []),  # scripts off
    (lesson(), SCRIPTS),  # no predict mode
], ids=["no-wave-js", "scripts-off", "not-predicting"])
def test_without_the_setup_nothing_is_hidden(page: str, scripts: list[Path], tmp_path: Path) -> None:
    assert _hidden(kit_dom.run(page, scripts, [], tmp_path)[0]) == []


def _marked_lesson(signal: str) -> str:
    """The cursor in predict mode with one signal marked by the drawer itself (``--answer``), not
    wrapped: the picture and the table are pasted as drawn."""
    import importlib.util

    spec = importlib.util.spec_from_file_location("knowledge_draw", ROOT / "scripts" / "knowledge_draw.py")
    kd = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(kd)
    recipe = tomllib.loads(_read(EXAMPLE / "run.toml"))
    drawn = {p["out"]: kd.render(kd.parse([*p["argv"], "--answer", signal]), base=EXAMPLE)
             for p in recipe["picture"] if p["out"].startswith("half_adder-wave")}
    return lesson(drawn["half_adder-wave.svg"], drawn["half_adder-wave.html"]).replace(
        '<figure class="wave" data-kit="wave"', '<figure class="wave" data-kit="wave" data-kit-predict').replace(
        READOUT_FIRST, READOUT_PREDICT)


def test_a_drawn_answer_mark_follows_the_contract() -> None:
    page = _marked_lesson("carry")
    assert page.count("data-kit-answer") == 1 + 1 + 4 and wave_problems(page) == []


@pytest.mark.skipif(kit_dom.NODE is None, reason="node is not installed")
def test_a_marked_signal_hides_only_its_row_and_column_until_the_first_step(tmp_path: Path) -> None:
    presses = [("[data-kit-next]", 0), ("[data-kit-back]", 0)]
    load, *steps = kit_dom.run(_marked_lesson("carry"), SCRIPTS, presses, tmp_path)
    hidden = _hidden(load)
    assert [(n.tag, n.attrs.get("data-signal"), n.words()) for n in hidden] == [
        ("g", "carry", "carry"), ("th", None, "carry"), ("td", None, "0"), ("td", None, "0"), ("td", None, "0"),
        ("td", None, "1")]
    head = load.find(lambda n: n.tag == "thead")[0]
    assert [c.words() for c in head.find(lambda n: n.tag == "th") if c not in hidden] == [
        "Step", "Time", "a", "b", "sum", "total"]
    for row in load.find(lambda n: n.tag == "tr" and n.has("data-cycle")):
        cells = [c for c in row.children if c.tag in {"th", "td"}]
        assert [cells.index(c) for c in cells if c in hidden] == [5]
    for k, snap in enumerate(steps):
        assert _hidden(snap) == [], k
