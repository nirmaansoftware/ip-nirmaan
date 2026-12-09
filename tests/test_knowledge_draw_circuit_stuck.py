"""Stuck-at faults on a drawn circuit, ``circuit --stuck NET=0|1``, and marked truth table rows,
``truth-table --mark ROWS`` (blueprint docs/knowledge-blueprints/testing-chips-in-the-factory.md,
"Gaps and planned drawers", rows tcf-02 and tcf-07).

* All ten single stuck-at faults of tcf-02's circuit, F = AB + C (A AND B into net n1, then OR with
  C), against an exhaustive reference written here: every row's faulty nets, the faulty output and
  which rows detect the fault; the blueprint's worked examples follow from the stored tables.
* The fault marker sits on its own net's wire and says "stuck at 0" or "stuck at 1" in text; the
  picture shows the faulty circuit's first row. A stuck net that does not exist is refused.
* ``--mark``: the marked rows are exactly the listed rows, with a class and a text cue; a row out of
  range is refused.
* Without either option every drawing keeps its bytes; both options work in a [[picture]] argv.
"""

from __future__ import annotations

import hashlib
import json
import re
from itertools import combinations, product
from pathlib import Path

import pytest

import test_knowledge_kit as kit
from test_knowledge_draw_circuit import ends, on, wires
from test_knowledge_kit_gates import kd

ROOT = Path(__file__).resolve().parent.parent
EXAMPLE = ROOT / "knowledge-src" / "_example"
NETLIST = EXAMPLE / "fault_models.toml"
NETS = ["A", "B", "C", "n1", "F"]
FAULTS = [(net, v) for net in NETS for v in (0, 1)]
ROWS = ["".join(bits) for bits in product("01", repeat=3)]


def reference(row: str, fault: tuple[str, int] | None = None) -> dict[str, int]:
    """Every net of F = AB + C for one input row, the faulty net held at its value."""
    def hold(net: str, value: int) -> int:
        return fault[1] if fault and fault[0] == net else value

    a, b, c = (hold(n, int(bit)) for n, bit in zip("ABC", row))
    n1 = hold("n1", a & b)
    return {"A": a, "B": b, "C": c, "n1": n1, "F": hold("F", n1 | c)}


def detected_by(fault: tuple[str, int]) -> set[str]:
    return {r for r in ROWS if reference(r)["F"] != reference(r, fault)["F"]}


def draw(argv: list[str]) -> str:
    return kd.render(kd.parse(argv), base=EXAMPLE)


def circuit(fault: tuple[str, int] | None, fmt: str = "svg") -> str:
    argv = ["circuit", "--netlist", "fault_models.toml", "--id", "f", "--label", "F = AB + C", "--format", fmt]
    return draw(argv + (["--stuck", f"{fault[0]}={fault[1]}"] if fault else []))


def nets_of(row) -> dict[str, int]:
    return {k: int(v) for k, v in (p.split("=") for p in row.attrs["data-nets"].split())}


def sha(text: str) -> str:
    return hashlib.sha256(text.encode()).hexdigest()


# ---- The ten faults against the reference --------------------------------------------------------


@pytest.mark.parametrize("fault", FAULTS, ids=[f"{n}-sa{v}" for n, v in FAULTS])
def test_every_fault_is_evaluated_like_the_reference(fault: tuple[str, int]) -> None:
    c = kd.circuit_from_toml(NETLIST.read_text(encoding="utf-8"))
    faulty = kd.stuck_rows(c, *fault)
    assert [r.ins for r in faulty] == ROWS
    for r in faulty:
        assert r.nets == reference(r.ins, fault)
        assert r.outs == str(reference(r.ins, fault)["F"])
    tree = kit.parse(circuit(fault, "html"))
    rows = tree.find(lambda n: n.tag == "tr" and n.has("data-in"))
    assert [r.attrs["data-in"] for r in rows] == ROWS
    net, value = fault
    for r in rows:
        good, bad = reference(r.attrs["data-in"]), reference(r.attrs["data-in"], fault)
        differ = good["F"] != bad["F"]
        assert nets_of(r) == bad  # the drawn circuit is the faulty one
        assert r.attrs["data-out"] == str(good["F"]) and r.attrs["data-faulty"] == str(bad["F"])
        assert ("kd-detect" in r.classes()) == differ
        cells = [td.words() for td in r.find(lambda n: n.tag == "td")]
        assert cells == [*r.attrs["data-in"], str(good["F"]), str(bad["F"]), "yes" if differ else "no"]
        said = r.attrs["data-say"]
        assert said.startswith(", ".join(f"{n} = {b}" for n, b in zip("ABC", r.attrs["data-in"])) + f", so F = {good['F']}")
        assert f"with {net} stuck at {value}, F = {bad['F']}" in said
        assert ("detects" in said) == differ
    assert {r.attrs["data-in"] for r in rows if "kd-detect" in r.classes()} == detected_by(fault)
    heads = [th.words() for th in tree.find(lambda n: n.tag == "th")]
    assert heads == ["A", "B", "C", "F good", "F faulty", "detects"]
    assert tree.find(lambda n: n.tag == "caption")[0].words() == f"F = AB + C. Fault: {net} stuck at {value}."


