"""The circuit drawer's extra symbols: ``mux2``, ``dff`` and ``block`` (blueprint
docs/knowledge-blueprints/verilog-and-systemverilog.md, "Gaps and planned drawers", rows rtl-01 and
rtl-02; dl-07 uses the same ``block``).

* mux2 is evaluated for all 8 rows against a reference written here; dff and block take the values
  they drive from each listed [[row]], and a row that leaves one out is refused.
* Each symbol is drawn with its pins, wires ending on them; a block shows its label and pin names
  and refuses a pin name used twice.
* The symbols live in a registry: a kind added from outside (a majority gate) is read, evaluated and
  drawn with no change to the drawer.
* Every committed picture of every knowledge-src folder is still drawn byte for byte.
"""

from __future__ import annotations

import re
import tomllib
from itertools import product
from pathlib import Path

import pytest

from test_knowledge_draw_circuit import ends, on, wires
from test_knowledge_kit_gates import kd

ROOT = Path(__file__).resolve().parent.parent
EXAMPLE = ROOT / "knowledge-src" / "_example"
NEW = ["rtl_parts", "add4_blocks"]


def netlist(name: str) -> dict:
    return tomllib.loads((EXAMPLE / f"{name}.toml").read_text(encoding="utf-8"))


def draw(data: dict):
    c = kd.parse_circuit(data)
    return c, kd.circuit_layout(c), kd.circuit_svg(c, "c", "A circuit")


MUX = {"inputs": ["a", "b", "s"], "outputs": ["y"], "gate": [{"id": "y", "type": "mux2", "in": ["a", "b", "s"]}]}
DFF = {"inputs": ["d", "clk"], "outputs": ["nq"],
       "gate": [{"id": "q", "type": "dff", "in": ["d", "clk"]}, {"id": "nq", "type": "not", "in": ["q"]}],
       "row": [{"in": {"d": 0, "clk": 0}, "given": {"q": 1}}, {"in": {"d": 1, "clk": 1}, "given": {"q": 0}},
               {"in": {"d": 1, "clk": 0}, "given": {"q": 1}}]}
BLOCK = {"inputs": ["x", "y"], "outputs": ["p", "g"],
         "gate": [{"id": "u0", "type": "block", "label": "half", "in": {"a": "x", "b": "y"},
                   "out": {"sum": "p", "carry": "g"}}],
         "row": [{"in": {"x": 0, "y": 1}, "given": {"p": 1, "g": 0}}, {"in": {"x": 1, "y": 1}, "given": {"p": 0, "g": 1}}]}


def edit(base: dict, **changes) -> dict:
    return {**base, **changes}


# ---- mux2 --------------------------------------------------------------------------------------


def test_mux2_is_evaluated_for_all_eight_rows_against_the_reference() -> None:
    c = kd.parse_circuit(MUX)
    reference = {(a, b, s): (b if s else a) for a, b, s in product((0, 1), repeat=3)}
    assert len(c.rows) == 8
    for row, (a, b, s) in zip(c.rows, product((0, 1), repeat=3)):
        assert row.ins == f"{a}{b}{s}"
        assert row.nets == {"a": a, "b": b, "s": s, "y": reference[(a, b, s)]}
        assert row.outs == str(reference[(a, b, s)])
    # The same column, written down, passes; one wrong bit fails.
    kd.parse_circuit(edit(MUX, expect={"y": "00011011"}))
    with pytest.raises(ValueError, match="y disagrees"):
        kd.parse_circuit(edit(MUX, expect={"y": "00011010"}))


def test_mux2_draws_its_three_pins_and_marks_them() -> None:
    c, lay, svg = draw(MUX)
    x0, y0, x1, y1 = lay.boxes["y"]
    pins = [lay.pins[("y", i)] for i in range(3)]
    assert all(p[0] == x0 and y0 < p[1] < y1 for p in pins)
    assert pins[0][1] < pins[1][1] < pins[2][1]
    assert lay.outs["y"][0] == x1
    part = re.search(r'<g class="kd-g" data-gate="y">(.*?)</g>', svg).group(1)
    assert re.findall(r'<text class="kd-pin"[^>]*>([^<]+)</text>', part) == ["0", "1", "sel"]
    net_wires = wires(svg)
    for i, net in enumerate(["a", "b", "s"]):
        assert pins[i] in [pytest.approx(p, abs=0.06) for p in ends(*net_wires[net])], net


