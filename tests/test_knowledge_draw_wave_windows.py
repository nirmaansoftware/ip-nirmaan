"""Time windows and marked times over a waveform: ``knowledge_draw.py wave --window --mark --note``.

Lesson cft-06 (setup and hold, docs/knowledge-blueprints/clocks-flip-flops-and-timing.md) lays a
setup window before a clock edge and a hold window after it over a recorded run, with arrows for
named arrival times. The windows are not simulated: they come from stored numbers, so the drawing
carries the lesson's caption line (``--note``) saying so.

* Placement: each window is shaded over the signal rows exactly between its two times, each mark is
  an arrow at its time, every label and the caption are visible text, and all of them are in the
  picture's text alternative in words (aria-label; the HTML table's caption).
* Bad inputs fail cleanly (exit 2 and a message): START not before END, empty or long labels,
  unreadable numbers, times outside the drawn range, a caption missing or given alone, too many.
* Without the options every drawing keeps today's bytes, and the cursor contract still holds with
  them.
* Crown jewel: a lesson uses the overlay from its own run.toml, with no other change anywhere.
"""

from __future__ import annotations

import json
import re
import xml.etree.ElementTree as ET

import pytest

from test_knowledge_draw import (FIXTURE_SIGNALS, FIXTURE_UNMARKED_SHA256, FIXTURE_VCD, HALF_ADDER, ROOT, SVG,
                                 UNMARKED_SHA256, _assert_accessible, _draw_at_root, _sha, kd)
from test_knowledge_kit_wave import lesson, wave_problems

EXAMPLE = ROOT / "knowledge-src" / "_example"
WAVE_CSS = ROOT / "site" / "knowledge" / "kit" / "v1" / "wave.css"
NOTE = "The check, drawn from the stored numbers; not simulated behaviour"
# The fixture's clock rises at 5, 15 and 25, so its steps are 0, 5, 15, 25, 30 at x = 96, 160, 224,
# 288, 352: 6.4 px per ns from 5 to 25.
WINDOWS = [(13, 15, "setup"), (15, 17, "hold")]
MARKED = [(16, "late d")]
FIX_ARGV = ["wave", "--vcd", "run.vcd", "--signals", "clk,d,bus=data,en", "--clock", "clk",
            "--window", "13:15:setup", "--window", "15:17:hold", "--mark", "16:late d", "--note", NOTE,
            "--id", "fx", "--label", "Fixture"]


def _overlay_svg(**extra) -> str:
    vcd = kd.parse_vcd(FIXTURE_VCD)
    kw = {"windows": WINDOWS, "marked": MARKED, "note": NOTE, **extra}
    return kd.wave_svg(vcd, FIXTURE_SIGNALS, "fx", "Fixture", "clk", **kw)


def _cls(root: ET.Element, name: str) -> list[ET.Element]:
    return [e for e in root.iter() if name in (e.get("class") or "").split()]


WORDS = ("Fixture The check, drawn from the stored numbers; not simulated behaviour. "
         "Shaded windows: setup from 13 ns to 15 ns; hold from 15 ns to 17 ns. Marked times: late d at 16 ns.")


# --- placement ------------------------------------------------------------------------------------

def test_windows_are_shaded_exactly_between_their_times_over_the_signal_rows():
    root = _assert_accessible(_overlay_svg(), WORDS)
    # Three overlay rows (two windows, one mark) above the signals: they start at 8 + 3 * 18 + 6.
    top, bottom = 68, 68 + 44 * 4
    wins = _cls(root, "kd-win")
    assert [(w.get("x"), w.get("y"), w.get("width"), w.get("height")) for w in wins] == [
        ("211.2", str(top), "12.8", str(bottom - top)), ("224", str(top), "12.8", str(bottom - top))]
    # The time axis does not move: the setup window ends on the clock edge at 15 (x = 224).
    cycles = _cls(root, "kd-cycle")
    assert [c.get("data-x0") for c in cycles] == ["96", "160", "224", "288"]
    assert {c.find(f"{SVG}rect").get("y") for c in cycles} == {str(top)}
    # Shading sits over the step slots and behind the signals.
    order = [(e.get("class") or "").split()[0] for e in root]
    wins = [i for i, c in enumerate(order) if c == "kd-win"]
    assert max(i for i, c in enumerate(order) if c == "kd-cycle") < wins[0]
    assert wins[-1] < min(i for i, c in enumerate(order) if c == "kd-sig")


def test_each_window_has_a_bracket_and_a_label_in_its_own_row():
    root = _svg_root()
    dims = [d.get("d") for d in _cls(root, "kd-dim")]
    assert dims == ["M211.2 13V21M211.2 17H224M224 13V21", "M224 31V39M224 35H236.8M236.8 31V39"]
    names = [(t.get("x"), t.get("y"), t.get("text-anchor"), t.text) for t in _cls(root, "kd-ann")]
    assert names == [("230", "21", "start", "setup"), ("242.8", "39", "start", "hold"),
                     ("236.4", "57", "start", "late d")]