def test_the_worked_examples_of_tcf02_and_tcf07_follow_from_the_tables() -> None:
    c = kd.circuit_from_toml(NETLIST.read_text(encoding="utf-8"))
    good = [r.outs for r in c.rows]

    def detects(fault: tuple[str, int]) -> set[str]:
        return {r.ins for r, g in zip(kd.stuck_rows(c, *fault), good) if r.outs != g}

    table = {f: detects(f) for f in FAULTS}
    assert table == {f: detected_by(f) for f in FAULTS}
    assert len(table) == 10  # five lines, two faults each
    assert table[("n1", 0)] == {"110"}
    assert table[("C", 1)] == {"000", "010", "100"}
    assert table[("A", 1)] == {"010"}
    assert table[("A", 0)] == table[("B", 0)] == table[("n1", 0)] == {"110"}
    # tcf-07: {110, 010} detects 8 of 10; B stuck at 1 and C stuck at 0 are missed.
    missed = [f for f, rows in table.items() if not rows & {"110", "010"}]
    assert missed == [("B", 1), ("C", 0)]
    assert sum(bool(rows & {"110", "010", "100"}) for rows in table.values()) == 9
    # Four patterns detect all ten; no three do.
    assert all(rows & {"001", "010", "100", "110"} for rows in table.values())
    assert not any(all(rows & set(three) for rows in table.values()) for three in combinations(ROWS, 3))


# ---- The picture ---------------------------------------------------------------------------------


@pytest.mark.parametrize("fault", FAULTS, ids=[f"{n}-sa{v}" for n, v in FAULTS])
def test_the_marker_sits_on_its_net_and_says_the_fault_in_text(fault: tuple[str, int]) -> None:
    svg = circuit(fault)
    net, value = fault
    w, h = map(float, re.search(r'viewBox="0 0 ([\d.]+) ([\d.]+)"', svg).groups())
    assert f'aria-label="F = AB + C. Fault: {net} stuck at {value}."' in svg
    marks = re.findall(r'<g class="kd-fault" data-fault="(\w+)" data-stuck="([01])">(.*?)</g>', svg)
    assert [(m[0], m[1]) for m in marks] == [(net, str(value))]
    body = marks[0][2]
    assert re.findall(r"<text [^>]*>([^<]*)</text>", body) == [f"{net} stuck at {value}"]
    crosses = re.findall(r'<path class="kd-fault-x" d="M([\d.]+) ([\d.]+)L([\d.]+) ([\d.]+)M[^"]+"/>', body)
    assert len(crosses) == 2  # one on the wire, one beside the words as their key
    x0, y0, x1, y1 = map(float, crosses[0])
    centre = ((x0 + x1) / 2, (y0 + y1) / 2)
    net_wires = wires(svg)
    assert on(centre, *net_wires[net])
    assert not any(on(centre, *net_wires[other]) for other in net_wires if other != net)
    for x, y in re.findall(r'<text[^>]* x="([\d.]+)" y="([\d.]+)"', svg):
        assert 0 <= float(x) <= w and 14 <= float(y) <= h - 2, (x, y)
    for n, (hs, vs) in net_wires.items():
        assert all(0 <= x <= w and 0 <= y <= h for x, y in ends(hs, vs)), n
    # The words sit under the circuit, below every wire.
    words_y = float(re.search(r'<text class="kd-fault-note" x="[\d.]+" y="([\d.]+)"', body).group(1))
    assert all(words_y > y + 14 for hs, vs in net_wires.values() for _, y in ends(hs, vs))
    # The slots and wires show the faulty circuit's first row.
    first = reference("000", fault)
    assert {k: int(v) for k, v in re.findall(r'data-kit-net="(\w+)">([01])<', svg)} == first
    for cls, n in re.findall(r'<(?:path|circle) class="([\w -]+)" data-kit-wire="(\w+)"', svg):
        assert ("is-on" in cls.split()) == (first[n] == 1), n
    assert not re.search(r'\b(fill|stroke|style|color|width|height)=|#[0-9a-fA-F]{3,6}\b|rgb\(', svg)


