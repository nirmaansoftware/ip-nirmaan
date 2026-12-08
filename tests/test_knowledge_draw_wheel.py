"""The number wheel drawer in ``scripts/knowledge_draw.py`` (council 2026-12-07, C10 and C12; lesson dl-02).

Every label is checked against conversions written here: the bits by repeated halving, the
unsigned value as a sum of weights, the signed value with the top bit weighing -2**(n-1). Every
step of a 4-bit wheel is checked against the lesson's own rules: a carry out when the unsigned sum
reaches 16, an overflow when two numbers of the same sign give a result of the other sign. The
geometry is checked for a 390 px screen: the drawing is at most 390 units wide and no two labels,
at 12 px monospace, overlap or leave the picture.
"""

from __future__ import annotations

import importlib.util
import itertools
import math
import re
import xml.etree.ElementTree as ET
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
EXAMPLE = ROOT / "knowledge-src" / "_example"
SVG = "{http://www.w3.org/2000/svg}"
CHAR_W, ASCENT, DESCENT = 7.2, 9, 3  # 12 px monospace


def _load(name: str):
    spec = importlib.util.spec_from_file_location(name, ROOT / "scripts" / f"{name}.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


kd = _load("knowledge_draw")


def bits_by_halving(value: int, width: int) -> str:
    out = ""
    for _ in range(width):
        out = str(value % 2) + out
        value //= 2
    return out


def unsigned_by_weights(bits: str) -> int:
    return sum(2 ** k for k, b in enumerate(reversed(bits)) if b == "1")


def signed_by_weights(bits: str) -> int:
    return -(2 ** (len(bits) - 1)) * int(bits[0]) + unsigned_by_weights(bits[1:])


def _positions(root: ET.Element) -> list[ET.Element]:
    return [g for g in root.iter(f"{SVG}g") if "kd-wh-pos" in (g.get("class") or "").split()]


def _centre(root: ET.Element) -> tuple[float, float]:
    ring = root.find(f"{SVG}circle[@class='kd-wh-ring']")
    return float(ring.get("cx")), float(ring.get("cy"))


def _angle(cx: float, cy: float, x: float, y: float) -> float:
    """Degrees clockwise from the top."""
    return math.degrees(math.atan2(x - cx, cy - y)) % 360


@pytest.mark.parametrize("width", [3, 4, 5])
def test_every_label_matches_an_independent_conversion(width):
    root = ET.fromstring(kd.wheel_svg(kd.Wheel(width), "wh", "wheel"))
    places = _positions(root)
    assert len(places) == 2 ** width
    cx, cy = _centre(root)
    for p, g in enumerate(places):
        bits = bits_by_halving(p, width)
        want = [bits, str(unsigned_by_weights(bits)), str(signed_by_weights(bits))]
        assert [g.get("data-bits"), g.get("data-unsigned"), g.get("data-signed")] == want
        texts = g.findall(f"{SVG}text")
        assert [t.text for t in texts] == want
        assert [t.get("class") for t in texts] == ["kd-wh-b", "kd-wh-u", "kd-wh-s"]
        for t in texts:  # each label sits on its own spoke, counting clockwise from the top
            spoke = re.fullmatch(r"rotate\(\S+ (\S+) (\S+)\)", t.get("transform") or "")
            x, y = (float(spoke[1]), float(spoke[2])) if spoke else (float(t.get("x")), float(t.get("y")) - 4)
            assert _angle(cx, cy, x, y) == pytest.approx(360 * p / 2 ** width, abs=0.5)
    signed = sorted(int(g.get("data-signed")) for g in places)
    assert signed == list(range(-(2 ** (width - 1)), 2 ** (width - 1)))


@pytest.mark.parametrize("width", [3, 4, 5])
def test_the_wraps_are_marked_between_the_right_places(width):
    root = ET.fromstring(kd.wheel_svg(kd.Wheel(width), "wh", "wheel"))
    cx, cy = _centre(root)
    top = 2 ** (width - 1)
    step = 360 / 2 ** width
    wraps = {}
    for g in root.iter(f"{SVG}g"):
        if "kd-wh-wrap" in (g.get("class") or "").split():
            x0, y0, x1, y1 = (float(v) for v in re.findall(r"-?\d+(?:\.\d)?", g.find(f"{SVG}path").get("d")))
            assert _angle(cx, cy, x0, y0) == pytest.approx(_angle(cx, cy, x1, y1), abs=0.5)
            wraps[g.get("class").split()[1]] = (_angle(cx, cy, x1, y1), g.find(f"{SVG}text").text)
    assert wraps["kd-wh-wrap-signed"][0] == pytest.approx((top - 0.5) * step, abs=0.5)
    assert wraps["kd-wh-wrap-signed"][1] == f"signed wrap: {top - 1} to {-top}"
    assert wraps["kd-wh-wrap-unsigned"][0] == pytest.approx(360 - step / 2, abs=0.5)
    assert wraps["kd-wh-wrap-unsigned"][1] == f"unsigned wrap: {2 ** width - 1} to 0"


def test_every_four_bit_step_gives_the_right_carry_and_overflow():
    for start, add in itertools.product(range(-8, 16), range(-8, 16)):
        a, b = bits_by_halving(start % 16, 4), bits_by_halving(add % 16, 4)
        total = unsigned_by_weights(a) + unsigned_by_weights(b)
        result = bits_by_halving(total % 16, 4)
        carry = int(total >= 16)
        overflow = int(a[0] == b[0] != result[0])
        wh = kd.Wheel(4, start=start, add=add)
        assert (wh.step["carry"], wh.step["overflow"]) == (carry, overflow), (start, add)
        assert wh.places[wh.step["to"]]["bits"] == result


def test_a_step_draws_an_arc_the_right_way_and_reads_it_out():
    text = kd.wheel_svg(kd.Wheel(4, start=6, add=3), "wh", "6 plus 3")
    root = ET.fromstring(text)
    step = next(g for g in root.iter(f"{SVG}g") if g.get("class") == "kd-wh-step")
    assert {k: step.get(k) for k in ("data-from", "data-add", "data-to", "data-carry", "data-overflow")} == \
        {"data-from": "0110", "data-add": "0011", "data-to": "1001", "data-carry": "0", "data-overflow": "1"}
    arc = step.find(f"{SVG}path").get("d")
    assert re.search(r"A\S+ \S+ 0 0 1 ", arc)  # three places clockwise: short arc, clockwise sweep
    assert [t.text for t in step.findall(f"{SVG}text")] == [
        "0110 + 0011 = 1001", "unsigned 6 + 3 gives 9: no carry out", "signed 6 + 3 gives -7: overflow, wrapped"]
    classes = {g.get("data-bits"): g.get("class") for g in _positions(root)}
    assert classes["0110"] == "kd-wh-pos kd-wh-from" and classes["1001"] == "kd-wh-pos kd-wh-to"
    back = ET.fromstring(kd.wheel_svg(kd.Wheel(4, start=6, add=-3), "wh", "6 minus 3"))
    step = next(g for g in back.iter(f"{SVG}g") if g.get("class") == "kd-wh-step")
    assert re.search(r"A\S+ \S+ 0 0 0 ", step.find(f"{SVG}path").get("d"))  # anticlockwise
    assert step.get("data-carry") == "1" and step.get("data-overflow") == "0"  # carry, yet correct
    far = ET.fromstring(kd.wheel_svg(kd.Wheel(4, start=0, add=15), "wh", "far"))
    assert re.search(r"A\S+ \S+ 0 1 1 ", far.find(f".//{SVG}path[@class='kd-wh-arc']").get("d"))
    still = ET.fromstring(kd.wheel_svg(kd.Wheel(4, start=5, add=0), "wh", "still"))
    assert still.find(f".//{SVG}path[@class='kd-wh-arc']") is None


def test_highlights_take_either_reading_of_a_pattern():
    root = ET.fromstring(kd.wheel_svg(kd.Wheel(4, highlight=[-7, 9, 0b0011]), "wh", "x"))
    on = [g.get("data-bits") for g in _positions(root) if "kd-wh-on" in g.get("class").split()]
    assert on == ["0011", "1001"]


def _boxes(root: ET.Element) -> list[tuple[str, list[tuple[float, float]]]]:
    """Every label as the four corners of its box, turned with the label."""
    out = []
    for t in root.iter(f"{SVG}text"):
        x, y, w = float(t.get("x")), float(t.get("y")), CHAR_W * len(t.text)
        left = {"middle": x - w / 2, "start": x, "end": x - w}[t.get("text-anchor")]
        corners = [(left, y - ASCENT), (left + w, y - ASCENT), (left + w, y + DESCENT), (left, y + DESCENT)]
        spoke = re.fullmatch(r"rotate\((\S+) (\S+) (\S+)\)", t.get("transform") or "")
        if spoke:
            a, ox, oy = (float(v) for v in spoke.groups())
            c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
            corners = [(ox + (px - ox) * c - (py - oy) * s, oy + (px - ox) * s + (py - oy) * c) for px, py in corners]
        out.append((t.text, corners))
    return out


def _overlap(p: list[tuple[float, float]], q: list[tuple[float, float]]) -> bool:
    """Separating axes for two convex quadrilaterals; touching within half a unit is not overlap."""
    for shape in (p, q):
        for i in range(4):
            (x0, y0), (x1, y1) = shape[i], shape[(i + 1) % 4]
            nx, ny = y1 - y0, x0 - x1
            length = math.hypot(nx, ny)
            pa = [(x * nx + y * ny) / length for x, y in p]
            qa = [(x * nx + y * ny) / length for x, y in q]
            if max(pa) <= min(qa) + 0.5 or max(qa) <= min(pa) + 0.5:
                return False
    return True


@pytest.mark.parametrize("width, start, add", [(3, None, None), (3, 3, 7), (4, None, None), (4, -8, -8),
                                                (4, 15, 15), (5, None, None), (5, -16, 31), (5, 6, 3)])
def test_geometry_fits_a_phone_and_no_labels_collide(width, start, add):
    text = kd.wheel_svg(kd.Wheel(width, highlight=[1], start=start, add=add), "wh", "wheel")
    root = ET.fromstring(text)
    vw, vh = (float(v) for v in root.get("viewBox").split()[2:])
    assert vw <= 390
    boxes = _boxes(root)
    for label, corners in boxes:
        assert all(0 <= x <= vw and 0 <= y <= vh for x, y in corners), label
    for (la, a), (lb, b) in itertools.combinations(boxes, 2):
        assert not _overlap(a, b), (la, lb)
    for c in root.iter(f"{SVG}circle"):
        x, y, r = (float(c.get(k)) for k in ("cx", "cy", "r"))
        assert r <= x <= vw - r and r <= y <= vh - r


def test_wheel_svg_is_accessible_and_colourless():
    label = "A four-bit number wheel"
    text = kd.wheel_svg(kd.Wheel(4, highlight=[3], start=6, add=3), "wh4", label)
    root = ET.fromstring(text)
    assert root.get("role") == "img" and root.get("aria-label") == label
    assert root.get("width") is None and root.get("height") is None
    ids = [e.get("id") for e in root.iter() if e.get("id")]
    assert len(ids) == len(set(ids)) and all(i.startswith("wh4") for i in ids)
    assert not re.search(r'\b(fill|stroke|style|color)=|#[0-9a-fA-F]{3,6}\b|rgb\(', text)
    assert text == kd.wheel_svg(kd.Wheel(4, highlight=[3], start=6, add=3), "wh4", label)


def test_wheel_html_is_the_same_as_a_table():
    out = kd.wheel_html(kd.Wheel(4, highlight=[-7], start=6, add=3), "wh", "Four-bit wheel")
    rows = re.findall(r'<tr(?: class="kd-wh-on")? data-bits="([01]{4})"><th scope="row">\1</th>'
                      r"<td>(-?\d+)</td><td>(-?\d+)</td><td>(.*?)</td></tr>", out)
    assert len(rows) == 16
    for p, (bits, unsigned, signed, _note) in enumerate(rows):
        assert bits == bits_by_halving(p, 4)
        assert (int(unsigned), int(signed)) == (unsigned_by_weights(bits), signed_by_weights(bits))
    notes = {bits: note for bits, _, _, note in rows}
    assert notes["0111"] == "signed wrap: next is -8" and notes["1111"] == "unsigned wrap: next is 0"
    assert notes["0110"] == "step starts here" and notes["1001"] == "marked; step ends here"
    assert '<tr class="kd-wh-on" data-bits="1001">' in out
    assert out.count('<p class="kd-read">') == 3 and "overflow, wrapped" in out


def test_command_line_wheel_and_its_errors(tmp_path, capsys):
    argv = ["wheel", "--width", "4", "--from", "6", "--add", "3", "--highlight", "0b0110,-7",
            "--id", "wh", "--label", "Wheel"]
    assert kd.main([*argv, "-o", str(tmp_path / "one.svg")]) == 0
    assert kd.main([*argv, "-o", str(tmp_path / "two.svg")]) == 0
    assert (tmp_path / "one.svg").read_bytes() == (tmp_path / "two.svg").read_bytes()
    for bad, message in [(["--width", "6"], "3 to 5 bits"), (["--width", "4", "--from", "1"], "needs both"),
                         (["--width", "4", "--highlight", "16"], "does not fit"),
                         (["--width", "4", "--from", "1", "--add", "-9"], "does not fit")]:
        assert kd.main(["wheel", *bad, "--id", "w", "--label", "x"]) == 2
        assert message in capsys.readouterr().err


def test_committed_example_wheel_is_dl02s_picture():
    assert kd.run_folder(EXAMPLE, check=True) == 0
    root = ET.fromstring((EXAMPLE / "wheel-dl02.svg").read_text(encoding="utf-8"))
    assert [g.get("data-signed") for g in _positions(root)] == [str(v) for v in [*range(8), *range(-8, 0)]]
    step = next(g for g in root.iter(f"{SVG}g") if g.get("class") == "kd-wh-step")
    assert (step.get("data-to"), step.get("data-carry"), step.get("data-overflow")) == ("1001", "0", "1")