def test_a_mark_is_an_arrow_at_its_time_down_to_the_time_axis():
    root = _svg_root()
    arrows = [a.get("d") for a in _cls(root, "kd-mark")]
    assert arrows == ["M230.4 53V244M226.4 238L230.4 244L234.4 238"]


def test_the_caption_line_is_visible_text_under_the_time_axis():
    root = _svg_root()
    lines = _cls(root, "kd-note")
    assert " ".join(t.text for t in lines) == NOTE
    width, height = (float(v) for v in root.get("viewBox").split()[2:])
    assert all(float(t.get("y")) > 244 + 24 for t in lines)
    assert height == 244 + 36 + 18 * len(lines)
    # Wrapped to the drawing's width at about 8 px a character, starting at the left.
    assert all(t.get("x") == "4" and len(t.text) * 8 <= width - 8 for t in lines)


def test_a_label_that_does_not_fit_on_the_right_goes_left_of_its_window():
    root = _svg_root(windows=[(25, 30, "late window")], marked=[])
    ann = _cls(root, "kd-ann")
    assert [(t.get("x"), t.get("text-anchor"), t.text) for t in ann] == [("282", "end", "late window")]


def test_the_table_caption_carries_the_same_words():
    vcd = kd.parse_vcd(FIXTURE_VCD)
    plain = kd.wave_html(vcd, FIXTURE_SIGNALS, "fx", "Fixture", "clk")
    table = kd.wave_html(vcd, FIXTURE_SIGNALS, "fx", "Fixture", "clk", windows=WINDOWS, marked=MARKED, note=NOTE)
    assert f"<caption>{WORDS}</caption>" in table
    assert table.replace(WORDS, "Fixture") == plain


def test_same_options_give_the_same_bytes_and_the_cursor_contract_holds():
    assert _overlay_svg().encode() == _overlay_svg().encode()
    vcd = kd.parse_vcd(FIXTURE_VCD)
    table = kd.wave_html(vcd, FIXTURE_SIGNALS, "fx", "Fixture", "clk", windows=WINDOWS, marked=MARKED, note=NOTE)
    assert wave_problems(lesson(_overlay_svg(), table)) == []


def test_the_kit_shades_windows_with_the_text_colour_so_both_themes_read():
    css = WAVE_CSS.read_text(encoding="utf-8")
    rule = re.search(r"\.kd-wave \.kd-win \{([^}]*)\}", css)
    assert rule and "fill: currentColor" in rule.group(1) and "fill-opacity" in rule.group(1)
    assert re.search(r"\.kd-wave :is\([^)]*\.kd-dim[^)]*\.kd-mark[^)]*\) \{ stroke-width: 1; \}", css)


def _svg_root(**extra) -> ET.Element:
    return ET.fromstring(_overlay_svg(**extra))


# --- without the options, today's bytes -----------------------------------------------------------

def test_without_the_options_every_wave_drawing_keeps_its_bytes():
    vcd = kd.parse_vcd(FIXTURE_VCD)
    for fmt, draw in (("svg", kd.wave_svg), ("html", kd.wave_html)):
        assert _sha(draw(vcd, FIXTURE_SIGNALS, "fx", "Fixture", "clk")) == FIXTURE_UNMARKED_SHA256[fmt]
        assert _sha(draw(vcd, FIXTURE_SIGNALS, "fx", "Fixture", "clk", windows=(), marked=(), note=None)) == \
            FIXTURE_UNMARKED_SHA256[fmt]
    for argv in (tuple(HALF_ADDER), (*HALF_ADDER, "--format", "html")):
        assert _sha(_draw_at_root(argv)) == UNMARKED_SHA256[argv]
    assert kd.run_folder(EXAMPLE, check=True) == 0


# --- bad inputs ------------------------------------------------------------------------------------

BASE = ["wave", "--vcd", "knowledge-src/_example/half_adder.vcd", "--signals", "half_adder_tb.a=a",
        "--id", "w", "--label", "x"]