def test_without_stuck_the_circuit_keeps_its_bytes() -> None:
    # Hashes from the drawer before --stuck existed.
    assert sha(circuit(None)) == "fbd36b2f6bb3b34eb0086a5caa37055fccec6742cfcf16e7955248f577bc0277"
    assert sha(circuit(None, "html")) == "91a983a577bf03ee8a6029f29a981a65e85393d849bc5bae13022f94be16419e"


# ---- Refusals --------------------------------------------------------------------------------------


def test_a_stuck_net_that_does_not_exist_is_refused(capsys) -> None:
    argv = ["circuit", "--netlist", str(NETLIST), "--id", "f", "--label", "x", "--stuck", "n2=0"]
    assert kd.main(argv) == 2
    assert "--stuck n2: not a net of this circuit; its nets are A, B, C, n1, F" in capsys.readouterr().err
    with pytest.raises(ValueError, match="not a net of this circuit"):
        kd.stuck_rows(kd.circuit_from_toml(NETLIST.read_text(encoding="utf-8")), "G", 1)


@pytest.mark.parametrize("bad", ["n1=2", "n1", "n1=", "=0", "n1=x"])
def test_a_bad_stuck_value_is_refused(bad: str, capsys) -> None:
    with pytest.raises(SystemExit) as stop:
        kd.main(["circuit", "--netlist", str(NETLIST), "--id", "f", "--label", "x", "--stuck", bad])
    assert stop.value.code == 2 and "--stuck" in capsys.readouterr().err


@pytest.mark.parametrize("name", ["sr_latch", "rtl_parts"])
def test_stuck_is_refused_where_rows_are_not_worked_out_from_the_inputs(name: str, capsys) -> None:
    argv = ["circuit", "--netlist", str(EXAMPLE / f"{name}.toml"), "--id", "c", "--label", "x", "--stuck", "q=0"]
    assert kd.main(argv) == 2
    assert "--stuck needs a circuit without a loop, a dff or a block" in capsys.readouterr().err


# ---- truth-table --mark ------------------------------------------------------------------------------

TT = ["truth-table", "--in", "A,B,C", "--out", "F=A & B | C", "--id", "t", "--label", "F = AB + C"]


@pytest.mark.parametrize("marked", [[6, 2], [0], list(range(8))])
def test_the_marked_rows_are_the_given_rows(marked: list[int]) -> None:
    arg = ",".join(map(str, marked))
    svg = draw([*TT, "--mark", arg])
    groups = re.findall(r'<g class="([\w -]+)" id="t-r(\d)" data-row="\d" data-in="(\d+)"[^>]*>(.*?)</g>', svg)
    assert len(groups) == 8
    assert {int(r) for cls, r, _, _ in groups if "kd-marked" in cls.split()} == set(marked)
    for cls, _, _, body in groups:
        cue = re.findall(r'<text class="kd-cell kd-mark-cue"[^>]*>([^<]*)</text>', body)
        assert cue == (["marked"] if "kd-marked" in cls.split() else [])
    words = ", ".join(ROWS[r] for r in sorted(marked))
    assert f'aria-label="F = AB + C. Marked rows: {words}."' in svg
    tree = kit.parse(draw([*TT, "--mark", arg, "--format", "html"]))
    rows = tree.find(lambda n: n.tag == "tr" and n.has("data-in"))
    assert {int(r.attrs["data-row"]) for r in rows if "kd-marked" in r.classes()} == set(marked)
    for r in rows:
        cells = [td.words() for td in r.find(lambda n: n.tag == "td")]
        assert cells[-1] == ("yes" if int(r.attrs["data-row"]) in marked else "no")
    assert [th.words() for th in tree.find(lambda n: n.tag == "th")] == ["A", "B", "C", "F", "marked"]
    assert tree.find(lambda n: n.tag == "caption")[0].words() == f"F = AB + C. Marked rows: {words}."


