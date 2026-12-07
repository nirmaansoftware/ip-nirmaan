"""The kit's gates and truth table player (site/knowledge/kit/v1/gates.js; council record
2026-12-07, C9 to C12; Wave 0 item W0-8).

* The script stays within its ceiling, uses no banned API and computes nothing: it looks the
  pressed inputs up among the rows knowledge_draw.py stored, and shows that row.
* The markup a lesson writes is checked on fixture pages built from knowledge_draw.py output,
  and a broken page is caught.
* Every stored row of every gate (AND, OR, XOR, NAND, NOR, XNOR with 2 to 4 inputs, NOT) equals an
  independent Python reference, exhaustively, in the table and in the picture's first state.
* Where node is installed, the script runs on the fixture in a tiny DOM stand-in
  (tests/kit_dom.py) and walks every input combination.

Checked in a browser instead (the lesson's fact-check file): that the readout is announced and
that the highlighted row reads well in light and dark.
"""

from __future__ import annotations

import importlib.util
import re
from itertools import product
from pathlib import Path

import pytest

import kit_dom
import test_knowledge_kit as kit

ROOT = Path(__file__).resolve().parent.parent
GATES_JS = kit.CURRENT / "gates.js"
GATES_CSS = kit.CURRENT / "gates.css"
SCRIPTS = [kit.CURRENT / "core.js", GATES_JS]


