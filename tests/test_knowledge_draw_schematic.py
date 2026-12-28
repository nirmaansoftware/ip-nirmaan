"""Small electrical circuits drawn and solved by ``scripts/knowledge_draw.py schematic``
(docs/knowledge-blueprints/electricity-for-chips.md, "Gaps and planned drawers"; council record
2026-12-07, C10).

* Known vectors, worked out by hand here: a divider, a parallel pair, a series chain, the central
  pictures of ec-01 and ec-02 and the 840 ohm wire; C = kappa x 8.85e-12 x area / gap.
* Every solution, checked against physics rather than the solver: Kirchhoff's current law at every
  drawn node, Kirchhoff's voltage law across every part, and the power the sources give equal to
  the power the resistors take, all exactly in fractions.
* Refusals: a floating node, a loop of sources, 13 nodes, a part off its row or column, and more.
* The registry: a test adds a kind (solved, and drawn only) without editing the core.
* Both formats, byte-for-byte determinism, ``folder --check``, and every committed drawing under
  knowledge-src unchanged.
* ``--phone``: no two label boxes meet (worked out from the SVG's own geometry), the text is at least
  12 px when the picture is 315 px wide (a lesson on a 390 px phone), a crowded layout is refused, and
  without the option every drawing keeps the bytes it had before it. ``--answer`` marks exactly the
  named parts' readings, in the picture and in the table.
"""

from __future__ import annotations

import hashlib
import json
import re
import xml.etree.ElementTree as ET
from fractions import Fraction as F
from pathlib import Path

import pytest

from test_knowledge_draw import _assert_accessible
from test_knowledge_kit_gates import kd

ROOT = Path(__file__).resolve().parents[1]
EXAMPLE = ROOT / "knowledge-src" / "_example"
SVG = "{http://www.w3.org/2000/svg}"


def node(name: str, x: int, y: int) -> str:
    return f'{{name = "{name}", x = {x}, y = {y}}}'


def part(kind: str, a: str, b: str, label: str = "", **keys: object) -> str:
    extra = "".join(f", {k} = {json.dumps(v) if isinstance(v, (str, bool)) else v}" for k, v in keys.items())
    return f'{{kind = "{kind}", a = "{a}", b = "{b}"' + (f', label = "{label}"' if label else "") + extra + "}"


def spec(nodes: list[str], parts: list[str], extra: str = "") -> str:
    return f"{extra}\nnode = [{', '.join(nodes)}]\npart = [{', '.join(parts)}]\n"


def solve(text: str) -> tuple[object, list[object]]:
    sch = kd.schematic_from_toml(text)
    return sch, kd.solve_schematic(sch)


def amps(sch, sol) -> dict[str, F]:
    """Each labelled part's current, conventional, from its a end to its b end through the part."""
    return {p["label"]: i for p, i in zip(sch.parts, sol.amps) if p.get("label")}


# 1.0 V across 1 kOhm over 3 kOhm (ec-02's central picture): the middle node is at 0.75 V.
DIVIDER = spec(
    [node("top", 0, 0), node("t1", 1, 0), node("mid", 1, 1), node("b1", 1, 2), node("gnd", 0, 2)],
    [part("source", "top", "gnd", "V1", value=1.0), part("wire", "top", "t1"),
     part("resistor", "t1", "mid", "R1", value=1000), part("resistor", "mid", "b1", "R2", value=3000),
     part("wire", "b1", "gnd")],
    'show = ["voltages", "currents", "powers"]')

# The same two resistors side by side on 1.0 V: 750 ohm, 1.33 mA in all.
PARALLEL = spec(
    [node("a0", 0, 0), node("a1", 1, 0), node("a2", 2, 0), node("gnd", 0, 1), node("g1", 1, 1), node("g2", 2, 1)],
    [part("source", "a0", "gnd", "V1", value=1.0), part("wire", "a0", "a1"), part("wire", "a1", "a2"),
     part("resistor", "a1", "g1", "R1", value=1000), part("resistor", "a2", "g2", "R2", value=3000),
     part("wire", "g1", "gnd"), part("wire", "g2", "g1")],
    'show = ["currents"]')

# 6 V across 1, 2 and 3 kOhm in a row: 1 mA, and the nodes at 6, 5 and 3 V.
CHAIN = spec(
    [node("p", 0, 0), node("n1", 1, 0), node("n2", 2, 0), node("n3", 2, 1), node("gnd", 0, 1)],
    [part("source", "p", "gnd", "V1", value=6), part("resistor", "p", "n1", "R1", value=1000),
     part("resistor", "n1", "n2", "R2", value=2000), part("resistor", "n2", "n3", "R3", value=3000),
     part("wire", "n3", "gnd")])