def test_mark_keeps_the_steps_and_the_rows_inside_the_view_box() -> None:
    svg = draw([*TT, "--mark", "2,6", "--steps"])
    w = float(re.search(r'viewBox="0 0 ([\d.]+) ', svg).group(1))
    assert [int(k) for k in re.findall(r'data-kit-at="(\d+)"', svg)] == list(range(8))
    assert all(float(x) <= w - 4 for x in re.findall(r'<text class="kd-cell kd-mark-cue" x="([\d.]+)"', svg))


@pytest.mark.parametrize(("arg", "says"), [
    ("8", "--mark 8: not a row; give 0 to 7"),
    ("-1", "--mark -1: not a row; give 0 to 7"),
    ("2,2", "--mark names row 2 twice"),
    ("x", "--mark lists truth table rows"),
])
def test_a_bad_mark_is_refused(arg: str, says: str, capsys) -> None:
    assert kd.main([*TT, "--mark", arg]) == 2
    assert says in capsys.readouterr().err


def test_without_mark_the_truth_table_keeps_its_bytes() -> None:
    # Hashes from the drawer before --mark existed.
    assert sha(draw(TT)) == "eb33623c767bb2f835c8d2b882ce838bb38e666d6e6bff149a063faf74b79fa4"
    assert sha(draw([*TT, "--format", "html"])) == "92bc0391f3a64545bf83de97b8bde4b859121c826fa060debf3d597f212fedb2"
    assert sha(draw([*TT, "--steps"])) == "d0dc4eb5d6e097a51c9b00d2c0805ad81588b3656a24269d60ddf9104409916b"


# ---- In a folder ---------------------------------------------------------------------------------


def test_both_options_work_in_a_picture_argv(tmp_path: Path) -> None:
    (tmp_path / "f.toml").write_text(NETLIST.read_text(encoding="utf-8"), encoding="utf-8")
    pictures = [
        ("c.svg", ["circuit", "--netlist", "f.toml", "--stuck", "C=1", "--id", "c", "--label", "x"]),
        ("c.html", ["circuit", "--netlist", "f.toml", "--stuck", "C=1", "--id", "c", "--label", "x",
                    "--format", "html"]),
        ("t.svg", [*TT, "--mark", "2,6"]),
    ]
    (tmp_path / "run.toml").write_text("".join(
        f"[[picture]]\nout = {json.dumps(out)}\nargv = {json.dumps(argv)}\n" for out, argv in pictures),
        encoding="utf-8")
    assert kd.run_folder(tmp_path, check=False) == 0
    assert kd.main(["folder", str(tmp_path), "--check"]) == 0
    assert '<g class="kd-fault" data-fault="C" data-stuck="1">' in (tmp_path / "c.svg").read_text()
    assert (tmp_path / "c.html").read_text().count('class="kd-detect"') == 3
    assert (tmp_path / "t.svg").read_text().count("kd-marked") == 2


def test_the_example_is_tcf02s_circuit_with_n1_stuck_at_0() -> None:
    listed = {target.name: argv for target, argv in kd.pictures(EXAMPLE)}
    for ext in ("svg", "html"):
        argv = listed[f"fault_models-circuit.{ext}"]
        assert argv[:3] == ["circuit", "--netlist", "fault_models.toml"]
        assert argv[argv.index("--stuck") + 1] == "n1=0"
    table = (EXAMPLE / "fault_models-circuit.html").read_text(encoding="utf-8")
    assert re.findall(r'<tr class="kd-detect" data-row="\d" data-in="(\d+)"', table) == ["110"]
    marked = listed["fault_models-tt.svg"]
    assert marked[marked.index("--mark") + 1] == "6,2"
    assert kd.run_folder(EXAMPLE, check=True) == 0