def test_mux2_needs_three_inputs() -> None:
    with pytest.raises(ValueError, match="a mux2 has three inputs"):
        kd.parse_circuit(edit(MUX, gate=[{"id": "y", "type": "mux2", "in": ["a", "b"]}], inputs=["a", "b"]))


# ---- dff ---------------------------------------------------------------------------------------


def test_dff_takes_q_from_each_row_and_the_logic_after_it_is_evaluated() -> None:
    c = kd.parse_circuit(DFF)
    assert c.listed and not c.looped
    assert [r.nets for r in c.rows] == [
        {"d": 0, "clk": 0, "q": 1, "nq": 0},
        {"d": 1, "clk": 1, "q": 0, "nq": 1},
        {"d": 1, "clk": 0, "q": 1, "nq": 0},
    ]
    # q is never worked out from d: the first row has d = 0 and q = 1, as given.
    assert [r.outs for r in c.rows] == ["0", "1", "0"]
    html = kd.circuit_html(c, "ff", "Rows")
    assert 'class="kd-table kd-row-table"' in html
    assert 'data-nets="d=0 clk=0 q=1 nq=0"' in html


def test_dff_refuses_a_row_without_q() -> None:
    rows = [DFF["row"][0], {"in": {"d": 1, "clk": 1}, "given": {}}]
    with pytest.raises(ValueError, match=re.escape("row 1 does not give 'q', driven by dff 'q'")):
        kd.parse_circuit(edit(DFF, row=rows))


@pytest.mark.parametrize(("data", "message"), [
    (edit(DFF, row=[]), "lists 1 to 64 [[row]] entries"),
    ({k: v for k, v in DFF.items() if k != "row"}, "a circuit with a dff or a block lists its [[row]] entries"),
    (edit(DFF, row=[{"in": {"d": 0}, "given": {"q": 0}}]), "row 0 does not give input 'clk'"),
    (edit(DFF, row=[{"in": {"d": 0, "clk": 0}, "given": {"q": 2}}]), "row 0 gives 0 or 1"),
    (edit(DFF, row=[{"in": {"d": 0, "clk": 0}, "given": {"q": 0, "nq": 1}}]), "row 0 gives 'nq'"),
    (edit(DFF, row=[{"in": {"d": 0, "clk": 0}}]), "each [[row]] has exactly in = {...} and given = {...}"),
    (edit(DFF, expect={"nq": "01"}), "expected column for nq needs 3 bits"),
    (edit(DFF, expect={"nq": "000"}), "nq disagrees with its expected column on rows 1"),
    (edit(DFF, state=[{"in": {"d": 0, "clk": 0}, "out": {"nq": 0}}]), "[[state]] entries are only for a circuit with a loop"),
    (edit(DFF, gate=[{"id": "q", "type": "dff", "in": ["d"]}, DFF["gate"][1]]), "a dff has two inputs: d, then clk"),
    (edit(MUX, row=DFF["row"]), "[[row]] entries are for a circuit with a dff or a block"),
    # A loop of gates that no dff breaks is still a combinational loop.
    (edit(DFF, gate=[DFF["gate"][0], {"id": "nq", "type": "nand", "in": ["q", "nq"], "col": 1}]),
     "combinational loop through nq"),
])
def test_bad_listed_rows_are_refused(data: dict, message: str) -> None:
    with pytest.raises(ValueError, match=re.escape(message)):
        kd.parse_circuit(data)


def test_a_loop_through_a_dff_is_allowed() -> None:
    # A toggle: q feeds a NOT gate whose output is the dff's d.
    data = {"inputs": ["clk"], "outputs": ["q"],
            "gate": [{"id": "q", "type": "dff", "in": ["n", "clk"], "col": 0},
                     {"id": "n", "type": "not", "in": ["q"], "col": 1}],
            "row": [{"in": {"clk": 0}, "given": {"q": 0}}, {"in": {"clk": 1}, "given": {"q": 1}}]}
    c, lay, svg = draw(data)
    assert [r.nets for r in c.rows] == [{"clk": 0, "q": 0, "n": 1}, {"clk": 1, "q": 1, "n": 0}]
    assert lay.pins[("q", 0)] in [pytest.approx(p, abs=0.06) for p in ends(*wires(svg)["n"])]