# ec-01's central picture: 1.5 V, a switch and 500 ohm, a meter before the resistor, one after it
# and one on the return wire; the second state opens the switch.
EC01 = spec(
    [node("p", 0, 0), node("s", 1, 0), node("a", 2, 0), node("q", 3, 0), node("c", 3, 2), node("e", 2, 2),
     node("gnd", 0, 2)],
    [part("source", "p", "gnd", "V1", value=1.5), part("switch", "p", "s", "S1", closed=True),
     part("ammeter", "s", "a", "A1"), part("resistor", "a", "q", "R1", value=500),
     part("ammeter", "q", "c", "A2"), part("ammeter", "c", "e", "A3"), part("wire", "e", "gnd")],
    'show = ["voltages", "currents"]') + \
    '[[state]]\nname = "Switch closed"\n[[state]]\nname = "Switch open"\nset = { S1 = { closed = false } }\n'

# 1.0 V across one 840 ohm copper wire (ec-02's worked example), drawn as a resistor.
WIRE = spec(
    [node("p", 0, 0), node("q", 1, 0), node("gnd", 0, 1), node("r", 1, 1)],
    [part("source", "p", "gnd", "V1", value=1.0), part("wire", "p", "q"),
     part("resistor", "q", "r", "Rw", value=840), part("wire", "r", "gnd")])


def capacitor(**keys: object) -> str:
    """A capacitor charged from 1.0 V through a closed switch."""
    return spec(
        [node("p", 0, 0), node("q", 1, 0), node("gnd", 0, 1), node("r", 1, 1)],
        [part("source", "p", "gnd", "V1", value=1.0), part("switch", "p", "q", "S1", closed=True),
         part("capacitor", "q", "r", "C1", **keys), part("wire", "r", "gnd")],
        'show = ["voltages", "charges"]')


# --- known vectors ----------------------------------------------------------------------------------

def test_the_divider_puts_three_quarters_of_the_supply_on_the_middle_node() -> None:
    sch, (sol,) = solve(DIVIDER)
    assert sol.volts == {"top": 1, "t1": 1, "mid": F(3, 4), "b1": 0, "gnd": 0}
    i = amps(sch, sol)
    assert i["R1"] == i["R2"] == F(1, 4000) and i["V1"] == -F(1, 4000)
    assert sol.volts["top"] - sol.volts["mid"] == F(1, 4), "1 kOhm on top takes a quarter of the volt"


def test_the_parallel_pair_draws_one_volt_through_750_ohm() -> None:
    sch, (sol,) = solve(PARALLEL)
    i = amps(sch, sol)
    assert i["R1"] == F(1, 1000) and i["R2"] == F(1, 3000)
    assert -i["V1"] == F(1, 750) and kd.si(-i["V1"], "A") == "1.33 mA"
    assert 1 / (-i["V1"]) == 750


def test_the_series_chain_shares_one_current() -> None:
    sch, (sol,) = solve(CHAIN)
    assert set(amps(sch, sol).values()) == {F(1, 1000), -F(1, 1000)}
    assert [sol.volts[n] for n in ("p", "n1", "n2", "n3")] == [6, 5, 3, 0]


def test_ec01_every_meter_reads_3_mA_then_0_with_the_switch_open() -> None:
    sch, (closed, opened) = solve(EC01)
    assert [amps(sch, closed)[m] for m in ("A1", "A2", "A3")] == [F(3, 1000)] * 3
    assert [amps(sch, opened)[m] for m in ("A1", "A2", "A3")] == [0, 0, 0]
    assert closed.volts["a"] == F(3, 2) and opened.volts["a"] == 0 and opened.volts["p"] == F(3, 2)
    svg = kd.schematic_svg(sch, "ec01", "x")
    first, second = svg.split('id="ec01-s1"')
    assert first.count(">A1 3 mA<") == 1 and second.count(">A1 0 A<") == 1
    assert ">A2 3 mA<" in first and ">A3 3 mA<" in first


def test_ec02_series_and_parallel_examples() -> None:
    sch, (sol,) = solve(DIVIDER)
    i = amps(sch, sol)
    assert sol.volts["t1"] - sol.volts["mid"] == F(1, 4) and sol.volts["mid"] - sol.volts["b1"] == F(3, 4)
    assert 1 / i["R1"] == 4000 and kd.si(i["R1"], "A") == "250 µA"
    svg = kd.schematic_svg(sch, "d", "x")
    assert ">750 mV<" in svg and ">I = 250 µA<" in svg
    sch, (sol,) = solve(PARALLEL)
    assert ">I = 1.33 mA<" in kd.schematic_svg(sch, "p", "x")


def test_the_840_ohm_wire() -> None:
    rho, length, area = F("1.68e-8"), F("1e-3"), F("0.1e-6") * F("0.2e-6")
    assert rho * length / area == 840
    sch, (sol,) = solve(WIRE)
    assert amps(sch, sol)["Rw"] == F(1, 840)
    svg = kd.schematic_svg(sch, "w", "x")
    assert ">Rw 840 Ω<" in svg


def test_kappa_area_and_gap_give_the_capacitance() -> None:
    sch, (sol,) = solve(capacitor(kappa=1, area=1e-6, gap=1e-6))
    c = kd.capacitance(sch.parts[2])
    assert c == F("8.85e-12") and kd.si(c, "F") == "8.85 pF"
    assert sol.coulombs[2] == F("8.85e-12")
    half = kd.capacitance(kd.schematic_from_toml(capacitor(kappa=1, area=1e-6, gap=0.5e-6)).parts[2])
    assert half == 2 * c and kd.si(half, "F") == "17.7 pF"


