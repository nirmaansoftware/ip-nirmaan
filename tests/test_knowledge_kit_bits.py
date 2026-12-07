"""The kit's bit register (site/knowledge/kit/v1/bits.js and bits.css; council record 2026-12-07,
C9 to C12; Wave 0 item W0-8).

* The script and its stylesheet stay within their ceilings, use no banned API, and convert
  nothing: the script looks the pressed pattern up among the rows knowledge_draw.py stored.
* The markup a lesson writes is checked on fixture pages built from knowledge_draw.py output,
  and a broken page is caught.
* Every stored row, for every width from 1 to 8 bits, equals an independent Python reference
  (place values, the top bit weighing minus its place when signed, hex digit by digit).
* Where node is installed, the script runs on the fixture in a tiny DOM stand-in
  (tests/kit_dom.py): every pattern of 3 and 4 bits, and each bit of an 8-bit register.

Every pattern is stored only up to 8 bits (256 rows, about 19 KB); a lesson keeps its register
small, since a lesson's own HTML has 45,000 bytes (C9).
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
BITS_JS = kit.CURRENT / "bits.js"
BITS_CSS = kit.CURRENT / "bits.css"
SCRIPTS = [kit.CURRENT / "core.js", BITS_JS]
HEADS = ["bits", "unsigned", "signed", "hex"]


def _load(name: str):
    spec = importlib.util.spec_from_file_location(name, ROOT / "scripts" / f"{name}.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


kd = _load("knowledge_draw")


def reference(bits: tuple[int, ...]) -> tuple[str, str, str]:
    """Unsigned, signed and hex readings, from place values; not the drawing tool's code."""
    n = len(bits)
    places = [2 ** (n - 1 - i) for i in range(n)]
    unsigned = sum(p for p, b in zip(places, bits) if b)
    signed = unsigned - 2 * places[0] if bits[0] else unsigned
    padded = (0,) * (-n % 4) + bits
    digits = "".join("0123456789ABCDEF"[8 * a + 4 * b + 2 * c + d]
                     for a, b, c, d in zip(*[iter(padded)] * 4))
    return str(unsigned), str(signed), "0x" + digits


def _draw(argv: list[str]) -> str:
    return kd.render(kd.parser().parse_args(argv))


def page(svg: str, table: str, start: str) -> str:
    """A lesson's bit register: the drawing tool's picture and table, then the page's own controls."""
    n = len(start)
    buttons = "".join(f'<button type="button" data-kit-bit aria-pressed="{"true" if b == "1" else "false"}">'
                      f"bit {n - 1 - i}</button>" for i, b in enumerate(start))
    return (f'<div class="bits" data-kit="bits">\n{svg}{table}<div class="kit-ctl">\n'
            f'<div class="kit-btns" role="group" aria-label="Flip a bit">{buttons}</div>\n'
            '<p data-kit-readout aria-live="polite">Press a bit to flip it.</p>\n</div>\n</div>\n')


def fixture(value: int = 5, width: int = 4, signed: bool = False, readings: tuple[str, ...] = ()) -> str:
    """The register for ``width`` bits starting at ``value``, every part drawn by knowledge_draw.py."""
    flag = ["--readings", ",".join(readings)] if readings else []
    svg = _draw(["bits", "--value", str(value), "--width", str(width), *(["--signed"] if signed else []),
                 "--id", f"b{width}", "--label", f"{width} bits holding {value}", *flag])
    table = _draw(["bit-states", "--width", str(width), "--id", f"b{width}", "--label", f"Every pattern of {width} bits",
                   *flag])
    return page(svg, table, kd.to_bits(value, width))


# ---- The script and its stylesheet ------------------------------------------------------------


def test_bits_files_stay_within_their_ceilings_and_a_page_within_its_budget() -> None:
    for name in ("bits.js", "bits.css"):
        assert (kit.CURRENT / name).stat().st_size <= kit.CEILINGS[name] == 3_000, name
    # A lesson with the stepper, the quiz and the bit register, each with its own CSS.
    load = sum((kit.CURRENT / n).stat().st_size
               for n in ("core.js", "stepper.js", "quiz.js", "kit.css", "bits.js", "bits.css"))
    assert load <= kit.PAGE_KIT, load