def test_dff_draws_d_q_and_the_clock_triangle() -> None:
    _, lay, svg = draw(DFF)
    x0, y0, x1, y1 = lay.boxes["q"]
    (dx, dy), (cx, cy) = lay.pins[("q", 0)], lay.pins[("q", 1)]
    assert dx == cx == x0 and y0 < dy < cy < y1
    assert lay.outs["q"] == (x1, dy)  # q leaves level with d
    part = re.search(r'<g class="kd-g" data-gate="q">(.*?)</g>', svg).group(1)
    assert re.findall(r'<text class="kd-pin"[^>]*>([^<]+)</text>', part) == ["D", "Q"]
    tri = re.search(r'<path class="kd-clock" d="M([\d.]+) ([\d.]+)L([\d.]+) ([\d.]+)L([\d.]+) ([\d.]+)"/>', part)
    xs, ys = [float(v) for v in tri.groups()[0::2]], [float(v) for v in tri.groups()[1::2]]
    assert xs[0] == xs[2] == x0 and xs[1] > x0 and ys[1] == cy and ys[0] < cy < ys[2]


# ---- block -------------------------------------------------------------------------------------


def test_block_draws_its_label_and_named_pins() -> None:
    c, lay, svg = draw(BLOCK)
    assert [r.nets for r in c.rows] == [{"x": 0, "y": 1, "p": 1, "g": 0}, {"x": 1, "y": 1, "p": 0, "g": 1}]
    x0, y0, x1, y1 = lay.boxes["u0"]
    part = re.search(r'<g class="kd-g" data-gate="u0">(.*?)</g>', svg).group(1)
    assert re.findall(r'<text class="kd-part-name"[^>]*>([^<]+)</text>', part) == ["half"]
    pins = re.findall(r'<text class="kd-pin" x="([\d.]+)" y="([\d.]+)" text-anchor="(\w+)">([^<]+)</text>', part)
    assert [p[3] for p in pins] == ["a", "b", "sum", "carry"]
    for x, y, anchor, _ in pins:
        assert x0 < float(x) < x1 and y0 < float(y) < y1
    assert [p[2] for p in pins] == ["start", "start", "end", "end"]
    # Inputs end on the left edge, beside their pin names; outputs leave the right edge beside theirs.
    for i, (net, (_, y, _, _)) in enumerate(zip(["x", "y"], pins)):
        px, py = lay.pins[("u0", i)]
        assert px == x0 and float(y) == py + 5
        assert (px, py) in [pytest.approx(p, abs=0.06) for p in ends(*wires(svg)[net])]
    for net, (_, y, _, _) in zip(["p", "g"], pins[2:]):
        assert lay.outs[net][0] == x1 and float(y) == lay.outs[net][1] + 5
    slots = dict(re.findall(r'data-kit-net="(\w+)">([01])<', svg))
    assert slots == {"x": "0", "y": "1", "p": "1", "g": "0"}


def blk(**changes) -> dict:
    return edit(BLOCK, gate=[{**BLOCK["gate"][0], **changes}])


@pytest.mark.parametrize(("data", "message"), [
    (blk(out={"a": "p", "carry": "g"}), "block 'u0' names pin 'a' twice"),
    (blk(out={"sum": "p", "carry": "x"}), "every input and gate id must be a different name (a block's output nets too)"),
    (blk(out={"sum": "p", "carry": "p"}), "names a net twice"),
    (blk(**{"in": ["x", "y"]}), "block 'u0': in maps each pin name to a net"),
    (blk(out=None), "block 'u0': out maps each pin name to a net"),
    (blk(label=""), "block 'u0': a label of 1 to 24 characters"),
    (blk(**{"in": {"a b": "x", "b": "y"}}), "not a plain pin name: 'a b'"),
    (blk(colour="blue"), "a block also takes label, out"),
    (edit(BLOCK, row=[{"in": {"x": 0, "y": 0}, "given": {"p": 0}}]), "row 0 does not give 'g', driven by block 'u0'"),
    (edit(BLOCK, gate=[BLOCK["gate"][0], {**BLOCK["gate"][0], "out": {"s": "p2", "c": "g2"}}],
          outputs=["p", "g", "p2", "g2"]), "two parts have the id 'u0'"),
])
def test_bad_blocks_are_refused(data: dict, message: str) -> None:
    with pytest.raises(ValueError, match=re.escape(message)):
        kd.parse_circuit(data)