def test_a_capacitor_holds_q_equals_cv() -> None:
    sch, (sol,) = solve(capacitor(value=2e-15))
    assert sol.coulombs[2] == F("2e-15") and sol.volts["q"] == 1 and sol.amps[2] == 0
    svg = kd.schematic_svg(sch, "c", "x")
    assert ">C1 2 fF<" in svg and ">Q = 2 fC<" in svg
    # Disconnected after charging, it keeps its stored voltage: a source at 1.0 V.
    text = capacitor(value=2e-15, stored=1.0) + '[[state]]\nset = { S1 = { closed = false } }\n'
    sch, (sol,) = solve(text)
    assert sol.volts["q"] == 1 and sol.coulombs[2] == F("2e-15")


def test_a_charged_capacitor_empties_through_a_resistor_at_v_over_r() -> None:
    text = spec([node("q", 0, 0), node("gnd", 0, 1), node("r", 1, 0), node("g1", 1, 1)],
                [part("capacitor", "q", "gnd", "C1", value=50e-15, stored=1.0), part("wire", "q", "r"),
                 part("resistor", "r", "g1", "R1", value=2000), part("wire", "g1", "gnd")],
                'show = ["currents", "powers", "charges"]')
    sch, (sol,) = solve(text)
    assert amps(sch, sol)["R1"] == F(1, 2000) and amps(sch, sol)["C1"] == -F(1, 2000)
    assert sol.coulombs[0] == F("50e-15")


# --- physics on every solution ----------------------------------------------------------------------

SOLVED = {"divider": DIVIDER, "parallel": PARALLEL, "chain": CHAIN, "ec01": EC01, "wire": WIRE,
          "capacitor": capacitor(value=2e-15)}


@pytest.mark.parametrize("name", sorted(SOLVED))
def test_kirchhoff_current_law_holds_at_every_node(name: str) -> None:
    sch, solutions = solve(SOLVED[name])
    for sol in solutions:
        for n, _, _ in sch.nodes:
            leaving = sum((i for p, i in zip(sch.parts, sol.amps) if p["a"] == n), F(0)) - \
                sum((i for p, i in zip(sch.parts, sol.amps) if p["b"] == n), F(0))
            assert leaving == 0, (name, n)


@pytest.mark.parametrize("name", sorted(SOLVED))
def test_every_part_obeys_its_own_law(name: str) -> None:
    sch, solutions = solve(SOLVED[name])
    for k, sol in enumerate(solutions):
        for p, i in zip(sch.state_parts(k), sol.amps):
            v = sol.volts[p["a"]] - sol.volts[p["b"]]
            if p["kind"] == "resistor":
                assert v == i * p["value"]
            elif p["kind"] == "source":
                assert v == p["value"]
            elif p["kind"] in ("wire", "ammeter") or p["kind"] == "switch" and p["closed"]:
                assert v == 0
            else:
                assert i == 0


@pytest.mark.parametrize("name", sorted(SOLVED))
def test_the_sources_give_the_power_the_resistors_take(name: str) -> None:
    sch, solutions = solve(SOLVED[name])
    for sol in solutions:
        def power(kind: str) -> F:
            return sum(((sol.volts[p["a"]] - sol.volts[p["b"]]) * i
                        for p, i in zip(sch.parts, sol.amps) if p["kind"] == kind), F(0))
        assert -power("source") == power("resistor")
    sch, (sol,) = solve(DIVIDER)
    svg = kd.schematic_svg(sch, "d", "x")
    assert ">gives 250 µW<" in svg and ">P = 188 µW<" in svg and ">P = 62.5 µW<" in svg


# --- SI text ----------------------------------------------------------------------------------------

@pytest.mark.parametrize("value, unit, text", [
    (F(0), "V", "0 V"), (F(3, 2), "V", "1.5 V"), (F(3, 4), "V", "750 mV"), (F(840), "Ω", "840 Ω"),
    (F(1680), "Ω", "1.68 kΩ"), (F(1, 750), "A", "1.33 mA"), (F(2, 3), "V", "667 mV"),
    (F("9.995"), "V", "10 V"), (F("999.5"), "Ω", "1 kΩ"), (F("-0.0025"), "A", "-2.5 mA"),
    (F("1.6e-19"), "C", "0.16 aC"), (F(10) ** 13, "Ω", "10 TΩ"), (F("0.0001"), "s", "100 µs"),
])
def test_values_are_si_to_three_significant_figures(value: F, unit: str, text: str) -> None:
    assert kd.si(value, unit) == text


# --- refusals ---------------------------------------------------------------------------------------

def refuse(text: str, says: str) -> None:
    with pytest.raises(ValueError, match=says):
        kd.solve_schematic(kd.schematic_from_toml(text))


def test_a_floating_node_is_refused() -> None:
    refuse(spec([node("p", 0, 0), node("q", 1, 0), node("gnd", 0, 1)],
                [part("source", "p", "gnd", "V1", value=1), part("switch", "p", "q", "S1", closed=False)]),
           "node q is floating")
    # An empty capacitor behind an open switch floats too; give it a stored voltage.
    refuse(capacitor(value=1e-15) + '[[state]]\nset = { S1 = { closed = false } }\n', "node q is floating")


