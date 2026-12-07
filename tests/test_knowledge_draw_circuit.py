"""Circuits of gates drawn by ``scripts/knowledge_draw.py circuit`` (council record 2026-12-07, C10
and C12; Wave 0 item W0-8).

* Every stored row of every example netlist equals an independent reference written here: for a
  circuit without a loop, each net evaluated by recursion for every input row and checked against
  known vectors; for the S-R latch, every stored state is a fixed point and every press from every
  state lands on the one stored state a press may reach, settled one gate at a time.
* Geometry: inside the viewBox, gates apart, wires ending on pins and outputs, no wire through a
  gate, no two nets along the same line, no wire end touching another net.
* Bad netlists are refused, and the command line works.
* Where node is installed, the kit's gates player walks each example in the DOM stand-in.
"""

from __future__ import annotations

import re
import tomllib
from collections import deque
from itertools import product
from pathlib import Path

import pytest

import kit_dom
import test_knowledge_kit as kit
from test_knowledge_kit_gates import GATES_JS, SCRIPTS, kd

EXAMPLE = Path(__file__).resolve().parent.parent / "knowledge-src" / "_example"
EXAMPLES = ["mux2", "full_adder", "sr_latch"]

# The independent reference: each gate's meaning over a list of bits.
REF = {
    "and": lambda v: int(all(v)), "or": lambda v: int(any(v)), "xor": lambda v: sum(v) % 2,
    "nand": lambda v: 1 - int(all(v)), "nor": lambda v: 1 - int(any(v)), "xnor": lambda v: 1 - sum(v) % 2,
    "not": lambda v: 1 - v[0],
}

