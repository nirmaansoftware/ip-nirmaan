"""The event queue of one time step: ``knowledge_draw.py event-queue`` (blueprint
docs/knowledge-blueprints/testbenches-from-zero.md, "Gaps and planned drawers"; lesson tb-01).

The steps file lists the events of one time step in the order shown; the log is the text a recorded
run printed. Every value the drawing shows comes from the log, and the steps file is checked
against it:

* (1) each event's ``log`` line, in order, is a subsequence of the log's lines at one time stamp,
  and every ``NAME=VALUE`` in an event's words is the value the log prints next for NAME; anything
  else is refused with exit 2 and the reason;
* (2) within a pass ``active`` comes before ``nba``, ``pass`` never decreases, ``end`` comes last
  and once;
* (3) the SVG stores events + 1 states (state 0 is the empty step) with the stepper's hooks;
* (4) the SVG is accessible and drawn; (5) the same input gives the same bytes; (6) the committed
  example regenerates byte for byte, and its log is the recorded run's own output.
* Crown jewel: the regions are a registry; a region added from outside is drawn and ordered with no
  change to the drawer.
"""

from __future__ import annotations

import json
import re
import tomllib
import xml.etree.ElementTree as ET

import pytest

import test_knowledge_kit as kit
from test_knowledge_draw import ROOT, SVG, _assert_accessible, kd

EXAMPLE = ROOT / "knowledge-src" / "_example"

# A FIXTURE for these tests only, written by hand in the shape of the example's recorded log
# (knowledge-src/_example/delta.log); it is not a simulator run.
FIXTURE_LOG = """0 ns q changed: q=0
0 ns y changed: y=1
10 ns block runs: q=0
10 ns q changed: q=1
10 ns y changed: y=0
10 ns end of step: q=1 y=0
tb.v:12: $finish called at 11 (1ns)
"""

EVENTS = [
    {"region": "active", "pass": 1, "text": "the block runs and prints q=0", "log": "10 ns block runs: q=0"},
    {"region": "nba", "pass": 1, "text": "q updates to q=1"},
    {"region": "active", "pass": 2, "text": "q's change wakes a print", "log": "10 ns q changed: q=1"},
    {"region": "active", "pass": 2, "text": "the assign gives y=0"},
    {"region": "active", "pass": 2, "text": "y's change wakes a print", "log": "10 ns y changed: y=0"},
    {"region": "end", "pass": 2, "text": "$strobe prints", "log": "10 ns end of step: q=1 y=0"},
]


def steps(events=None) -> dict:
    return {"event": [dict(e) for e in (EVENTS if events is None else events)]}


def with_event(k: int, **change) -> dict:
    events = [dict(e) for e in EVENTS]
    events[k] = {key: value for key, value in {**events[k], **change}.items() if value is not None}
    return steps(events)


def toml_of(data: dict) -> str:
    out = []
    for e in data["event"]:
        out.append("[[event]]")
        out += [f"{key} = {json.dumps(value)}" for key, value in e.items()]
    return "\n".join(out) + "\n"


def svg_of(data: dict, log: str = FIXTURE_LOG) -> str:
    return kd.event_queue_svg(kd.load_event_queue(data, log), "eq", "One time step")


def refused(data: dict, log: str = FIXTURE_LOG) -> str:
    with pytest.raises(ValueError) as caught:
        kd.load_event_queue(data, log)
    return str(caught.value)


def states(text: str) -> list[ET.Element]:
    return [g for g in ET.fromstring(text).iter(f"{SVG}g") if "kd-eq-state" in (g.get("class") or "").split()]


# ---- (1) checked against the log --------------------------------------------------------------------


def test_the_time_and_the_log_lines_are_read_from_the_log() -> None:
    eq = kd.load_event_queue(steps(), FIXTURE_LOG)
    assert eq.time == "10 ns"
    assert eq.lines == ["10 ns block runs: q=0", "10 ns q changed: q=1", "10 ns y changed: y=0",
                        "10 ns end of step: q=1 y=0"]
    assert [e.line for e in eq.events] == [0, None, 1, None, 2, 3]
    svg = svg_of(steps())
    for line in eq.lines:
        assert f">{line}</text>" in svg
    assert re.search(r'<text class="kd-eq-time"[^>]*>[^<]*\b10 ns\b', svg)