def test_a_loop_of_sources_is_refused() -> None:
    two = spec([node("p", 0, 0), node("q", 1, 0), node("gnd", 0, 1), node("g1", 1, 1)],
               [part("source", "p", "gnd", "V1", value=1), part("wire", "p", "q"),
                part("source", "q", "g1", "V2", value=1), part("wire", "g1", "gnd")])
    refuse(two, "a loop of sources")
    shorted = spec([node("p", 0, 0), node("gnd", 0, 1), node("q", 1, 0), node("g1", 1, 1)],
                   [part("source", "p", "gnd", "V1", value=1), part("wire", "p", "q"),
                    part("ammeter", "q", "g1", "A1"), part("wire", "g1", "gnd")])
    refuse(shorted, "a loop of sources")


def test_more_than_12_nodes_are_refused() -> None:
    nodes = [node("gnd", 0, 0)] + [node(f"n{k}", k, 0) for k in range(1, 13)]
    parts = [part("resistor", f"n{k}" if k > 1 else "gnd", f"n{k + 1}" if k < 12 else "n12", f"R{k}", value=1)
             for k in range(1, 12)]
    refuse(spec(nodes, parts), "at most 12 nodes")


def test_a_part_off_its_row_or_column_is_refused_but_a_wire_may_bend_once() -> None:
    refuse(spec([node("p", 0, 0), node("gnd", 1, 1)], [part("resistor", "p", "gnd", "R1", value=1)]),
           "R1 joins p and gnd, which are not on one row or column")
    sch, _ = solve(spec([node("p", 0, 0), node("q", 1, 1), node("gnd", 0, 1)],
                        [part("source", "p", "gnd", "V1", value=1), part("wire", "p", "q"),
                         part("resistor", "q", "gnd", "R1", value=1)]))
    svg = kd.schematic_svg(sch, "b", "x")
    assert re.search(r'<path class="kd-wire" d="M\S+ \S+L\S+ \S+L\S+ \S+"/>', svg)


@pytest.mark.parametrize("text, says", [
    (spec([node("p", 0, 0), node("m", 0, 1), node("gnd", 0, 2)], [part("resistor", "p", "gnd", "R1", value=1)]),
     "R1 passes over node m"),
    (spec([node("p", 0, 0), node("gnd", 0, 1)], [part("diode", "p", "gnd", "D1")]), "unknown kind 'diode'"),
    (spec([node("p", 0, 0), node("gnd", 0, 1)], [part("resistor", "p", "gnd", "R1", value=0)]),
     "R1: value must be above 0"),
    (spec([node("p", 0, 0), node("gnd", 0, 1)], [part("resistor", "p", "gnd", "R1", value=1, colour="red")]),
     "R1: unknown key colour"),
    (spec([node("p", 0, 0), node("gnd", 0, 1)],
          [part("capacitor", "p", "gnd", "C1", value=1e-15, kappa=1, area=1, gap=1)]),
     "C1: give value, or kappa, area and gap"),
    (spec([node("p", 0, 0), node("q", 0, 1)], [part("resistor", "p", "q", "R1", value=1)]), "a node named gnd"),
    (spec([node("p", 0, 0), node("p", 0, 1), node("gnd", 0, 2)], []), "two nodes named p"),
    (spec([node("p", 0, 0), node("gnd", 0, 0)], []), "share the place"),
    (spec([node("p", 0, 0), node("gnd", 0, 1)], [part("resistor", "p", "gnd", "R1", value=1)])
     + '[[state]]\nset = { R2 = { value = 1 } }\n', "state 0 sets R2, which is not a part"),
    (spec([node("p", 0, 0), node("gnd", 0, 1)], [part("resistor", "p", "gnd", "R1", value=1)])
     + '[[state]]\nset = { R1 = { a = "gnd" } }\n', "state 0: R1's a cannot change"),
    (spec([node("p", 0, 0), node("gnd", 0, 1)], [part("resistor", "p", "gnd", "R1", value=1)], 'show = ["heat"]'),
     "show"),
])
def test_bad_schematics_are_refused(text: str, says: str) -> None:
    refuse(text, says)


def test_the_command_line_reports_a_refusal(tmp_path: Path, capsys) -> None:
    (tmp_path / "bad.toml").write_text(spec([node("p", 0, 0), node("gnd", 1, 1)],
                                            [part("resistor", "p", "gnd", "R1", value=1)]), encoding="utf-8")
    assert kd.main(["schematic", "--schematic", str(tmp_path / "bad.toml"), "--id", "s", "--label", "x"]) == 2
    assert "not on one row or column" in capsys.readouterr().err


# --- the registry: a new kind needs no change to the core -------------------------------------------

def _lamp(seg, p) -> str:
    return seg.leads(12) + seg.circle(12) + seg.path((-8, -8), (8, 8)) + seg.path((-8, 8), (8, -8))