# Known vectors, written by hand from what each circuit is.
KNOWN = {
    "mux2": lambda s, i0, i1: {"y": i1 if s else i0},
    "full_adder": lambda a, b, cin: {"s": (a + b + cin) % 2, "cout": (a + b + cin) // 2},
}


def netlist(name: str) -> dict:
    return tomllib.loads((EXAMPLE / f"{name}.toml").read_text(encoding="utf-8"))


def reference_nets(spec: dict, env: dict[str, int]) -> dict[str, int]:
    """Every net of a circuit without a loop, each gate evaluated by recursion from its inputs."""
    gates = {g["id"]: g for g in spec["gate"]}
    values = dict(env)

    def value(net: str) -> int:
        if net not in values:
            g = gates[net]
            values[net] = REF[g["type"]]([value(n) for n in g["in"]])
        return values[net]

    for net in gates:
        value(net)
    return values


def reference_settle(spec: dict, values: dict[str, int]) -> dict[str, int]:
    """A circuit with a loop settled one gate at a time, last gate first, until nothing changes."""
    values = dict(values)
    for _ in range(50):
        changed = False
        for g in reversed(spec["gate"]):
            v = REF[g["type"]]([values[n] for n in g["in"]])
            if values[g["id"]] != v:
                values[g["id"]], changed = v, True
        if not changed:
            return values
    raise AssertionError("the reference does not settle")


def nets_of(row) -> dict[str, int]:
    return {k: int(v) for k, v in (p.split("=") for p in row.attrs["data-nets"].split())}


def table_rows(name: str):
    tree = kit.parse((EXAMPLE / f"{name}-circuit.html").read_text(encoding="utf-8"))
    return tree.find(lambda n: n.tag == "tr" and n.has("data-in"))


# ---- Stored rows against the reference ---------------------------------------------------------


@pytest.mark.parametrize("name", ["mux2", "full_adder"])
def test_every_stored_row_of_a_circuit_without_a_loop_equals_the_reference(name: str) -> None:
    spec = netlist(name)
    ins, outs = spec["inputs"], spec["outputs"]
    rows = table_rows(name)
    assert len(rows) == 2 ** len(ins)
    for row, bits in zip(rows, product((0, 1), repeat=len(ins))):
        env = dict(zip(ins, bits))
        want = reference_nets(spec, env)
        assert nets_of(row) == want, (name, bits)
        assert list(nets_of(row)) == [*ins, *(g["id"] for g in spec["gate"])]
        known = KNOWN[name](*bits)
        assert {o: want[o] for o in outs} == known
        assert row.attrs["data-in"] == "".join(map(str, bits))
        assert row.attrs["data-out"] == "".join(str(known[o]) for o in outs)
        assert "data-from" not in row.attrs
        said = ", ".join(f"{n} = {b}" for n, b in zip(ins, bits)) + ", so " + ", ".join(
            f"{o} = {known[o]}" for o in outs)
        assert row.attrs["data-say"] == said


def test_every_stored_state_of_the_latch_equals_the_reference() -> None:
    spec = netlist("sr_latch")
    ins = spec["inputs"]
    rows = table_rows("sr_latch")
    states = [nets_of(r) for r in rows]
    came = [set(map(int, r.attrs["data-from"].split())) for r in rows]
    assert rows[0].attrs["data-in"] == "00"
    # Each stored state holds: every gate's output already equals its inputs' NOR.
    for s in states:
        assert reference_settle(spec, s) == s
    # From every state, a press of either input lands on exactly one stored state, the reference's.
    edges = set()
    for i, s in enumerate(states):
        for name in ins:
            want = reference_settle(spec, {**s, name: 1 - s[name]})
            key = "".join(str(want[n]) for n in ins)
            hits = [j for j, r in enumerate(rows) if r.attrs["data-in"] == key and i in came[j]]
            assert len(hits) == 1, (i, name)
            assert states[hits[0]] == want
            edges.add((i, hits[0]))
    assert edges == {(i, j) for j in range(len(rows)) for i in came[j]}
    # Every stored state is reached from the first, and no reachable state is missing.
    seen, queue = {0}, deque([0])
    while queue:
        i = queue.popleft()
        for a, b in edges:
            if a == i and b not in seen:
                seen.add(b)
                queue.append(b)
    assert seen == set(range(len(rows)))
    # Known vectors: set then let go holds q = 1; reset then let go holds q = 0; both pressed, both 0.
    by = {(r.attrs["data-in"], r.attrs["data-out"]) for r in rows}
    assert by == {("00", "01"), ("10", "10"), ("00", "10"), ("01", "01"), ("11", "00")}


@pytest.mark.parametrize("name", EXAMPLES)
def test_the_picture_shows_the_first_row(name: str) -> None:
    svg = (EXAMPLE / f"{name}-circuit.svg").read_text(encoding="utf-8")
    first = nets_of(table_rows(name)[0])
    slots = dict(re.findall(r'data-kit-net="(\w+)">([01])<', svg))
    assert {k: int(v) for k, v in slots.items()} == first
    for cls, net in re.findall(r'<(?:path|circle) class="([\w -]+)" data-kit-wire="(\w+)"', svg):
        assert ("is-on" in cls.split()) == (first[net] == 1), (name, net)
    assert sorted(set(re.findall(r'<path class="[\w -]+" data-kit-wire="(\w+)"', svg))) == sorted(first)
    assert len(re.findall(r'<path class="[\w -]+" data-kit-wire=', svg)) == len(first)


# ---- Geometry ------------------------------------------------------------------------------------


def wires(svg: str) -> dict[str, tuple[list, list]]:
    """Each net's horizontal (y, x1, x2) and vertical (x, y1, y2) segments, read from the SVG."""
    out: dict[str, tuple[list, list]] = {}
    for net, d in re.findall(r'<path class="kd-wire[\w -]*" data-kit-wire="(\w+)" d="([^"]+)"', svg):
        hs, vs = out.setdefault(net, ([], []))
        for x, y, kind, to in re.findall(r"M([\d.]+) ([\d.]+)([HV])([\d.]+)", d):
            x, y, to = float(x), float(y), float(to)
            if kind == "H":
                hs.append((y, min(x, to), max(x, to)))
            else:
                vs.append((x, min(y, to), max(y, to)))
        assert re.sub(r"M[\d.]+ [\d.]+[HV][\d.]+", "", d) == "", d
    return out


def ends(hs: list, vs: list) -> list[tuple[float, float]]:
    return ([(a, y) for y, a, _ in hs] + [(b, y) for y, _, b in hs]
            + [(x, a) for x, a, _ in vs] + [(x, b) for x, _, b in vs])


def on(p: tuple[float, float], hs: list, vs: list) -> bool:
    return (any(abs(p[1] - y) < 0.06 and a - 0.06 <= p[0] <= b + 0.06 for y, a, b in hs)
            or any(abs(p[0] - x) < 0.06 and a - 0.06 <= p[1] <= b + 0.06 for x, a, b in vs))


def drawn(name: str):
    c = kd.circuit_from_toml((EXAMPLE / f"{name}.toml").read_text(encoding="utf-8"))
    return c, kd.circuit_layout(c), kd.circuit_svg(c, "c", "A circuit")


@pytest.mark.parametrize("name", EXAMPLES)
def test_everything_is_inside_the_view_box_and_fits_a_phone(name: str) -> None:
    c, lay, svg = drawn(name)
    w, h = map(float, re.search(r'viewBox="0 0 ([\d.]+) ([\d.]+)"', svg).groups())
    assert w <= 480, w  # read at 390 px, the drawing scales by about 0.75 at most
    for net, (hs, vs) in wires(svg).items():
        for x, y in ends(hs, vs):
            assert 0 <= x <= w and 0 <= y <= h, (net, x, y)
    for x0, y0, x1, y1 in lay.boxes.values():
        assert 0 <= x0 < x1 <= w and 0 <= y0 < y1 <= h
    for x, y in re.findall(r'<text[^>]* x="([\d.]+)" y="([\d.]+)"', svg):
        assert 0 <= float(x) <= w and 14 <= float(y) <= h - 2, (x, y)


@pytest.mark.parametrize("name", EXAMPLES)
def test_gates_do_not_overlap(name: str) -> None:
    _, lay, _ = drawn(name)
    boxes = list(lay.boxes.values())
    for i, a in enumerate(boxes):
        for b in boxes[i + 1:]:
            apart = a[2] + 8 <= b[0] or b[2] + 8 <= a[0] or a[3] + 8 <= b[1] or b[3] + 8 <= a[1]
            assert apart, (a, b)


@pytest.mark.parametrize("name", EXAMPLES)
def test_wires_end_on_pins_and_outputs(name: str) -> None:
    c, lay, svg = drawn(name)
    net_wires = wires(svg)
    for g in c.gates:
        for i, net in enumerate(g.ins):
            assert lay.pins[(g.id, i)] in [pytest.approx(p, abs=0.06) for p in ends(*net_wires[net])], (g.id, i)
        assert lay.outs[g.id] in [pytest.approx(p, abs=0.06) for p in ends(*net_wires[g.id])], g.id
    # Every input starts beside its name, and every output ends beside its name.
    names = {body: (float(x), float(y)) for x, y, body in
             re.findall(r'<text class="kd-name" x="([\d.]+)" y="([\d.]+)" text-anchor="\w+">(\w+)</text>', svg)}
    for n in c.inputs:
        x, y = names[n]
        assert any(abs(e[0] - (x + 6)) < 0.06 and abs(e[1] - (y - 5)) < 0.06 for e in ends(*net_wires[n])), n
    for n in c.outputs:
        x, y = names[n]
        assert any(abs(e[0] - (x - 6)) < 0.06 and abs(e[1] - (y - 5)) < 0.06 for e in ends(*net_wires[n])), n


@pytest.mark.parametrize("name", EXAMPLES)
def test_no_wire_runs_through_a_gate(name: str) -> None:
    c, lay, svg = drawn(name)
    for g in c.gates:
        x0, y0, x1, y1 = lay.boxes[g.id]
        reach = max(lay.pins[(g.id, i)][0] for i in range(len(g.ins)))
        for net, (hs, vs) in wires(svg).items():
            for y, a, b in hs:
                assert not (y0 < y < y1 and a < x1 - 0.5 and b > reach + 0.5), (g.id, net, y, a, b)
            for x, a, b in vs:
                assert not (x0 - 0.5 < x < x1 + 0.5 and a < y1 and b > y0), (g.id, net, x, a, b)


@pytest.mark.parametrize("name", EXAMPLES)
def test_nets_never_share_a_line_or_touch(name: str) -> None:
    _, lay, svg = drawn(name)
    net_wires = wires(svg)
    for n1, (h1, v1) in net_wires.items():
        for n2, (h2, v2) in net_wires.items():
            if n1 == n2:
                continue
            for (p, a, b), (q, c, d) in [*product(h1, h2), *product(v1, v2)]:
                assert abs(p - q) >= 6 or min(b, d) < max(a, c), (n1, n2, p, a, b, q, c, d)
            # A wire end on another net's wire would read as a joint.
            for e in ends(h1, v1):
                assert not on(e, h2, v2), (n1, n2, e)
    for net, dots in lay.dots.items():
        assert all(on(p, *net_wires[net]) for p in dots)


@pytest.mark.parametrize("name", EXAMPLES)
def test_the_circuit_is_accessible_and_deterministic(name: str) -> None:
    argv = ["circuit", "--netlist", str(EXAMPLE / f"{name}.toml"), "--id", "c", "--label", "A circuit"]
    svg = kd.render(kd.parser().parse_args(argv))
    assert svg == kd.render(kd.parser().parse_args(argv))
    assert re.match(r'<svg xmlns="http://www.w3.org/2000/svg" class="kd kd-circuit" id="c" viewBox="0 0 [\d.]+ '
                    r'[\d.]+" role="img" aria-label="A circuit">', svg)
    assert not re.search(r'\b(fill|stroke|style|color|width|height)=|#[0-9a-fA-F]{3,6}\b|rgb\(', svg)


def test_a_dot_marks_every_branch_and_only_a_branch() -> None:
    _, lay, svg = drawn("mux2")
    # s feeds the NOT gate and, further down, an AND gate: one joint where it splits.
    assert len(lay.dots["s"]) == 1
    assert lay.dots["ns"] == [] and lay.dots["y"] == []
    assert svg.count('class="kd-dot') == sum(len(d) for d in lay.dots.values())


# ---- Refusals --------------------------------------------------------------------------------------

GOOD = {"inputs": ["a", "b"], "outputs": ["y"],
        "gate": [{"id": "n", "type": "nand", "in": ["a", "b"]}, {"id": "y", "type": "not", "in": ["n"]}]}
LATCH = netlist("sr_latch")


def edit(base: dict, **changes) -> dict:
    out = {k: (list(v) if isinstance(v, list) else v) for k, v in base.items()}
    out.update(changes)
    return out


def gate(i: int, kind: str = "not", ins: list[str] | None = None) -> dict:
    return {"id": f"g{i}", "type": kind, "in": ins or [f"g{i - 1}" if i else "a"]}


@pytest.mark.parametrize(("data", "message"), [
    (edit(GOOD, gate=[{"id": "n", "type": "maj", "in": ["a", "b"]}, GOOD["gate"][1]]), "unknown gate type 'maj'"),
    (edit(GOOD, gate=[{"id": "n", "type": "nand", "in": ["a", "zz"]}, GOOD["gate"][1]]),
     "'zz' into gate 'n' is driven by nothing"),
    (edit(GOOD, gate=[{"id": "n", "type": "nand", "in": ["a", "b", "y"]}, GOOD["gate"][1]]),
     "combinational loop through n, y"),
    (edit(GOOD, gate=[gate(i) for i in range(13)], inputs=["a"], outputs=["g12"]), "1 to 12 [[gate]] entries"),
    (edit(GOOD, inputs=list("abcdefg")), "inputs must list 1 to 6 names"),
    (edit(GOOD, gate=[{"id": "n", "type": "not", "in": ["a", "b"]}, GOOD["gate"][1]]), "a not gate has one input"),
    (edit(GOOD, gate=[{"id": "n", "type": "and", "in": ["a", "a"]}, GOOD["gate"][1]]), "names a net twice"),
    (edit(GOOD, outputs=["a"]), "output 'a' is not driven by a gate"),
    (edit(GOOD, inputs=["a", "b", "c"]), "net 'c' goes nowhere"),
    (edit(GOOD, inputs=["a", "n"]), "every input and gate id must be a different name"),
    (edit(GOOD, inputs=["a", "or"], gate=[{"id": "n", "type": "nand", "in": ["a", "or"]}, GOOD["gate"][1]]),
     "not a plain net name: 'or'"),
    (edit(GOOD, colour="blue"), "unknown netlist key 'colour'"),
    (edit(GOOD, expect={"y": "0110"}), "y disagrees with its expected column"),
    (edit(GOOD, state=[{"in": {"a": 0, "b": 0}, "out": {"y": 0}}]), "only for a circuit with a loop"),
    (edit(GOOD, gate=[{"id": "n", "type": "nand", "in": ["a", "b"], "col": 1},
                      {"id": "y", "type": "not", "in": ["n"], "col": 3}]),
     "column 0 has no gates"),
    (edit(LATCH, gate=[{k: v for k, v in g.items() if k != "col"} for g in LATCH["gate"]]), "give the gates of a loop a col"),
    (edit(LATCH, state=LATCH["state"][:4]), "flipping r from state 1 reaches a state not listed: s = 1, r = 1, so q = 0, qn = 0"),
    (edit(LATCH, state=[*LATCH["state"], {"in": {"s": 1, "r": 1}, "out": {"q": 1, "qn": 1}}]), "state 5 is listed but cannot be reached"),
    (edit(LATCH, state=LATCH["state"][1:]), "the first state has every input 0"),
    # Both outputs 1 with both inputs 0: the two NOR gates flip together for ever (the latch's race).
    (edit(LATCH, state=[{"in": {"s": 0, "r": 0}, "out": {"q": 1, "qn": 1}}, *LATCH["state"][1:]]),
     "the circuit does not settle: s = 0, r = 0, q = 1, qn = 1"),
    ({"inputs": ["a"], "outputs": ["g"], "gate": [{"id": "g", "type": "and", "in": ["a", "g"], "col": 0}],
      "state": [{"in": {"a": 0}, "out": {"g": 1}}]}, "the first state does not hold: a = 0, so g = 0"),
    (edit(LATCH, state=[{"in": {"s": 0, "r": 0}, "out": {"q": 0}}]), "a state's out gives 0 or 1 for each of q, qn"),
    ({"inputs": ["en"], "outputs": ["g"], "gate": [{"id": "g", "type": "nand", "in": ["en", "g"], "col": 0}],
      "state": [{"in": {"en": 0}, "out": {"g": 1}}]}, "the circuit does not settle"),
])
def test_bad_netlists_are_refused(data: dict, message: str) -> None:
    with pytest.raises(ValueError, match=re.escape(message)):
        kd.parse_circuit(data)


def test_the_largest_circuit_allowed_is_drawn() -> None:
    gates = [gate(i) for i in range(12)]
    c = kd.parse_circuit({"inputs": ["a"], "outputs": ["g11"], "gate": gates})
    assert len(c.rows) == 2 and c.rows[1].outs == "1"
    assert 'class="kd-g"' in kd.circuit_svg(c, "c", "Twelve inverters in a row")


# ---- Command line --------------------------------------------------------------------------------


def test_the_examples_are_listed_as_pictures_of_their_folder() -> None:
    listed = {target.name: argv for target, argv in kd.pictures(EXAMPLE)}
    for name in EXAMPLES:
        for ext in ("svg", "html"):
            argv = listed[f"{name}-circuit.{ext}"]
            assert argv[:3] == ["circuit", "--netlist", f"{name}.toml"]
            assert ("--format" in argv) == (ext == "html")
    assert kd.run_folder(EXAMPLE, check=True) == 0


def test_command_line_writes_a_circuit_and_refuses_a_bad_one(tmp_path: Path, capsys) -> None:
    out = tmp_path / "mux.html"
    argv = ["circuit", "--netlist", str(EXAMPLE / "mux2.toml"), "--id", "mux2", "--format", "html",
            "--label", "Every input row of the 2-to-1 multiplexer", "-o", str(out)]
    assert kd.main(argv) == 0
    assert out.read_bytes() == (EXAMPLE / "mux2-circuit.html").read_bytes()
    bad = tmp_path / "bad.toml"
    bad.write_text('inputs = ["a"]\noutputs = ["y"]\n[[gate]]\nid = "y"\ntype = "buf"\nin = ["a"]\n', encoding="utf-8")
    assert kd.main(["circuit", "--netlist", str(bad), "--id", "b", "--label", "b"]) == 2
    assert "knowledge_draw: unknown gate type 'buf'" in capsys.readouterr().err
    bad.write_text("inputs = [", encoding="utf-8")
    assert kd.main(["circuit", "--netlist", str(bad), "--id", "b", "--label", "b"]) == 2
    assert kd.main(["circuit", "--netlist", str(tmp_path / "none.toml"), "--id", "b", "--label", "b"]) == 2


# ---- The kit's gates player on a circuit -----------------------------------------------------------


def player(name: str) -> str:
    spec = netlist(name)
    svg = (EXAMPLE / f"{name}-circuit.svg").read_text(encoding="utf-8")
    table = (EXAMPLE / f"{name}-circuit.html").read_text(encoding="utf-8")
    buttons = "".join(f'<button type="button" data-kit-input aria-pressed="false">{n}</button>' for n in spec["inputs"])
    return (f'<div class="gates" data-kit="gates">\n{svg}{table}<div class="kit-ctl">\n'
            f'<div class="kit-btns" role="group" aria-label="Inputs">{buttons}</div>\n'
            '<p data-kit-readout aria-live="polite">Press an input to flip it.</p>\n</div>\n</div>\n')


def test_the_player_script_only_copies_stored_net_values() -> None:
    code = kit._code(GATES_JS.read_text(encoding="utf-8"))
    assert "row.dataset.nets" in code and "nets.get(t.dataset.kitNet)" in code
    assert "r.dataset.from.split(' ').includes(el.dataset.kitRow)" in code


@pytest.mark.skipif(kit_dom.NODE is None, reason="node is not installed")
@pytest.mark.parametrize(("name", "presses"), [
    ("mux2", [0, 1, 2, 0, 1, 2, 1, 0]),
    ("full_adder", [2, 1, 2, 0, 2, 1, 2]),
    ("sr_latch", [0, 0, 1, 1, 0, 1, 0, 1, 1, 0]),
])
def test_the_player_shows_the_reference_after_every_press(name: str, presses: list[int], tmp_path: Path) -> None:
    spec = netlist(name)
    ins = spec["inputs"]
    snaps = kit_dom.run(player(name), SCRIPTS, [("[data-kit-input]", k) for k in presses], tmp_path)
    looped = "state" in spec
    values = reference_settle(spec, nets_of(table_rows(name)[0])) if looped else reference_nets(spec, dict.fromkeys(ins, 0))
    for step, snap in enumerate(snaps):
        if step:
            flipped = ins[presses[step - 1]]
            env = {**values, flipped: 1 - values[flipped]}
            values = reference_settle(spec, env) if looped else reference_nets(spec, {n: env[n] for n in ins})
        root = snap.find(lambda node: kit._kit(node, "gates"))[0]
        slots = {s.attrs["data-kit-net"]: int(s.words()) for s in root.find(lambda node: node.has("data-kit-net"))}
        assert slots == values, (name, step)
        for w in root.find(lambda node: node.has("data-kit-wire")):
            assert ("is-on" in w.classes()) == (values[w.attrs["data-kit-wire"]] == 1), (name, step)
        current = root.find(lambda node: node.has("aria-current"))
        assert len(current) == 1 and nets_of(current[0]) == values
        if step:
            assert root.find(lambda node: node.has("data-kit-readout"))[0].words() == current[0].attrs["data-say"]