def test_a_circuit_with_listed_rows_takes_more_inputs() -> None:
    names = [f"i{k}" for k in range(10)]
    data = {"inputs": names, "outputs": ["o0", "o1"],
            "gate": [{"id": "u", "type": "block", "in": {n: n for n in names[:5]}, "out": {"o": "o0"}},
                     {"id": "v", "type": "block", "in": {n: n for n in names[5:]}, "out": {"o": "o1"}}],
            "row": [{"in": dict.fromkeys(names, 0), "given": {"o0": 1, "o1": 0}}]}
    c = kd.parse_circuit(data)
    assert len(c.inputs) == 10 and [r.nets["o0"] for r in c.rows] == [1]
    with pytest.raises(ValueError, match="inputs must list 1 to 10 names"):
        kd.parse_circuit(edit(data, inputs=[*names, "i10"]))
    with pytest.raises(ValueError, match="inputs must list 1 to 6 names"):
        kd.parse_circuit(edit(MUX, inputs=names))
    wide = {"id": "u", "type": "block", "in": {n: n for n in names[:7]}, "out": {"o": "o0"}}
    with pytest.raises(ValueError, match="block 'u': in maps each pin name to a net, 1 to 6 pins"):
        kd.parse_circuit(edit(data, gate=[wide, data["gate"][1]]))


# ---- The examples: rtl-01's picture and a 4-bit adder of blocks --------------------------------------


def test_the_rtl01_example_follows_its_worked_example() -> None:
    c = kd.circuit_from_toml((EXAMPLE / "rtl_parts.toml").read_text(encoding="utf-8"))
    ref = []
    for row in netlist("rtl_parts")["row"]:
        v = dict(row["in"])
        s = v["a"] ^ v["b"]
        ref.append({**v, "s": s, "y": s if v["sel"] else v["c"], "q": row["given"]["q"]})
    assert [r.nets for r in c.rows] == ref
    # a = 1, b = 1, c = 0, sel = 1: s = 0, y = 0. a falls: s = 1 and y = 1 at once; q follows at the edge.
    assert [(r.nets["s"], r.nets["y"], r.nets["q"]) for r in c.rows] == [(0, 0, 0), (1, 1, 0), (1, 1, 1)]
    assert [g.kind for g in c.gates] == ["xor", "mux2", "dff"]