def test_a_new_solved_kind_needs_no_core_change(monkeypatch) -> None:
    lamp = kd.PartKind(_lamp, stamp=lambda p: ("resistance", kd.positive(p, "value")), keys={"value"},
                       text=lambda p: kd.si(kd.positive(p, "value"), "Ω"))
    monkeypatch.setitem(kd.PART_KINDS, "lamp", lamp)
    text = spec([node("p", 0, 0), node("gnd", 0, 1), node("q", 1, 0), node("g1", 1, 1)],
                [part("source", "p", "gnd", "V1", value=1.2), part("wire", "p", "q"),
                 part("lamp", "q", "g1", "L1", value=4), part("wire", "g1", "gnd")], 'show = ["currents", "powers"]')
    sch, (sol,) = solve(text)
    assert amps(sch, sol)["L1"] == F(3, 10)
    svg = kd.schematic_svg(sch, "lamp", "x")
    assert 'data-kind="lamp"' in svg and ">L1 4 Ω<" in svg and ">I = 300 mA<" in svg and ">P = 360 mW<" in svg


def test_a_kind_without_a_stamp_draws_only_with_solve_false(monkeypatch) -> None:
    monkeypatch.setitem(kd.PART_KINDS, "diode", kd.PartKind(_lamp))
    text = spec([node("p", 0, 0), node("gnd", 0, 1)], [part("diode", "p", "gnd", "D1")])
    refuse(text, "diode is drawn only: give solve = false")
    sch = kd.schematic_from_toml("solve = false\n" + text)
    assert kd.solve_schematic(sch) == []
    svg = kd.schematic_svg(sch, "dd", "x")
    assert 'data-kind="diode"' in svg and ">D1<" in svg
    assert "<td>D1" in kd.schematic_html(sch, "dd", "x") or ">D1" in kd.schematic_html(sch, "dd", "x")
    with pytest.raises(ValueError, match="show needs solve"):
        kd.schematic_from_toml('solve = false\nshow = ["currents"]\n' + text)


# --- drawings ---------------------------------------------------------------------------------------

def draw(text: str, fmt: str, tmp_path: Path, ident: str = "sch") -> str:
    (tmp_path / "c.toml").write_text(text, encoding="utf-8")
    return kd.render(kd.parse(["schematic", "--schematic", "c.toml", "--id", ident, "--label", "A circuit",
                               "--format", fmt]), base=tmp_path)


@pytest.mark.parametrize("name", sorted(SOLVED))
def test_the_svg_is_accessible_and_has_one_group_per_state(name: str, tmp_path: Path) -> None:
    svg = draw(SOLVED[name], "svg", tmp_path)
    root = _assert_accessible(svg, "A circuit")
    assert root.get("class") == "kd kd-schematic"
    groups = [g for g in root.iter(f"{SVG}g") if "kd-sch-state" in (g.get("class") or "")]
    states = len(kd.schematic_from_toml(SOLVED[name]).states)
    assert [g.get("id") for g in groups] == [f"sch-s{n}" for n in range(states)]
    assert all(c.startswith("kd") for e in root.iter() for c in (e.get("class") or "kd").split())
    assert draw(SOLVED[name], "svg", tmp_path) == svg


def test_each_part_is_drawn_between_its_two_nodes(tmp_path: Path) -> None:
    sch = kd.schematic_from_toml(EC01)
    root = ET.fromstring(draw(EC01, "svg", tmp_path))
    where = {n: (kd.SCH_LEFT + x * kd.SCH_GRID, kd.SCH_TOP + kd.SCH_CAPTION + y * kd.SCH_GRID) for n, x, y in sch.nodes}
    first = next(g for g in root.iter(f"{SVG}g") if g.get("id") == "sch-s0")
    for g in first.iter(f"{SVG}g"):
        if g.get("data-part") is None:
            continue
        ends = set()
        for path in g.iter(f"{SVG}path"):
            if "kd-wire" in path.get("class"):
                nums = [float(v) for v in re.findall(r"-?\d+(?:\.\d+)?", path.get("d"))]
                ends |= {tuple(nums[:2]), tuple(nums[-2:])}
        assert {where[g.get("data-a")], where[g.get("data-b")]} <= ends, g.get("data-part")


def test_the_switch_is_drawn_open_or_closed(tmp_path: Path) -> None:
    svg = draw(EC01, "svg", tmp_path)
    assert svg.count('data-closed="true"') == 1 and svg.count('data-closed="false"') == 1
    assert ">S1 closed<" in svg and ">S1 open<" in svg


def test_currents_are_arrows_in_their_conventional_direction(tmp_path: Path) -> None:
    root = ET.fromstring(draw(DIVIDER, "svg", tmp_path))
    arrows = {g.get("data-part"): g.find(f"{SVG}g[@class='kd-sch-i']") for g in root.iter(f"{SVG}g")
              if g.get("data-part")}
    # R1 runs top (y 0) to mid (y 1): current flows down, so the head is below the tail.
    tail = [float(v) for v in re.findall(r"-?\d+(?:\.\d+)?", arrows["R1"].find(f"{SVG}path").get("d"))]
    head = [float(v) for v in re.findall(r"-?\d+(?:\.\d+)?", arrows["R1"].find(f"{SVG}polygon").get("points"))]
    assert head[1] > tail[1]
    # Inside V1 (top is +), conventional current flows up from gnd to top.
    tail = [float(v) for v in re.findall(r"-?\d+(?:\.\d+)?", arrows["V1"].find(f"{SVG}path").get("d"))]
    head = [float(v) for v in re.findall(r"-?\d+(?:\.\d+)?", arrows["V1"].find(f"{SVG}polygon").get("points"))]
    assert head[1] < tail[1]