@pytest.mark.parametrize("change, says", [
    (dict(log="10 ns block runs: q=1"), "is not in the log at 10 ns"),
    (dict(log="0 ns block runs: q=0"), "is not in the log at 0 ns"),
    (dict(log="block runs: q=0"), "starts with no time stamp"),
])
def test_a_log_line_the_run_did_not_print_is_refused(change, says) -> None:
    assert says in refused(with_event(0, **change))


def test_log_lines_out_of_the_logs_order_are_refused() -> None:
    events = [dict(e) for e in EVENTS]
    events[2]["log"], events[4]["log"] = events[4]["log"], events[2]["log"]
    assert "out of the log's order" in refused(steps(events))


def test_log_lines_from_two_time_stamps_are_refused() -> None:
    assert "one time step" in refused(with_event(2, log="0 ns q changed: q=0"))


def test_a_steps_file_with_no_log_line_has_no_time_and_is_refused() -> None:
    events = [{"region": "active", "pass": 1, "text": "a block runs"}, {"region": "end", "pass": 1, "text": "done"}]
    assert "needs a log line" in refused(steps(events))


@pytest.mark.parametrize("k, text, says", [
    (1, "q updates to q=0", "q=0, but the log prints q=1 next"),
    (3, "the assign gives y=1", "y=1, but the log prints y=0 next"),
    (3, "the assign gives z=0", "no log line at 10 ns from here on prints z"),
    (1, "q updates 0 to 1", "a value outside NAME=VALUE"),
])
def test_values_in_the_words_are_checked_against_the_log(k, text, says) -> None:
    assert says in refused(with_event(k, text=text))


def test_a_value_is_checked_against_the_next_line_that_prints_it() -> None:
    # Before q's update the block printed q=0; after it, the next line naming q says q=1.
    assert "q=1" in refused(with_event(0, text="the block runs and prints q=1"))
    kd.load_event_queue(with_event(1, text="q updates to q=1, and y=0 follows"), FIXTURE_LOG)


# ---- (2) the order of regions and passes ----------------------------------------------------------------


@pytest.mark.parametrize("events, says", [
    ([EVENTS[1], EVENTS[0], *EVENTS[2:]], "active comes before nba within a pass"),
    ([*EVENTS[:2], {**EVENTS[2], "pass": 1}, *EVENTS[3:]], "active comes before nba within a pass"),
    ([*EVENTS[:5], {**EVENTS[5], "pass": 1}], "pass never decreases"),
    ([{**EVENTS[0], "pass": 2}, *EVENTS[1:]], "the first event is pass 1"),
    ([*EVENTS[:2], *[{**e, "pass": 3} for e in EVENTS[2:]]], "pass goes up by one"),
    (EVENTS[:5], "end comes last, once"),
    ([*EVENTS[:5], EVENTS[5], EVENTS[5]], "end comes last, once"),
    ([*EVENTS[:4], EVENTS[5], EVENTS[4]], "end comes last, once"),
    ([{**EVENTS[0], "region": "inactive"}, *EVENTS[1:]], "region is one of active, nba, end"),
    ([{**EVENTS[0], "pass": "1"}, *EVENTS[1:]], "pass is a whole number"),
    ([{**EVENTS[0], "text": ""}, *EVENTS[1:]], "text of 1 to"),
    ([{**EVENTS[0], "colour": "red"}, *EVENTS[1:]], "unknown key"),
    ([], "1 to 12 events"),
])
def test_the_order_rules_are_enforced(events, says) -> None:
    assert says in refused(steps(events))


def test_a_later_active_event_is_drawn_as_the_return_to_the_active_box() -> None:
    returns = [g.get("data-state") for g in states(svg_of(steps()))
               if any("kd-eq-return" in (p.get("class") or "") for p in g.iter(f"{SVG}path"))]
    assert returns == ["3"]