@pytest.mark.parametrize("path", sorted(p.relative_to(kit.SITE).as_posix() for p in kit.KNOWLEDGE.rglob("*.html")))
def test_a_page_with_a_register_links_its_script_and_stylesheet(path: str) -> None:
    # So the page budget test counts both.
    text = (kit.SITE / path).read_text(encoding="utf-8")
    if not re.search(r'data-kit="(?:[\w-]+ )*bits(?: [\w-]+)*"', text):
        return
    names = [n for _, n in kit._kit_load(text)]
    assert "bits.js" in names and "bits.css" in names, path


def test_bits_script_uses_no_banned_api_and_runs_nothing_forever() -> None:
    js = BITS_JS.read_text(encoding="utf-8")
    for label, pattern in kit.BANNED_JS.items():
        assert not re.search(pattern, js), label
    assert not re.search(r"\bInfinity\b|\bsetTimeout\b|requestAnimationFrame", js)


def test_bits_script_converts_nothing() -> None:
    code = kit._code(BITS_JS.read_text(encoding="utf-8"))
    assert not re.search(r"\bparseInt\b|\bNumber\(|\btoString\(|<<|>>|\*\*|\bMath\.|[^&]&[^&]|[^|]\|[^|]|\^", code)
    assert "keys.find(t => t.textContent === key)" in code


def test_bits_css_is_still_and_uses_the_site_tokens() -> None:
    css = re.sub(r"/\*.*?\*/", " ", BITS_CSS.read_text(encoding="utf-8"), flags=re.S)
    assert not re.search(r"\b(?:animation|transition|infinite)\b|@keyframes", css)
    assert not re.search(r"#[0-9a-fA-F]{3,8}\b|\brgb|cursor", css)
    rules = dict((s.strip(), b) for s, b in kit.INNER_RULE.findall(css))
    assert all(s.startswith('[data-kit~="bits"] ') for s in rules), rules
    assert "fill: currentColor" in rules['[data-kit~="bits"] .kd text']
    assert "stroke: currentColor" in rules['[data-kit~="bits"] .kd']
    assert '[data-kit~="bits"] tr[aria-current]' in rules


# ---- The markup contract -----------------------------------------------------------------------


def _row_reading(row: kit.Node, heads: list[str]) -> str:
    cells = [c.words() for c in row.children if c.tag == "td"]
    return ", ".join(f"{h} {c}" for h, c in zip(heads[1:], cells))


def bits_problems(html: str) -> list[str]:
    """What a page's bit register markup breaks; [] when it follows the contract."""
    problems = []
    roots = kit.parse(html).find(lambda n: kit._kit(n, "bits"))
    if not roots:
        return ["no data-kit=bits"]
    for root in roots:
        heads = [h.words() for h in root.find(lambda n: n.tag == "th" and n.attrs.get("scope") == "col")]
        keys = root.find(lambda n: n.tag == "th" and n.attrs.get("scope") == "row")
        patterns = [k.words() for k in keys]
        width = len(patterns[0]) if patterns else 0
        if not width or patterns != ["".join(p) for p in product("01", repeat=width)]:
            problems.append("one row per pattern, its th scope=row holding the bits, in counting order")
            continue
        if len(heads) < 2 or not all(heads):
            problems.append("column headers name the pattern and each reading")
        rows = [k.parent for k in keys]
        if any(r.tag != "tr" or [c.words() for c in r.children if c.tag == "td"].count("") or
               sum(c.tag == "td" for c in r.children) != len(heads) - 1 for r in rows):
            problems.append("every row has one reading per column")
        flips = root.find(lambda n: n.has("data-kit-bit"))
        start = "".join("1" if b.attrs.get("aria-pressed") == "true" else "0" for b in flips)
        if len(flips) != width or any(not b.words() for b in flips):
            problems.append("one labelled data-kit-bit button per bit, top bit first")
        if any(not kit._is_button(b) or b.attrs.get("aria-pressed") not in {"true", "false"} for b in flips):
            problems.append("every bit is a native toggle button with aria-pressed")
        if any(not b.inside(lambda n: "kit-ctl" in n.classes()) for b in flips):
            problems.append("the bit buttons sit inside .kit-ctl (hidden with scripts off)")
        out = root.find(lambda n: n.has("data-kit-readout"))
        if len(out) != 1 or out[0].attrs.get("aria-live") != "polite" or not out[0].words():
            problems.append("one data-kit-readout, aria-live=polite, with its first words")
        pictures = root.find(lambda n: n.tag == "svg" and n.attrs.get("role") == "img")
        if len(pictures) != 1 or not pictures[0].attrs.get("aria-label") or not pictures[0].children:
            problems.append("one picture, drawn in the HTML, with an aria-label")
            continue
        slots = pictures[0].find(lambda n: n.has("data-kit-v"))
        read = pictures[0].find(lambda n: n.has("data-kit-read"))
        if sorted(s.attrs["data-kit-v"] or "" for s in slots) != sorted(str(i) for i in range(width)):
            problems.append("one data-kit-v slot per bit")
        elif len(read) != 1:
            problems.append("one data-kit-read line in the picture")
        # Scripts off, the picture shows the starting pattern: the one the buttons start pressed at.
        elif ("".join(s.words() for s in sorted(slots, key=lambda s: int(s.attrs["data-kit-v"]))) != start
              or len(start) == width and read[0].words() != _row_reading(rows[int(start, 2)], heads)):
            problems.append("the picture shows the pattern the buttons start at, and its row's readings")
        if any(k.startswith("on") for n in root.walk() for k in n.attrs):
            problems.append("no on* attributes")
    return problems