def test_the_html_table_holds_the_same_values(tmp_path: Path) -> None:
    table = draw(EC01, "html", tmp_path)
    assert table.startswith('<table class="kd-table kd-sch-table" id="sch-table"><caption>A circuit</caption>')
    rows = re.findall(r'<tr data-state="(\d)" data-item="([^"]+)">(.*?)</tr>', table)
    cells = {(s, item): re.findall(r"<t[dh][^>]*>(.*?)</t[dh]>", body) for s, item, body in rows}
    assert cells[("0", "A1")] == ["Switch closed", "A1, ammeter", "3 mA", ""]
    assert cells[("1", "A1")] == ["Switch open", "A1, ammeter", "0 A", ""]
    assert cells[("0", "R1")] == ["Switch closed", "R1, resistor", "500 Ω", "3 mA, a to q"]
    assert cells[("0", "S1")][2] == "closed" and cells[("1", "S1")][2] == "open"
    assert cells[("0", "node p")] == ["Switch closed", "node p", "1.5 V", ""]
    assert ("0", "node gnd") not in cells and not any(item.startswith("wire") for _, item in cells)
    svg = draw(EC01, "svg", tmp_path)
    for (s, item), row in cells.items():
        for value in row[2:]:
            assert not value or value.split(",")[0] in svg, (item, value)


def test_folder_check_regenerates_a_schematic_and_catches_a_change(tmp_path: Path, capsys) -> None:
    (tmp_path / "loop.toml").write_text(EC01, encoding="utf-8")
    pictures = [("loop.svg", ["schematic", "--schematic", "loop.toml", "--id", "lp", "--label", "A loop"]),
                ("loop.html", ["schematic", "--schematic", "loop.toml", "--id", "lp", "--format", "html",
                               "--label", "A loop"])]
    (tmp_path / "run.toml").write_text("".join(
        f"[[picture]]\nout = {json.dumps(out)}\nargv = {json.dumps(argv)}\n" for out, argv in pictures),
        encoding="utf-8")
    assert kd.run_folder(tmp_path, check=False) == 0
    assert kd.main(["folder", str(tmp_path), "--check"]) == 0
    (tmp_path / "loop.toml").write_text(EC01.replace("value = 500", "value = 750"), encoding="utf-8")
    assert kd.main(["folder", str(tmp_path), "--check"]) == 1
    assert "differs: loop.svg" in capsys.readouterr().out


def test_the_committed_example_is_ec01s_loop() -> None:
    sch = kd.schematic_from_toml((EXAMPLE / "loop.toml").read_text(encoding="utf-8"))
    closed, opened = kd.solve_schematic(sch)
    assert [amps(sch, closed)[m] for m in ("A1", "A2", "A3")] == [F(3, 1000)] * 3
    assert [amps(sch, opened)[m] for m in ("A1", "A2", "A3")] == [0, 0, 0]
    assert (EXAMPLE / "loop-schematic.svg").read_text(encoding="utf-8") == kd.schematic_svg(
        sch, "ec01-loop", next(p for p in kd.pictures(EXAMPLE) if p[0].name == "loop-schematic.svg")[1][-1])


@pytest.mark.parametrize("folder", sorted(p.parent.name for p in (ROOT / "knowledge-src").glob("*/run.toml")))
def test_every_committed_drawing_is_unchanged(folder: str) -> None:
    assert kd.run_folder(ROOT / "knowledge-src" / folder, check=True) == 0


# --- the phone layout and --answer ------------------------------------------------------------------

# The divider with its resistors two grid units from the source, room for their labels on a phone.
SPREAD = DIVIDER.replace('"t1", x = 1', '"t1", x = 2').replace('"mid", x = 1', '"mid", x = 2').replace(
    '"b1", x = 1', '"b1", x = 2')
PHONE = {"ec01": EC01, "spread": SPREAD, "chain": CHAIN, "wire": WIRE, "capacitor": capacitor(value=2e-15)}