def _load(name: str):
    spec = importlib.util.spec_from_file_location(name, ROOT / "scripts" / f"{name}.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


kd = _load("knowledge_draw")

# The independent reference: each gate's meaning, written without the drawing tool's expressions.
REFERENCE = {
    "and": lambda bits: all(bits),
    "or": lambda bits: any(bits),
    "xor": lambda bits: sum(bits) % 2 == 1,
    "nand": lambda bits: not all(bits),
    "nor": lambda bits: not any(bits),
    "xnor": lambda bits: sum(bits) % 2 == 0,
    "not": lambda bits: not bits[0],
}
NAMES = ["a", "b", "c", "d"]
SHAPES = [(kind, n) for kind in REFERENCE for n in ((1,) if kind == "not" else (2, 3, 4))]


def _draw(argv: list[str]) -> str:
    return kd.render(kd.parser().parse_args(argv))


def page(svg: str, table: str, inputs: list[str]) -> str:
    """A lesson's gates player: the drawing tool's picture and table, then the page's own controls."""
    buttons = "".join(f'<button type="button" data-kit-input aria-pressed="false">{name}</button>'
                      for name in inputs)
    return (f'<div class="gates" data-kit="gates">\n{svg}{table}<div class="kit-ctl">\n'
            f'<div class="kit-btns" role="group" aria-label="Inputs">{buttons}</div>\n'
            '<p data-kit-readout aria-live="polite">Press an input to flip it.</p>\n</div>\n</div>\n')


def fixture(kind: str = "and", n: int = 2) -> str:
    """The player for one gate, every part drawn by knowledge_draw.py's gate command."""
    ins = ",".join(NAMES[:n])
    common = ["--type", kind, "--in", ins, "--id", f"{kind}{n}"]
    svg = _draw(["gate", *common, "--label", f"A {kind.upper()} gate with inputs {ins} and output y"])
    table = _draw(["gate", *common, "--label", f"Truth table of {kind.upper()}", "--format", "html"])
    return page(svg, table, NAMES[:n])


# ---- The script ------------------------------------------------------------------------------


def test_gates_files_stay_within_their_ceilings_and_a_page_within_its_budget() -> None:
    for name in ("gates.js", "gates.css"):
        assert (kit.CURRENT / name).stat().st_size <= kit.CEILINGS[name] == 3_000, name
    # A lesson with the stepper, the quiz and the gates player, each with its own CSS.
    load = sum((kit.CURRENT / n).stat().st_size
               for n in ("core.js", "stepper.js", "quiz.js", "kit.css", "gates.js", "gates.css"))
    assert load <= kit.PAGE_KIT, load


@pytest.mark.parametrize("path", sorted(p.relative_to(kit.SITE).as_posix() for p in kit.KNOWLEDGE.rglob("*.html")))
def test_a_page_with_a_gates_player_links_its_script_and_stylesheet(path: str) -> None:
    # So the page budget test counts both.
    text = (kit.SITE / path).read_text(encoding="utf-8")
    if not re.search(r'data-kit="(?:[\w-]+ )*gates(?: [\w-]+)*"', text):
        return
    names = [n for _, n in kit._kit_load(text)]
    assert "gates.js" in names and "gates.css" in names, path


def test_gates_script_uses_no_banned_api_and_runs_nothing_forever() -> None:
    js = GATES_JS.read_text(encoding="utf-8")
    for label, pattern in kit.BANNED_JS.items():
        assert not re.search(pattern, js), label
    assert not re.search(r"\bInfinity\b|\bsetTimeout\b|requestAnimationFrame", js)


def test_gates_script_evaluates_nothing() -> None:
    # No Boolean or arithmetic operators on the bits: it reads stored rows and copies them.
    code = kit._code(GATES_JS.read_text(encoding="utf-8"))
    assert not re.search(r"[^&]&[^&]|[^|]\|[^|]|\^|<<|>>|\bparseInt\b|\bNumber\(", code)
    assert "rows.find(r => r.dataset.in === key && live(r))" in code
    assert "row.dataset.say" in code and "row.dataset.out[" in code


# ---- The markup contract -----------------------------------------------------------------------


def gates_problems(html: str) -> list[str]:
    """What a page's gates player markup breaks; [] when it follows the contract."""
    problems = []
    roots = kit.parse(html).find(lambda n: kit._kit(n, "gates"))
    if not roots:
        return ["no data-kit=gates"]
    for root in roots:
        rows = root.find(lambda n: n.tag == "tr" and n.has("data-in"))
        keys = [r.attrs["data-in"] or "" for r in rows]
        width = len(keys[0]) if keys else 0
        if not width or keys != ["".join(p) for p in product("01", repeat=width)]:
            problems.append("one tr[data-in] per input combination, in counting order")
            continue
        outs = [r.attrs.get("data-out") or "" for r in rows]
        if len({len(o) for o in outs}) != 1 or any(set(o) - {"0", "1"} or not o for o in outs):
            problems.append("every row has data-out bits, the same number in each")
        for row, key, value in zip(rows, keys, outs):
            cells = "".join(c.words() for c in row.children if c.tag == "td")
            if cells != key + value:
                problems.append("each row's cells hold its data-in then its data-out")
                break
        if any(not (r.attrs.get("data-say") or "").strip() for r in rows):
            problems.append("every row has data-say words")
        inputs = root.find(lambda n: n.has("data-kit-input"))
        heads = [h.words() for h in root.find(lambda n: n.tag == "th" and "kd-in" in n.classes())]
        if len(inputs) != width or [b.words() for b in inputs] != heads:
            problems.append("one data-kit-input button per input, in table order, named as the table names it")
        for b in inputs:
            if not kit._is_button(b) or b.attrs.get("aria-pressed") != "false":
                problems.append("every input is a native toggle button, aria-pressed=false at first")
                break
            if not b.inside(lambda n: "kit-ctl" in n.classes()):
                problems.append("the input buttons sit inside .kit-ctl (hidden with scripts off)")
                break
        out = root.find(lambda n: n.has("data-kit-readout"))
        if len(out) != 1 or out[0].attrs.get("aria-live") != "polite" or not out[0].words():
            problems.append("one data-kit-readout, aria-live=polite, with its first words")
        pictures = root.find(lambda n: n.tag == "svg" and n.attrs.get("role") == "img")
        if len(pictures) != 1 or not pictures[0].attrs.get("aria-label") or not pictures[0].children:
            problems.append("one picture, drawn in the HTML, with an aria-label")
            continue
        slots_in = pictures[0].find(lambda n: n.has("data-kit-in"))
        slots_out = pictures[0].find(lambda n: n.has("data-kit-out"))
        if sorted(s.attrs["data-kit-in"] or "" for s in slots_in) != [str(i) for i in range(width)]:
            problems.append("one data-kit-in slot per input")
        if not slots_out or any(not (s.attrs["data-kit-out"] or "").isdigit()
                                or int(s.attrs["data-kit-out"]) >= len(outs[0]) for s in slots_out):
            problems.append("every data-kit-out slot names an output")
        # Scripts off, the picture shows the first row: every input 0.
        elif ([s.words() for s in slots_in] != ["0"] * width
              or any(s.words() != outs[0][int(s.attrs["data-kit-out"])] for s in slots_out)):
            problems.append("the picture's slots show the first row")
        if any(k.startswith("on") for n in root.walk() for k in n.attrs):
            problems.append("no on* attributes")
    return problems


@pytest.mark.parametrize(("kind", "n"), SHAPES)
def test_every_gate_fixture_follows_the_contract(kind: str, n: int) -> None:
    assert gates_problems(fixture(kind, n)) == []


def test_a_multi_output_truth_table_follows_the_contract_too() -> None:
    svg = _draw(["gate", "--type", "xor", "--in", "a,b", "--out", "sum", "--id", "ha", "--label", "Sum of a half adder"])
    table = _draw(["truth-table", "--in", "a,b", "--out", "sum=a ^ b", "--out", "carry=a & b", "--expect",
                   "sum=0110", "--expect", "carry=0001", "--id", "ha", "--label", "Half adder", "--format", "html"])
    assert gates_problems(page(svg, table, ["a", "b"])) == []


@pytest.mark.parametrize(("change", "problem"), [
    (('data-in="01"', 'data-in="10"'), "one tr[data-in] per input combination, in counting order"),
    (('data-out="0" data-say="a = 0, b = 1', 'data-out="" data-say="a = 0, b = 1'),
     "every row has data-out bits, the same number in each"),
    (('<td>0</td><td>1</td><td>0</td>', '<td>0</td><td>1</td><td>1</td>'), "each row's cells hold its data-in then its data-out"),
    ((' data-say="a = 1, b = 1, so y = 1"', ' data-say=""'), "every row has data-say words"),
    (('aria-pressed="false">b</button>', 'aria-pressed="false">B</button>'),
     "one data-kit-input button per input, in table order, named as the table names it"),
    (('<button type="button" data-kit-input aria-pressed="false">a', '<button data-kit-input aria-pressed="false">a'),
     "every input is a native toggle button, aria-pressed=false at first"),
    (('<div class="kit-ctl">', '<div>'), "the input buttons sit inside .kit-ctl (hidden with scripts off)"),
    (('aria-live="polite">Press', '>Press'), "one data-kit-readout, aria-live=polite, with its first words"),
    ((' role="img"', ''), "one picture, drawn in the HTML, with an aria-label"),
    (('data-kit-in="1"', 'data-kit-in="0"'), "one data-kit-in slot per input"),
    (('data-kit-out="0"', 'data-kit-out="1"'), "every data-kit-out slot names an output"),
    (('data-kit-out="0">0<', 'data-kit-out="0">1<'), "the picture's slots show the first row"),
    (('data-kit-input aria-pressed="false">a', 'data-kit-input aria-pressed="false" onclick="x()">a'),
     "no on* attributes"),
])
def test_the_gates_contract_catches_a_broken_page(change: tuple[str, str], problem: str) -> None:
    good = fixture("and", 2)
    broken = good.replace(*change, 1)
    assert broken != good, change
    assert problem in gates_problems(broken)


def test_with_scripts_off_the_table_holds_every_state_and_the_picture_one() -> None:
    tree = kit.parse(fixture("nand", 2))
    rows = tree.find(lambda n: n.tag == "tr" and n.has("data-in"))
    assert [r.words().replace(" ", "") for r in rows] == ["001", "011", "101", "110"]
    assert ".kit-ctl { display: none; }" in kit.KIT_CSS


def test_gates_css_is_still_and_uses_the_site_tokens() -> None:
    css = re.sub(r"/\*.*?\*/", " ", GATES_CSS.read_text(encoding="utf-8"), flags=re.S)
    assert not re.search(r"\b(?:animation|transition|infinite)\b|@keyframes", css)
    assert not re.search(r"#[0-9a-fA-F]{3,8}\b|\brgb|cursor", css)
    rules = dict((sel.strip(), body) for sel, body in kit.INNER_RULE.findall(css))
    assert all(sel.startswith('[data-kit~="gates"] ') for sel in rules), rules
    # The drawing reads in both themes: lines and text take the text colour.
    assert "fill: currentColor" in rules['[data-kit~="gates"] .kd text']
    assert "stroke: currentColor" in rules['[data-kit~="gates"] .kd']
    assert '[data-kit~="gates"] tr[aria-current]' in rules


# ---- Stored states against an independent reference ----------------------------------------------


@pytest.mark.parametrize(("kind", "n"), SHAPES)
def test_every_stored_row_equals_the_reference(kind: str, n: int) -> None:
    tree = kit.parse(fixture(kind, n))
    rows = tree.find(lambda node: node.tag == "tr" and node.has("data-in"))
    assert len(rows) == 2 ** n
    for row, bits in zip(rows, product((0, 1), repeat=n)):
        want = str(int(REFERENCE[kind](bits)))
        assert row.attrs["data-in"] == "".join(map(str, bits))
        assert row.attrs["data-out"] == want, (kind, bits)
        assert row.words().split()[-1] == want
        said = ", ".join(f"{name} = {bit}" for name, bit in zip(NAMES, bits)) + f", so y = {want}"
        assert row.attrs["data-say"] == said
    first = tree.find(lambda node: node.has("data-kit-out"))[0]
    assert first.words() == str(int(REFERENCE[kind]((0,) * n)))


def test_truth_table_rows_carry_the_player_hooks() -> None:
    rows = kd.truth_rows(["a", "b"], {"sum": "a ^ b", "carry": "a & b"})
    table = kd.truth_table_html(["a", "b"], ["sum", "carry"], rows, "ha", "Half adder")
    hooks = re.findall(r'<tr data-row="(\d)" data-in="(\d+)" data-out="(\d+)" data-say="([^"]+)">', table)
    assert hooks == [("0", "00", "00", "a = 0, b = 0, so sum = 0, carry = 0"),
                     ("1", "01", "10", "a = 0, b = 1, so sum = 1, carry = 0"),
                     ("2", "10", "10", "a = 1, b = 0, so sum = 1, carry = 0"),
                     ("3", "11", "01", "a = 1, b = 1, so sum = 0, carry = 1")]


@pytest.mark.parametrize(("kind", "n"), SHAPES)
def test_gate_symbol_is_accessible_and_deterministic(kind: str, n: int) -> None:
    argv = ["gate", "--type", kind, "--in", ",".join(NAMES[:n]), "--id", "g", "--label", "A gate"]
    svg = _draw(argv)
    assert svg == _draw(argv)
    assert re.match(r'<svg xmlns="http://www.w3.org/2000/svg" class="kd kd-gate" id="g" viewBox="0 0 \d+(\.\d)? '
                    r'\d+(\.\d)?" role="img" aria-label="A gate">', svg)
    assert not re.search(r'\b(fill|stroke|style|color|width|height)=|#[0-9a-fA-F]{3,6}\b|rgb\(', svg)
    assert svg.count('class="kd-gate-body"') == 1 and svg.count('class="kd-wire"') == 1
    assert ('class="kd-bubble"' in svg) == (kind in {"nand", "nor", "xnor", "not"})
    assert ('class="kd-gate-back"' in svg) == (kind in {"xor", "xnor"})
    assert svg.count("data-kit-in=") == n and svg.count("data-kit-out=") == 1


@pytest.mark.parametrize("argv", [
    ["--type", "not", "--in", "a,b"],
    ["--type", "and", "--in", "a"],
    ["--type", "or", "--in", "a,b,c,d,e"],
    ["--type", "and", "--in", "a,a"],
    ["--type", "and", "--in", "a,b", "--out", "2y"],
])
def test_gate_refuses_shapes_it_cannot_draw(argv: list[str], capsys) -> None:
    assert kd.main(["gate", *argv, "--id", "g", "--label", "x"]) == 2
    assert "knowledge_draw:" in capsys.readouterr().err


@pytest.mark.parametrize("fmt", ["svg", "html"])
def test_gate_checks_its_expected_column_in_either_format(fmt: str, capsys) -> None:
    base = ["gate", "--type", "nand", "--in", "a,b", "--out", "y", "--id", "g", "--label", "x", "--format", fmt]
    assert kd.main([*base, "--expect", "y=1110"]) == 0
    capsys.readouterr()
    assert kd.main([*base, "--expect", "y=0001"]) == 2
    assert "disagrees with its expected column" in capsys.readouterr().err


def test_gate_refuses_an_unknown_type() -> None:
    with pytest.raises(SystemExit):
        kd.parser().parse_args(["gate", "--type", "maj", "--in", "a,b,c", "--id", "g", "--label", "x"])


# ---- The script, run on the fixture ----------------------------------------------------------------


def _gray(n: int) -> list[int]:
    """Which input to flip at each press so the presses visit every combination once."""
    codes = [i ^ (i >> 1) for i in range(2 ** n)]
    return [(a ^ b).bit_length() - 1 for a, b in zip(codes, codes[1:] + codes[:1])]


@pytest.mark.skipif(kit_dom.NODE is None, reason="node is not installed")
@pytest.mark.parametrize(("kind", "n"), [("and", 2), ("xnor", 3), ("nor", 4), ("not", 1)])
def test_the_script_walks_every_combination(kind: str, n: int, tmp_path: Path) -> None:
    flips = _gray(n)
    # Input k is the (n-1-k)-th bit of the row number, first input on top; button order is input order.
    presses = [("[data-kit-input]", n - 1 - bit) for bit in flips]
    snaps = kit_dom.run(fixture(kind, n), SCRIPTS, presses, tmp_path)
    state = [0] * n
    for step, snap in enumerate(snaps):
        if step:
            state[n - 1 - flips[step - 1]] ^= 1
        key = "".join(map(str, state))
        root = snap.find(lambda node: kit._kit(node, "gates"))[0]
        buttons = root.find(lambda node: node.has("data-kit-input"))
        assert [b.attrs["aria-pressed"] for b in buttons] == [("true" if s else "false") for s in state]
        current = root.find(lambda node: node.has("aria-current"))
        assert len(current) == 1 and current[0].attrs["data-in"] == key, (step, key)
        assert "is-on" in current[0].classes()
        assert not [r for r in root.find(lambda node: node.tag == "tr") if "is-on" in r.classes() and r is not current[0]]
        want = str(int(REFERENCE[kind](state)))
        assert [s.words() for s in root.find(lambda node: node.has("data-kit-in"))] == list(key)
        assert root.find(lambda node: node.has("data-kit-out"))[0].words() == want
        assert root.attrs["data-kit-row"] == str(int(key, 2))
        readout = root.find(lambda node: node.has("data-kit-readout"))[0].words()
        # Loading says nothing new; each press says its row's stored words.
        assert readout == ("Press an input to flip it." if step == 0 else current[0].attrs["data-say"])
    assert state == [0] * n