@pytest.mark.parametrize(("value", "width", "signed"), [(5, 4, False), (0, 1, False), (-1, 1, True), (-3, 3, True),
                                                        (-56, 8, True), (200, 8, False)])
def test_every_register_fixture_follows_the_contract(value: int, width: int, signed: bool) -> None:
    assert bits_problems(fixture(value, width, signed)) == []


@pytest.mark.parametrize(("change", "problem"), [
    (('<th scope="row">0110</th>', '<th scope="row">0111</th>'),
     "one row per pattern, its th scope=row holding the bits, in counting order"),
    (('<th scope="col">signed</th>', '<th scope="col"></th>'), "column headers name the pattern and each reading"),
    (('<td>6</td><td>6</td><td>0x6</td>', '<td>6</td><td>6</td>'), "every row has one reading per column"),
    (('aria-pressed="false">bit 3</button>', 'aria-pressed="false"></button>'),
     "one labelled data-kit-bit button per bit, top bit first"),
    (('<button type="button" data-kit-bit aria-pressed="false">bit 3', '<button data-kit-bit aria-pressed="false">bit 3'),
     "every bit is a native toggle button with aria-pressed"),
    (('<div class="kit-ctl">', '<div>'), "the bit buttons sit inside .kit-ctl (hidden with scripts off)"),
    (('aria-live="polite">Press', '>Press'), "one data-kit-readout, aria-live=polite, with its first words"),
    ((' role="img"', ''), "one picture, drawn in the HTML, with an aria-label"),
    (('data-kit-v="1"', 'data-kit-v="0"'), "one data-kit-v slot per bit"),
    ((' data-kit-read=""', ''), "one data-kit-read line in the picture"),
    (('aria-pressed="false">bit 1', 'aria-pressed="true">bit 1'),
     "the picture shows the pattern the buttons start at, and its row's readings"),
    (('data-kit-read="">unsigned 5,', 'data-kit-read="">unsigned 6,'),
     "the picture shows the pattern the buttons start at, and its row's readings"),
    (('data-kit-bit aria-pressed="false">bit 3', 'data-kit-bit aria-pressed="false" onclick="x()">bit 3'),
     "no on* attributes"),
])
def test_the_bits_contract_catches_a_broken_page(change: tuple[str, str], problem: str) -> None:
    good = fixture(5, 4)
    broken = good.replace(*change, 1)
    assert broken != good, change
    assert problem in bits_problems(broken)


# ---- Stored states against an independent reference ----------------------------------------------