def test_without_the_new_options_every_drawing_keeps_its_bytes() -> None:
    """sha256 of the svg then the html of each test circuit, as drawn by the drawer on main before
    ``--phone`` and ``--answer`` existed."""
    before = {
        "capacitor": "a1e5e6d6cf9a7a65f279a88c64ca72530448c16c8e5c7233bf5aae2c5fdf140a",
        "chain": "b90e1edd2fbef075eb5b0271d27128b8051bc33d360ff0e12ee9d04548e0d1a4",
        "divider": "5ac2ccee104089d4099c80b4971a66df8d9466817ebc1edc3fd3317ee658eb54",
        "ec01": "b8fd76a6441b8547bfbe20041a5066abb2be692416c02ce63dbd259cec065278",
        "parallel": "c4172b4c5051756f986932ca852faa76b11f9ffa1c0a48a40fbf0363f81c02b4",
        "wire": "706cf30c1fedd8b8966d16e0fd9edf0e695bfe0734ad060b3fdd432de5d89db7",
    }
    for name, want in before.items():
        sch = kd.schematic_from_toml(SOLVED[name])
        drawn = kd.schematic_svg(sch, "s", "A circuit") + kd.schematic_html(sch, "s", "A circuit")
        assert hashlib.sha256(drawn.encode()).hexdigest() == want, name


def phone(text: str, tmp_path: Path, *extra: str, fmt: str = "svg") -> str:
    (tmp_path / "c.toml").write_text(text, encoding="utf-8")
    argv = ["schematic", "--schematic", "c.toml", "--id", "ph", "--label", "A circuit", "--format", fmt]
    return kd.render(kd.parse(argv + (["--phone"] if fmt == "svg" else []) + list(extra)), base=tmp_path)


def label_boxes(svg: str) -> dict[str, list[tuple[str, tuple[float, float, float, float]]]]:
    """Each state's labels with their boxes, from the SVG alone: x, y, text-anchor and font-size of
    every text but a meter's letter."""
    root = ET.fromstring(svg)
    out = {}
    for g in root.iter(f"{SVG}g"):
        if "kd-sch-state" not in (g.get("class") or ""):
            continue
        out[g.get("id")] = [(t.text, kd._text_box(float(t.get("x")), float(t.get("y")), t.get("text-anchor"),
                                                   t.text, float(t.get("font-size"))))
                            for t in g.iter(f"{SVG}text") if t.get("class") != "kd-sch-m"]
    return out


@pytest.mark.parametrize("name", sorted(PHONE))
def test_in_the_phone_layout_no_two_labels_meet(name: str, tmp_path: Path) -> None:
    svg = phone(PHONE[name], tmp_path)
    states = label_boxes(svg)
    assert len(states) == len(kd.schematic_from_toml(PHONE[name]).states)
    for labels in states.values():
        assert labels
        for j, (text, box) in enumerate(labels):
            for other, b in labels[:j]:
                assert not (box[0] < b[2] and b[0] < box[2] and box[1] < b[3] and b[1] < box[3]), (text, other)
    _assert_accessible(svg, "A circuit")
    assert phone(PHONE[name], tmp_path) == svg


@pytest.mark.parametrize("name", sorted(PHONE))
def test_in_the_phone_layout_text_is_12_px_on_a_390_px_phone(name: str, tmp_path: Path) -> None:
    root = ET.fromstring(phone(PHONE[name], tmp_path))
    width = float(root.get("viewBox").split()[2])
    sizes = {float(t.get("font-size")) for t in root.iter(f"{SVG}text") if t.get("class") != "kd-sch-m"}
    assert len(sizes) == 1 and sizes.pop() * kd.SCH_PHONE_PX / width >= kd.SCH_PHONE_TEXT


def test_ec01s_phone_layout_puts_names_values_and_readings_on_lines_of_their_own(tmp_path: Path) -> None:
    root = ET.fromstring(phone(EC01, tmp_path))
    first = next(g for g in root.iter(f"{SVG}g") if g.get("id") == "ph-s0")
    lines = {g.get("data-part"): [(t.get("class"), t.text) for t in g.iter(f"{SVG}text")
                                  if t.get("class") != "kd-sch-m"] for g in first.iter(f"{SVG}g") if g.get("data-part")}
    assert lines["S1"] == [("kd-sch-name", "S1"), ("kd-sch-val", "closed")]
    assert lines["A1"] == [("kd-sch-name", "A1"), ("kd-sch-read", "3 mA")]
    assert lines["R1"] == [("kd-sch-name", "R1"), ("kd-sch-val", "500 Ω"), ("kd-sch-read", "I = 3 mA")]
    assert lines["V1"] == [("kd-sch-name", "V1"), ("kd-sch-val", "1.5 V"), ("kd-sch-read", "I = 3 mA")]
    second = next(g for g in root.iter(f"{SVG}g") if g.get("id") == "ph-s1")
    assert sorted(t.text for t in second.iter(f"{SVG}text") if t.get("class") == "kd-sch-v") == ["0 V", "1.5 V"]


def test_a_crowded_phone_layout_is_refused(tmp_path: Path) -> None:
    for text in (PARALLEL, DIVIDER):
        with pytest.raises(ValueError, match="in the phone layout .* touches .*spread the nodes"):
            phone(text, tmp_path)


def marked(svg: str) -> list[tuple[str, str, str]]:
    """Every marked element: (its part, or "node", its class, its text or "arrow")."""
    root = ET.fromstring(svg)
    out = []
    for g in root.iter(f"{SVG}g"):
        if "kd-sch-state" in (g.get("class") or ""):
            for e in g:
                for x in e.iter():
                    if x.get("data-kit-answer") is not None:
                        who = e.get("data-part") or "node"
                        out.append((who, x.get("class"), x.text if x.tag == f"{SVG}text" else "arrow"))
    return out