@pytest.mark.parametrize(("extra", "says"), [
    (["--window", "15:13:setup", "--note", NOTE], "START must be before END"),
    (["--window", "15:15:setup", "--note", NOTE], "START must be before END"),
    (["--window", "1:3:", "--note", NOTE], "a label of 1 to 24 characters"),
    (["--window", "1:3:" + "w" * 25, "--note", NOTE], "a label of 1 to 24 characters"),
    (["--window", "1:3", "--note", NOTE], "START:END:LABEL"),
    (["--window", "a:3:setup", "--note", NOTE], "START:END:LABEL"),
    (["--window", "-1:3:setup", "--note", NOTE], "START:END:LABEL"),
    (["--mark", "x:late", "--note", NOTE], "TIME:LABEL"),
    (["--mark", "5:", "--note", NOTE], "a label of 1 to 24 characters"),
    (["--window", "1:3:setup"], "--window and --mark need --note"),
    (["--mark", "5:late"], "--window and --mark need --note"),
    (["--note", NOTE], "--note needs --window or --mark"),
    (["--note", "n" * 121, "--mark", "5:late"], "--note is 1 to 120 characters"),
    ([*(a for k in range(5) for a in ("--window", f"{k}:{k + 1}:w{k}")), "--note", NOTE], "at most 4 windows"),
    ([*(a for k in range(5) for a in ("--mark", f"{k}:m{k}")), "--note", NOTE], "at most 4 marks"),
])
def test_bad_overlay_options_are_refused_by_the_command_line(extra, says, capsys):
    with pytest.raises(SystemExit) as stop:
        kd.main([*BASE, *extra])
    assert stop.value.code == 2 and says in capsys.readouterr().err


@pytest.mark.parametrize(("extra", "says"), [
    (["--window", "35:50:late"], "--window 35:50:late is outside the drawn time, 0 to 40"),
    (["--window", "30:41:late"], "--window 30:41:late is outside the drawn time, 0 to 40"),
    (["--mark", "41:late"], "--mark 41:late is outside the drawn time, 0 to 40"),
    (["--from", "10", "--mark", "5:early"], "--mark 5:early is outside the drawn time, 10 to 40"),
])
def test_times_outside_the_drawing_are_refused(extra, says, capsys, monkeypatch):
    monkeypatch.chdir(ROOT)
    for fmt in ("svg", "html"):
        assert kd.main([*BASE, *extra, "--note", NOTE, "--format", fmt]) == 2
        assert says in capsys.readouterr().err


def test_a_window_on_the_ends_of_the_drawn_time_is_allowed(monkeypatch):
    monkeypatch.chdir(ROOT)
    text = _draw_at_root([*BASE, "--window", "0:40:all", "--mark", "40:end", "--note", NOTE])
    assert 'class="kd-win" x="96"' in text and "all from 0 ns to 40 ns" in text


# --- crown jewel: a lesson uses the overlay from its run.toml alone ---------------------------------

def test_a_lesson_uses_the_overlay_through_its_run_toml_with_no_other_change(tmp_path, capsys):
    """A cft-06 style folder: a recorded VCD, and two [[picture]] entries naming the windows."""
    (tmp_path / "run.vcd").write_text(FIXTURE_VCD, encoding="utf-8")
    table = [a if a != "Fixture" else "The run, step by step" for a in FIX_ARGV] + ["--format", "html"]
    pictures = [("check.svg", FIX_ARGV), ("check.html", table)]
    (tmp_path / "run.toml").write_text("".join(
        f"[[picture]]\nout = {json.dumps(out)}\nargv = {json.dumps(argv)}\n" for out, argv in pictures),
        encoding="utf-8")
    assert kd.main(["folder", str(tmp_path)]) == 0
    assert kd.main(["folder", str(tmp_path), "--check"]) == 0
    svg, html_table = (tmp_path / "check.svg").read_text(), (tmp_path / "check.html").read_text()
    assert svg == _overlay_svg()
    assert wave_problems(lesson(svg, html_table)) == []
    assert "Shaded windows: setup from 13 ns to 15 ns; hold from 15 ns to 17 ns." in html_table
    # The overlay is part of the bytes: a picture drawn without a window differs.
    (tmp_path / "check.svg").write_text(re.sub(r'<rect class="kd-win"[^>]*/>', "", svg, count=1), encoding="utf-8")
    assert kd.main(["folder", str(tmp_path), "--check"]) == 1
    assert "differs: check.svg" in capsys.readouterr().out
    # A window outside the run fails the folder, and says which.
    toml = (tmp_path / "run.toml").read_text().replace("15:17:hold", "29:31:hold")
    (tmp_path / "run.toml").write_text(toml, encoding="utf-8")
    assert kd.main(["folder", str(tmp_path), "--check"]) == 2
    assert "--window 29:31:hold is outside the drawn time, 0 to 30" in capsys.readouterr().err


def test_the_overlay_is_documented_where_lessons_look():
    readme = (ROOT / "knowledge-src" / "README.md").read_text(encoding="utf-8")
    for word in ("--window START:END:LABEL", "--mark TIME:LABEL", "--note", "kd-win", "kd-mark", "kd-note"):
        assert word in readme, word
    assert "--window" in (kd.__doc__ or "")