@pytest.mark.parametrize("width", range(1, kd.MAX_STATE_BITS + 1))
def test_every_stored_row_equals_the_reference(width: int) -> None:
    table = _draw(["bit-states", "--width", str(width), "--id", "s", "--label", "All patterns"])
    rows = re.findall(r'<tr><th scope="row">([01]+)</th><td>([^<]+)</td><td>([^<]+)</td><td>([^<]+)</td></tr>', table)
    assert len(rows) == 2 ** width
    for (pattern, *readings), bits in zip(rows, product((0, 1), repeat=width)):
        assert pattern == "".join(map(str, bits))
        assert tuple(readings) == reference(bits), pattern
    assert re.findall(r'<th scope="col">(\w+)</th>', table) == HEADS


def test_known_values_read_as_expected() -> None:
    # Hand-checked vectors, independent of both the tool and the reference above.
    assert reference((1, 1, 0, 0, 1, 0, 0, 0)) == ("200", "-56", "0xC8")
    assert reference((1, 0, 0, 0, 0, 0, 0, 0)) == ("128", "-128", "0x80")
    assert reference((0, 1, 1, 1, 1, 1, 1, 1)) == ("127", "127", "0x7F")
    assert reference((1, 0, 1)) == ("5", "-3", "0x5")
    assert reference((1,)) == ("1", "-1", "0x1")


@pytest.mark.parametrize("width", [0, 9, 32])
def test_states_refuse_widths_out_of_range(width: int, capsys) -> None:
    assert kd.main(["bit-states", "--width", str(width), "--id", "s", "--label", "x"]) == 2
    assert "1 to 8 bits" in capsys.readouterr().err


def test_states_tables_stay_small_enough_for_a_lesson() -> None:
    sizes = {w: len(_draw(["bit-states", "--width", str(w), "--id", "s", "--label", "x"]).encode()) for w in (4, 6, 8)}
    assert sizes[4] < 1_500 and sizes[6] < 5_000 and sizes[8] < 20_000, sizes


def test_the_bit_row_picture_carries_the_hooks() -> None:
    svg = kd.bits_svg(-56, 8, True, "b8", "Eight bits holding minus 56")
    slots = re.findall(r'<text class="kd-bit-v" [^>]*data-kit-v="(\d)">([01])</text>', svg)
    assert slots == [(str(i), b) for i, b in enumerate("11001000")]
    assert re.findall(r'<text [^>]*data-kit-read="">([^<]+)</text>', svg) == ["unsigned 200, signed -56, hex 0xC8"]
    assert svg == kd.bits_svg(-56, 8, True, "b8", "Eight bits holding minus 56")


# ---- The script, run on the fixture ----------------------------------------------------------------


def _gray(n: int) -> list[int]:
    """Which bit (0 the lowest) to flip at each press so the presses visit every pattern once."""
    codes = [i ^ (i >> 1) for i in range(2 ** n)]
    return [(a ^ b).bit_length() - 1 for a, b in zip(codes, codes[1:] + codes[:1])]


def _check_walk(snaps: list[kit.Node], start: str, flips: list[int],
                readings: tuple[str, ...] = ("unsigned", "signed", "hex")) -> None:
    n = len(start)
    state = list(start)
    for step, snap in enumerate(snaps):
        if step:
            i = n - 1 - flips[step - 1]
            state[i] = "1" if state[i] == "0" else "0"
        key = "".join(state)
        root = snap.find(lambda node: kit._kit(node, "bits"))[0]
        buttons = root.find(lambda node: node.has("data-kit-bit"))
        assert [b.attrs["aria-pressed"] for b in buttons] == [("true" if s == "1" else "false") for s in state]
        current = root.find(lambda node: node.has("aria-current"))
        assert len(current) == 1 and "is-on" in current[0].classes(), step
        assert [c.words() for c in current[0].children if c.tag == "th"] == [key]
        read = dict(zip(("unsigned", "signed", "hex"), reference(tuple(int(b) for b in key))))
        reading = ", ".join(f"{name} {read[name]}" for name in readings)
        slots = sorted(root.find(lambda node: node.has("data-kit-v")), key=lambda s: int(s.attrs["data-kit-v"]))
        assert "".join(s.words() for s in slots) == key
        assert root.find(lambda node: node.has("data-kit-read"))[0].words() == reading
        assert root.attrs["data-kit-bits"] == key
        readout = root.find(lambda node: node.has("data-kit-readout"))[0].words()
        # Loading says nothing new; each press says the pattern and its stored readings.
        assert readout == ("Press a bit to flip it." if step == 0 else f"bits {key}, {reading}")