def test_answer_marks_exactly_the_named_parts_readings(tmp_path: Path) -> None:
    svg = phone(EC01, tmp_path, "--answer", "A1", "--answer", "R1")
    assert sorted(marked(svg)) == sorted([
        ("A1", "kd-sch-read", "3 mA"), ("A1", "kd-sch-read", "0 A"),
        ("R1", "kd-sch-read", "I = 3 mA"), ("R1", "kd-sch-read", "I = 0 A"), ("R1", "kd-sch-i", "arrow")])
    assert svg.count('data-kit-answer=""') == 5
    assert phone(EC01, tmp_path, "--answer", "A1,R1") == svg
    unmarked = phone(EC01, tmp_path)
    assert svg.replace(' data-kit-answer=""', "") == unmarked and marked(unmarked) == []


def test_answer_all_marks_every_solved_value_and_nothing_given(tmp_path: Path) -> None:
    svg = phone(EC01, tmp_path, "--answer", "all")
    marks = marked(svg)
    root = ET.fromstring(svg)
    solved = [t for t in root.iter(f"{SVG}text") if t.get("class") in ("kd-sch-read", "kd-sch-v")]
    arrows = [g for g in root.iter(f"{SVG}g") if g.get("class") == "kd-sch-i"]
    assert len(marks) == len(solved) + len(arrows) == 15
    assert {c for _, c, _ in marks} == {"kd-sch-read", "kd-sch-v", "kd-sch-i"}
    given = [t for t in root.iter(f"{SVG}text") if t.get("class") in ("kd-sch-name", "kd-sch-val", "kd-sch-caption")]
    assert given and all(t.get("data-kit-answer") is None for t in given)
    held = phone(EC01, tmp_path, "--answer", "all", "--answer-for", "ec01-player")
    assert held.count('data-kit-answer="ec01-player"') == 15 and 'data-kit-answer=""' not in held


def test_answer_marks_the_same_values_in_the_table(tmp_path: Path) -> None:
    table = phone(EC01, tmp_path, "--answer", "A1,R1", fmt="html")
    rows = re.findall(r'<tr data-state="\d" data-item="([^"]+)">(.*?)</tr>', table)
    assert [(item, cell) for item, body in rows for cell in re.findall(r'<td data-kit-answer="">([^<]*)</td>', body)] == [
        ("A1", "3 mA"), ("R1", "3 mA, a to q"), ("A1", "0 A"), ("R1", "0 A")]
    assert table.replace(' data-kit-answer=""', "") == phone(EC01, tmp_path, fmt="html")
    every = phone(EC01, tmp_path, "--answer", "all", fmt="html")  # the 15 of the svg less its 2 arrows
    assert every.count("data-kit-answer") == 13 and '<td data-kit-answer="">closed</td>' not in every
    assert '<td data-kit-answer="">1.5 V</td><td></td></tr><tr data-state="0" data-item="V1">' in every


@pytest.mark.parametrize("argv, says", [
    (["--answer", "A1"], "--answer needs --phone"),
    (["--phone", "--format", "html"], "--phone lays out the svg picture"),
    (["--answer-for", "p1"], "--answer-for needs --answer"),
])
def test_the_new_options_are_refused_out_of_place(argv: list[str], says: str, tmp_path: Path, capsys) -> None:
    (tmp_path / "c.toml").write_text(EC01, encoding="utf-8")
    with pytest.raises(SystemExit):
        kd.parse(["schematic", "--schematic", "c.toml", "--id", "s", "--label", "x"] + argv)
    assert says in capsys.readouterr().err


@pytest.mark.parametrize("text, answer, says", [
    (EC01, "Z9", "--answer Z9: not a part with a solved reading; these have one: A1, A2, A3, R1, V1"),
    (EC01, "S1", "--answer S1: not a part with a solved reading"),
    ("solve = false\n" + spec([node("p", 0, 0), node("gnd", 0, 1)], [part("resistor", "p", "gnd", "R1", value=1)]),
     "R1", "this file says solve = false"),
])
def test_answer_names_a_part_with_a_solved_reading(text: str, answer: str, says: str, tmp_path: Path, capsys) -> None:
    (tmp_path / "c.toml").write_text(text, encoding="utf-8")
    assert kd.main(["schematic", "--schematic", str(tmp_path / "c.toml"), "--id", "s", "--label", "x",
                    "--phone", "--answer", answer]) == 2
    assert says in capsys.readouterr().err


def test_the_committed_phone_example_is_ec01s_loop_with_every_value_held() -> None:
    svg = (EXAMPLE / "loop-phone-schematic.svg").read_text(encoding="utf-8")
    assert marked(svg) and {c for _, c, _ in marked(svg)} == {"kd-sch-read", "kd-sch-v", "kd-sch-i"}
    assert 'data-kit-answer=""' in (EXAMPLE / "loop-phone-schematic.html").read_text(encoding="utf-8")
    assert kd.run_folder(EXAMPLE, check=True) == 0