# ---- (3) stored states for the stepper ------------------------------------------------------------------


def test_one_stored_state_per_event_and_the_empty_step() -> None:
    found = states(svg_of(steps()))
    assert len(found) == len(EVENTS) + 1
    assert [g.get("data-state") for g in found] == [str(k) for k in range(len(EVENTS) + 1)]
    assert [g.get("data-kit-at") for g in found] == [g.get("data-state") for g in found]
    assert found[0].get("data-region") == "" and found[0].get("data-pass") == "0"
    for g, e in zip(found[1:], EVENTS):
        assert (g.get("data-region"), g.get("data-pass"), g.get("data-text")) == (e["region"], str(e["pass"]),
                                                                                e["text"])


def test_the_drawing_works_in_a_stepper_page() -> None:
    svg = svg_of(steps())
    items = "".join(f"<li>Step {k}</li>" for k in range(len(EVENTS) + 1))
    page = (f'<div data-kit="stepper" data-kit-dim>{svg}<ol data-kit-steps>{items}</ol>'
            '<div class="kit-ctl"><button type="button" data-kit-back>Back</button>'
            '<button type="button" data-kit-next>Next</button></div>'
            '<p data-kit-readout aria-live="polite">Predict, then press Next.</p></div>')
    assert kit.stepper_problems(page) == []


# ---- (4) accessible; the table; (5) same bytes --------------------------------------------------------


def test_the_svg_is_accessible_drawn_and_fits_a_phone() -> None:
    svg = svg_of(steps())
    root = _assert_accessible(svg, "One time step")
    assert root.get("class") == "kd kd-event-queue"
    width, height = (float(v) for v in root.get("viewBox").split()[2:])
    assert width <= 480
    boxes = [r for r in root.iter(f"{SVG}rect") if r.get("class") == "kd-eq-box"]
    assert [r.get("data-region") for r in boxes] == ["active", "nba", "end"]
    rects = [r for r in root.iter(f"{SVG}rect")]
    for r in rects:
        x, y, w, h = (float(r.get(a)) for a in ("x", "y", "width", "height"))
        assert 0 <= x and x + w <= width and 0 <= y and y + h <= height
    chips = [r for r in rects if r.get("class") == "kd-eq-event"]
    assert len(chips) == len(EVENTS)
    for i, a in enumerate(chips):
        for b in chips[i + 1:]:
            ax, ay, aw, ah = (float(a.get(k)) for k in ("x", "y", "width", "height"))
            bx, by, bw, bh = (float(b.get(k)) for k in ("x", "y", "width", "height"))
            assert ax + aw <= bx or bx + bw <= ax or ay + ah <= by or by + bh <= ay


def test_the_html_table_holds_every_event_with_its_time_and_log_line() -> None:
    table = kd.event_queue_html(kd.load_event_queue(steps(), FIXTURE_LOG), "eq", "One time step")
    assert table.startswith('<table class="kd-table kd-eq-table" id="eq-table"><caption>One time step</caption>')
    rows = re.findall(r'<tr data-state="(\d+)" data-region="(\w+)" data-pass="(\d+)" data-text="([^"]*)">(.*?)</tr>',
                      table)
    assert [(r[1], int(r[2])) for r in rows] == [(e["region"], e["pass"]) for e in EVENTS]
    assert all(r[4].count("<td>10 ns</td>") == 1 for r in rows)
    assert "<td>10 ns end of step: q=1 y=0</td>" in rows[5][4]
    assert "<td>NBA region</td>" in rows[1][4]