def test_the_add4_example_holds_four_full_adder_blocks() -> None:
    c = kd.circuit_from_toml((EXAMPLE / "add4_blocks.toml").read_text(encoding="utf-8"))
    assert [g.kind for g in c.gates] == ["block"] * 4 and len(c.inputs) == 9
    for row in c.rows:
        n = row.nets
        a = sum(n[f"a{k}"] << k for k in range(4))
        b = sum(n[f"b{k}"] << k for k in range(4))
        total = a + b + n["c0"]
        assert sum(n[f"s{k}"] << k for k in range(4)) + (n["c4"] << 4) == total
        for k in range(4):  # each block's given values are a full adder's
            bits = n[f"a{k}"] + n[f"b{k}"] + n[f"c{k}"]
            assert (n[f"s{k}"], n[f"c{k + 1}"]) == (bits % 2, bits // 2)
    # rtl-02's worked example: 0110 + 0111 = 1101.
    first = c.rows[0].nets
    assert [first[f"s{k}"] for k in (3, 2, 1, 0)] == [1, 1, 0, 1] and first["c4"] == 0


@pytest.mark.parametrize("name", NEW)
def test_the_new_examples_keep_the_geometry_rules(name: str) -> None:
    c, lay, svg = draw(netlist(name))
    w, h = map(float, re.search(r'viewBox="0 0 ([\d.]+) ([\d.]+)"', svg).groups())
    net_wires = wires(svg)
    for net, (hs, vs) in net_wires.items():
        assert all(0 <= x <= w and 0 <= y <= h for x, y in ends(hs, vs)), net
    for x, y in re.findall(r'<text[^>]* x="([\d.]+)" y="([\d.]+)"', svg):
        assert 0 <= float(x) <= w and 14 <= float(y) <= h - 2, (x, y)
    boxes = list(lay.boxes.values())
    for i, a in enumerate(boxes):
        for b in boxes[i + 1:]:
            assert a[2] + 8 <= b[0] or b[2] + 8 <= a[0] or a[3] + 8 <= b[1] or b[3] + 8 <= a[1], (a, b)
    for g in c.gates:
        for i, net in enumerate(g.ins):
            assert lay.pins[(g.id, i)] in [pytest.approx(p, abs=0.06) for p in ends(*net_wires[net])], (g.id, i)
        for net in g.outs:
            assert lay.outs[net] in [pytest.approx(p, abs=0.06) for p in ends(*net_wires[net])], net
        x0, y0, x1, y1 = lay.boxes[g.id]
        reach = max(lay.pins[(g.id, i)][0] for i in range(len(g.ins)))  # an OR's pins sit on its curve
        for net, (hs, vs) in net_wires.items():
            assert not any(y0 < y < y1 and a < x1 - 0.5 and b > reach + 0.5 for y, a, b in hs), (g.id, net)
            assert not any(x0 - 0.5 < x < x1 + 0.5 and a < y1 and b > y0 for x, a, b in vs), (g.id, net)
    for n1, (h1, v1) in net_wires.items():
        for n2, (h2, v2) in net_wires.items():
            if n1 != n2:
                for (p, a, b), (q, cc, d) in [*product(h1, h2), *product(v1, v2)]:
                    assert abs(p - q) >= 6 or min(b, d) < max(a, cc), (n1, n2)
                assert not any(on(e, h2, v2) for e in ends(h1, v1)), (n1, n2)
    first = c.rows[0].nets
    assert {k: int(v) for k, v in re.findall(r'data-kit-net="(\w+)">([01])<', svg)} == first
    assert not re.search(r'\b(fill|stroke|style|color|width|height)=|#[0-9a-fA-F]{3,6}\b|rgb\(', svg)


def test_the_new_examples_are_pictures_of_their_folder() -> None:
    listed = {target.name: argv for target, argv in kd.pictures(EXAMPLE)}
    for name in NEW:
        for ext in ("svg", "html"):
            assert listed[f"{name}-circuit.{ext}"][:3] == ["circuit", "--netlist", f"{name}.toml"]


# ---- The registry ------------------------------------------------------------------------------


def test_a_new_symbol_needs_no_change_to_the_drawer(monkeypatch) -> None:
    """A three-input majority part, registered from here, is read, evaluated and drawn."""
    def read(entry: dict):
        return kd.Gate(entry["id"], "maj", kd._names(entry["in"], "the inputs of maj", 3), entry.get("col"))

    def shape(g, back: float, top: float, span: float):
        body = f'<path class="kd-gate-body" d="M{back} {top}H{back + 40}V{top + span}H{back}Z"/>'
        pins = [(back, top + 24 * (i + 1)) for i in range(3)]
        return [body], pins, [(back + 40, top + span / 2)], back + 40

    def func(g):
        return lambda **v: int(sum(v[n] for n in g.ins) >= 2)

    monkeypatch.setitem(kd.SYMBOLS, "maj", kd.Symbol(read, lambda g: 4, shape, func))
    data = {"inputs": ["a", "b", "c"], "outputs": ["m"], "gate": [{"id": "m", "type": "maj", "in": ["a", "b", "c"]}]}
    c, lay, svg = draw(data)
    assert [r.outs for r in c.rows] == [str(int(a + b + cc >= 2)) for a, b, cc in product((0, 1), repeat=3)]
    assert '<g class="kd-g" data-gate="m">' in svg and lay.pins[("m", 2)][1] - lay.pins[("m", 0)][1] == 48


def test_every_kind_is_in_the_registry() -> None:
    assert set(kd.GATE_BASE) | {"mux2", "dff", "block"} == set(kd.SYMBOLS)


# ---- Nothing drawn before changes -------------------------------------------------------------------


@pytest.mark.parametrize("folder", sorted(p.parent.name for p in (ROOT / "knowledge-src").glob("*/run.toml")))
def test_every_committed_picture_is_still_drawn_byte_for_byte(folder: str) -> None:
    assert kd.run_folder(ROOT / "knowledge-src" / folder, check=True) == 0