@pytest.mark.skipif(kit_dom.NODE is None, reason="node is not installed")
@pytest.mark.parametrize(("value", "width", "signed"), [(5, 4, False), (-3, 3, True)])
def test_the_script_walks_every_pattern(value: int, width: int, signed: bool, tmp_path: Path) -> None:
    flips = _gray(width)
    presses = [("[data-kit-bit]", width - 1 - bit) for bit in flips]
    snaps = kit_dom.run(fixture(value, width, signed), SCRIPTS, presses, tmp_path)
    _check_walk(snaps, kd.to_bits(value, width), flips)


@pytest.mark.skipif(kit_dom.NODE is None, reason="node is not installed")
def test_the_script_flips_each_bit_of_an_eight_bit_register(tmp_path: Path) -> None:
    flips = list(range(8))
    presses = [("[data-kit-bit]", 7 - bit) for bit in flips]
    snaps = kit_dom.run(fixture(-56, 8, True), SCRIPTS, presses, tmp_path)
    _check_walk(snaps, "11001000", flips)


@pytest.mark.skipif(kit_dom.NODE is None, reason="node is not installed")
def test_a_register_drawn_unsigned_and_hex_says_only_those(tmp_path: Path) -> None:
    # A lesson before two's complement (dl-01) draws --readings unsigned,hex; bits.js needs no change.
    flips = _gray(4)
    presses = [("[data-kit-bit]", 3 - bit) for bit in flips]
    snaps = kit_dom.run(fixture(5, 4, readings=("unsigned", "hex")), SCRIPTS, presses, tmp_path)
    _check_walk(snaps, "0101", flips, ("unsigned", "hex"))


# A stepper in predict mode whose answer is the register's reading line, marked by the drawer
# (``bits --answer read --answer-for reg``): the bits stay in view while the reader predicts.
ASK = """<div class="stepper" id="reg" data-kit="stepper" data-kit-predict>
<ol data-kit-steps>
<li>The register holds 0101.</li>
<li>Read as a number, it is 5.</li>
</ol>
<div class="kit-ctl">
<div class="kit-btns" role="group" aria-label="Walk through the reading">
<button type="button" data-kit-back>Back</button>
<button type="button" data-kit-next>Next</button>
</div>
<p data-kit-readout aria-live="polite">Predict what 0101 reads as, then press Next.</p>
</div>
</div>
"""


def predicting_register() -> str:
    svg = _draw(["bits", "--value", "5", "--width", "4", "--id", "b4", "--label", "4 bits holding 5",
                 "--answer", "read", "--answer-for", "reg"])
    table = _draw(["bit-states", "--width", "4", "--id", "b4", "--label", "Every pattern of 4 bits"])
    return ASK + page(svg, table, "0101")


def test_a_register_with_a_marked_reading_follows_both_contracts() -> None:
    html = predicting_register()
    assert html.count("data-kit-answer") == 1
    assert bits_problems(html) == [] and kit.predict_problems(kit.parse(html)) == []


@pytest.mark.skipif(kit_dom.NODE is None, reason="node is not installed")
def test_answer_read_hides_only_the_reading_line_until_the_first_step(tmp_path: Path) -> None:
    scripts = [kit.CURRENT / "core.js", kit.CURRENT / "stepper.js", BITS_JS]
    presses = [("[data-kit-bit]", 3), ("[data-kit-next]", 0), ("[data-kit-back]", 0)]
    load, flipped, *steps = kit_dom.run(predicting_register(), scripts, presses, tmp_path)

    def hidden(snap: kit.Node) -> list[kit.Node]:
        return [n for n in snap.walk() if "kit-hidden" in n.classes()]

    assert [(n.tag, n.attrs.get("class"), n.attrs.get("data-kit-answer")) for n in hidden(load)] == [
        ("text", "kd-read kit-hidden", "reg")]
    assert hidden(load)[0].words() == "unsigned 5, signed 5, hex 0x5"
    # A flip before the first step still updates the hidden line and keeps it hidden.
    assert [n.words() for n in hidden(flipped)] == ["unsigned 4, signed 4, hex 0x4"]
    for k, snap in enumerate(steps):
        assert hidden(snap) == [], k