def test_same_input_gives_the_same_bytes(tmp_path) -> None:
    (tmp_path / "s.toml").write_text(toml_of(steps()), encoding="utf-8")
    (tmp_path / "run.log").write_text(FIXTURE_LOG, encoding="utf-8")
    argv = ["event-queue", "--steps", str(tmp_path / "s.toml"), "--log", str(tmp_path / "run.log"),
            "--id", "eq", "--label", "One time step"]
    for fmt, name in (("svg", "a"), ("html", "b")):
        assert kd.main([*argv, "--format", fmt, "-o", str(tmp_path / f"{name}1")]) == 0
        assert kd.main([*argv, "--format", fmt, "-o", str(tmp_path / f"{name}2")]) == 0
        assert (tmp_path / f"{name}1").read_bytes() == (tmp_path / f"{name}2").read_bytes()
    assert (tmp_path / "a1").read_text(encoding="utf-8") == svg_of(steps())


def test_the_command_line_refuses_a_mismatch_with_exit_2_and_the_reason(tmp_path, capsys) -> None:
    (tmp_path / "s.toml").write_text(toml_of(with_event(1, text="q updates to q=0")), encoding="utf-8")
    (tmp_path / "run.log").write_text(FIXTURE_LOG, encoding="utf-8")
    assert kd.main(["event-queue", "--steps", str(tmp_path / "s.toml"), "--log", str(tmp_path / "run.log"),
                    "--id", "eq", "--label", "x"]) == 2
    assert "event 2" in capsys.readouterr().err


# ---- (6) the committed example -----------------------------------------------------------------------------


def test_the_example_is_listed_and_regenerates_byte_for_byte() -> None:
    listed = {target.name: argv for target, argv in kd.pictures(EXAMPLE)}
    for name in ("delta-event-queue.svg", "delta-event-queue.html"):
        assert listed[name][:5] == ["event-queue", "--steps", "delta_steps.toml", "--log", "delta.log"]
    assert kd.run_folder(EXAMPLE, check=True) == 0


def test_the_examples_log_is_the_recorded_runs_own_output() -> None:
    record = json.loads((EXAMPLE / "run-record.json").read_text(encoding="utf-8"))
    step = next(s for s in record["steps"] if s["command"].startswith("vvp ") and "delta.log" in s["command"])
    log = (EXAMPLE / "delta.log").read_text(encoding="utf-8")
    assert log.splitlines() == step["output"]
    eq = kd.load_event_queue(tomllib.loads((EXAMPLE / "delta_steps.toml").read_text(encoding="utf-8")), log)
    assert eq.time == "10 ns"
    assert eq.lines == ["10 ns block runs: q=0", "10 ns q changed: q=1", "10 ns y changed: y=0",
                        "10 ns end of step: q=1 y=0"]


# ---- Crown jewel: the regions are a registry --------------------------------------------------------------


def test_a_new_region_needs_no_change_to_the_drawer(monkeypatch) -> None:
    """The inactive region (#0 delays), registered from here, is drawn as a fourth box and ordered."""
    monkeypatch.setitem(kd.EQ_REGIONS, "inactive", kd.Region("Inactive", 1))
    monkeypatch.setitem(kd.EQ_REGIONS, "nba", kd.Region("NBA", 2))
    monkeypatch.setitem(kd.EQ_REGIONS, "end", kd.Region("End of step", 3, last=True))
    events = [EVENTS[0], {"region": "inactive", "pass": 1, "text": "a zero-delay wait ends"}, *EVENTS[1:]]
    root = ET.fromstring(svg_of(steps(events)))
    boxes = [r.get("data-region") for r in root.iter(f"{SVG}rect") if r.get("class") == "kd-eq-box"]
    assert boxes == ["active", "inactive", "nba", "end"]
    assert len(states(svg_of(steps(events)))) == len(events) + 1
    wrong = [EVENTS[0], EVENTS[1], {"region": "inactive", "pass": 1, "text": "a zero-delay wait ends"}, *EVENTS[2:]]
    assert "inactive comes before nba within a pass" in refused(steps(wrong))


def test_a_log_line_with_trailing_space_is_still_found() -> None:
    """The log's lines are compared without trailing spaces, so a steps file's are too."""
    eq = kd.load_event_queue(with_event(0, log="10 ns block runs: q=0  "), FIXTURE_LOG)
    assert eq.events[0].line == 0
