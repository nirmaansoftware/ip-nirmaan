"""Knowledge drawing and run-record tools (council/records/2026-12-07-knowledge-courses.md: C10, C17, Wave 0 item W0-5).

``scripts/knowledge_draw.py`` draws truth tables, bit rows and waveforms at build time;
``scripts/knowledge_record.py`` runs a lesson's example for real and records it. These tests check
the drawings against independent references (exhaustive for truth tables and 4-bit numbers), the
VCD reader on a hand-checked fixture, byte-for-byte determinism, the accessibility markup, and the
record format and its ``--verify`` drift check. The recorder's own machinery is tested with a
stand-in executable on PATH, so it runs without EDA tools; one test runs the committed example on
the real tools and skips without them, except when CI names them in ``NIRMAAN_REQUIRE_EDA``.
"""

from __future__ import annotations

import importlib.util
import json
import os
import re
import shutil
import stat
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

import pytest

from laws import needs

ROOT = Path(__file__).resolve().parents[1]
EXAMPLE = ROOT / "knowledge-src" / "_example"


def _load(name: str):
    spec = importlib.util.spec_from_file_location(name, ROOT / "scripts" / f"{name}.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


kd = _load("knowledge_draw")
kr = _load("knowledge_record")
SVG = "{http://www.w3.org/2000/svg}"

# A FIXTURE for these tests only, written and checked by hand; it is not a simulator run.
# clk rises at 5, 15 and 25; d starts x; en starts z; bus starts all x, holds 1z1x from 15
# and is all z from 20. "b101" is left-extended to 0101.
FIXTURE_VCD = """$date fixture $end
$version hand-written test fixture $end
$timescale 1ns $end
$scope module tb $end
$var wire 1 ! clk $end
$var wire 1 " d $end
$var wire 4 # bus [3:0] $end
$var wire 1 $ en $end
$upscope $end
$enddefinitions $end
#0
$dumpvars
0!
x"
bx #
z$
$end
#5
1!
1"
b101 #
#10
0!
0$
#15
1!
b1z1x #
#20
0!
bz #
1$
#25
1!
#30
"""


def _svg(text: str) -> ET.Element:
    root = ET.fromstring(text)
    assert root.tag == f"{SVG}svg"
    return root


def _assert_accessible(text: str, label: str) -> ET.Element:
    root = _svg(text)
    assert root.get("role") == "img"
    assert root.get("aria-label") == label
    assert re.fullmatch(r"0 0 \d+(\.\d)? \d+(\.\d)?", root.get("viewBox"))
    assert root.get("width") is None and root.get("height") is None
    drawn = [e for e in root.iter() if e.tag in {f"{SVG}{t}" for t in ("rect", "path", "polygon", "text")}]
    assert len(drawn) >= 3
    ids = [e.get("id") for e in root.iter() if e.get("id")]
    assert len(ids) == len(set(ids))
    assert all(i.startswith(root.get("id")) for i in ids)
    assert not re.search(r'\b(fill|stroke|style|color)=|#[0-9a-fA-F]{3,6}\b|rgb\(', text)
    return root


# --- truth tables -----------------------------------------------------------------------------------

@pytest.mark.parametrize("expression, reference", [
    ("a & b", lambda a, b, c: a and b),
    ("a | b & c", lambda a, b, c: a or (b and c)),
    ("a ^ b ^ c", lambda a, b, c: (a + b + c) % 2),
    ("~(a & b)", lambda a, b, c: not (a and b)),
    ("not a or (b and not c)", lambda a, b, c: (not a) or (b and not c)),
    ("(a & b) | (a & c) | (b & c)", lambda a, b, c: a + b + c >= 2),
    ("~a & ~b", lambda a, b, c: not (a or b)),
    ("1 ^ a", lambda a, b, c: not a),
])
def test_truth_table_matches_exhaustive_evaluation(expression, reference):
    rows = kd.truth_rows(["a", "b", "c"], {"y": expression})
    assert [ins for ins, _ in rows] == [format(i, "03b") for i in range(8)]
    for ins, out in rows:
        a, b, c = (int(x) for x in ins)
        assert out == str(int(bool(reference(a, b, c)))), (expression, ins)


def test_truth_table_takes_a_python_function_and_checks_it_against_expectations():
    rows = kd.truth_rows(["a", "b"], {"sum": "a ^ b", "carry": lambda a, b: a & b},
                         expect={"sum": "0110", "carry": lambda a, b: int(a + b >= 2)})
    assert rows == [("00", "00"), ("01", "10"), ("10", "10"), ("11", "01")]
    with pytest.raises(ValueError, match="rows 01, 10"):
        kd.truth_rows(["a", "b"], {"y": "a & b"}, expect={"y": "0111"})
    with pytest.raises(ValueError, match="rows 11"):
        kd.truth_rows(["a", "b"], {"y": "a | b"}, expect={"y": lambda a, b: a ^ b})


@pytest.mark.parametrize("bad", ["__import__('os')", "a + b", "a.b", "a & q", "2", "[a]", "a if b else 0"])
def test_truth_table_expressions_allow_only_boolean_operators(bad):
    with pytest.raises((ValueError, SyntaxError)):
        kd.truth_rows(["a", "b"], {"y": bad})


def test_truth_table_svg_and_table_hold_every_row():
    rows = kd.truth_rows(["a", "b"], {"sum": "a ^ b", "carry": "a & b"})
    text = kd.truth_table_svg(["a", "b"], ["sum", "carry"], rows, "ha-tt", "Half adder truth table")
    root = _assert_accessible(text, "Half adder truth table")
    groups = [g for g in root.iter(f"{SVG}g") if "kd-tt-row" in (g.get("class") or "")]
    assert [(g.get("data-in"), g.get("data-out")) for g in groups] == rows
    table = kd.truth_table_html(["a", "b"], ["sum", "carry"], rows, "ha-tt", "Half adder truth table")
    cells = re.findall(r"<tr data-row=\"\d\"[^>]*>(.*?)</tr>", table)
    assert ["".join(re.findall(r"<td>(.)</td>", c)) for c in cells] == ["0000", "0110", "1010", "1101"]


# --- bit rows ---------------------------------------------------------------------------------------

@pytest.mark.parametrize("value, width, bits", [
    (0, 8, "00000000"), (-1, 8, "11111111"), (127, 8, "01111111"), (-128, 8, "10000000"),
    (255, 8, "11111111"), (-56, 8, "11001000"), (-1, 1, "1"), (1, 1, "1"), (-8, 4, "1000"),
    (-(2 ** 31), 32, "1" + "0" * 31), (2 ** 32 - 1, 32, "1" * 32),
])
def test_twos_complement_edge_cases(value, width, bits):
    assert kd.to_bits(value, width) == bits


@pytest.mark.parametrize("value, width", [(256, 8), (-129, 8), (2, 1), (-2, 1), (0, 0), (0, 33)])
def test_values_that_do_not_fit_are_refused(value, width):
    with pytest.raises(ValueError):
        kd.to_bits(value, width)


def test_every_four_bit_pattern_reads_back_both_ways():
    for pattern in range(16):
        bits = format(pattern, "04b")
        assert kd.from_bits(bits, signed=False) == pattern
        signed = kd.from_bits(bits, signed=True)
        assert -8 <= signed <= 7 and signed % 16 == pattern
        assert kd.to_bits(signed, 4) == bits == kd.to_bits(pattern, 4)
    assert kd.from_bits("1", signed=True) == -1 and kd.from_bits("10000000", signed=True) == -128
    assert kd.to_hex("11001000") == "0xC8" and kd.to_hex("101") == "0x5"


def test_bit_row_shows_weights_and_all_three_readings():
    text = kd.bits_svg(-56, 8, True, "b8", "Eight bits holding minus 56")
    root = _assert_accessible(text, "Eight bits holding minus 56")
    row = next(g for g in root.iter(f"{SVG}g") if g.get("class") == "kd-bitrow")
    assert (row.get("data-bits"), row.get("data-unsigned"), row.get("data-signed"), row.get("data-hex")) == \
        ("11001000", "200", "-56", "0xC8")
    weights = [int(g.get("data-w")) for g in root.iter(f"{SVG}g") if "kd-bit" in (g.get("class") or "").split()]
    assert weights == [-128, 64, 32, 16, 8, 4, 2, 1]
    assert sum(w for w, b in zip(weights, "11001000") if b == "1") == -56
    assert "unsigned 200, signed -56, hex 0xC8" in kd.bits_html(-56, 8, True, "b8", "x")


# Today's bytes, from the drawer before --readings existed: the default must never move.
DEFAULT_SHA256 = {
    ("bit-states", "--width", "8", "--id", "s", "--label", "All patterns"):
        "9da0331527c917f98701f363e288b9dd01ab4b3e156c8c85fbc95e4ab3ae759e",
    ("bits", "--value", "-56", "--width", "8", "--signed", "--id", "b8", "--label", "x"):
        "7ab32196f78badc2c8eda53101c85fd9b9e6e58eb2d858cd532cccd6849fc445",
    ("bits", "--value", "-56", "--width", "8", "--signed", "--id", "b8", "--label", "x", "--format", "html"):
        "b7801344d8dc4cc27a4e603be76b2d81605befe2286d54d174f10a47926b0ed9",
}


def _draw(argv) -> str:
    return kd.render(kd.parser().parse_args(list(argv)))


@pytest.mark.parametrize("argv", list(DEFAULT_SHA256))
def test_readings_default_is_the_output_from_before_the_option(argv):
    import hashlib

    text = _draw(argv)
    assert hashlib.sha256(text.encode()).hexdigest() == DEFAULT_SHA256[argv]
    assert _draw([*argv, "--readings", "unsigned,signed,hex"]) == text


def test_readings_unsigned_and_hex_leave_out_signed_everywhere():
    svg = _draw(["bits", "--value", "200", "--width", "8", "--id", "b8", "--label", "x",
                 "--readings", "unsigned,hex"])
    row = next(g for g in _svg(svg).iter(f"{SVG}g") if g.get("class") == "kd-bitrow")
    assert {k: v for k, v in row.attrib.items() if k.startswith("data-")} == \
        {"data-bits": "11001000", "data-unsigned": "200", "data-hex": "0xC8"}
    assert re.findall(r'data-kit-read="">([^<]+)<', svg) == ["unsigned 200, hex 0xC8"]
    html_ = _draw(["bits", "--value", "200", "--width", "8", "--id", "b8", "--label", "x",
                   "--readings", "unsigned,hex", "--format", "html"])
    assert '<p class="kd-read">unsigned 200, hex 0xC8</p>' in html_
    table = _draw(["bit-states", "--width", "8", "--id", "s", "--label", "x", "--readings", "hex,unsigned"])
    assert re.findall(r'<th scope="col">(\w+)</th>', table) == ["bits", "unsigned", "hex"]
    rows = re.findall(r'<tr><th scope="row">([01]+)</th>((?:<td>[^<]*</td>)*)</tr>', table)
    assert len(rows) == 256 and not re.search(r"\bsigned", table) and "-" not in "".join(cells for _, cells in rows)
    for pattern, cells in rows:
        assert re.findall(r"<td>([^<]*)</td>", cells) == [str(int(pattern, 2)), kd.to_hex(pattern)]


@pytest.mark.parametrize("bad", ["bin", "", ",", "decimal", "unsigned,unsigned", "unsigned,octal"])
@pytest.mark.parametrize("command", [["bits", "--value", "5", "--width", "4"], ["bit-states", "--width", "4"]])
def test_readings_refuse_a_bad_list(command, bad, capsys):
    with pytest.raises(SystemExit) as stop:
        kd.main([*command, "--id", "b", "--label", "x", "--readings", bad])
    assert stop.value.code == 2 and "readings are a comma list" in capsys.readouterr().err


@pytest.mark.parametrize("readings", [("unsigned", "hex"), ("signed",), kd.READINGS])
def test_each_stored_row_reads_as_the_drawn_reading_line(readings):
    # The kit's register reads a row as "<column head> <cell>" joined by ", " (bits.js); that must be
    # the reading line the drawer writes for the same pattern.
    flag = ["--readings", ",".join(readings)]
    table = _draw(["bit-states", "--width", "4", "--id", "s", "--label", "x", *flag])
    heads = re.findall(r'<th scope="col">(\w+)</th>', table)[1:]
    for pattern, cells in re.findall(r'<tr><th scope="row">([01]+)</th>((?:<td>[^<]*</td>)*)</tr>', table):
        kit = ", ".join(f"{h} {c}" for h, c in zip(heads, re.findall(r"<td>([^<]*)</td>", cells)))
        svg = _draw(["bits", "--value", str(int(pattern, 2)), "--width", "4", "--id", "b", "--label", "x", *flag])
        assert re.findall(r'data-kit-read="">([^<]+)<', svg) == [kit], pattern


def test_a_picture_entry_passes_readings_in_its_argv(tmp_path):
    (tmp_path / "run.toml").write_text(
        '[[picture]]\nout = "reg.html"\nargv = ["bit-states", "--width", "2", "--readings", "unsigned,hex", '
        '"--id", "r", "--label", "Every pattern of two bits"]\n', encoding="utf-8")
    assert kd.run_folder(tmp_path, check=False) == 0
    assert "<td>3</td><td>0x3</td></tr>" in (tmp_path / "reg.html").read_text(encoding="utf-8")
    assert kd.run_folder(tmp_path, check=True) == 0


# --- waveforms --------------------------------------------------------------------------------------

def test_vcd_reader_on_the_fixture():
    vcd = kd.parse_vcd(FIXTURE_VCD)
    assert vcd.timescale == "1ns" and vcd.end == 30
    assert sorted(vcd.signals) == ["tb.bus", "tb.clk", "tb.d", "tb.en"]
    bus, d, en = vcd.find("bus"), vcd.find("tb.d"), vcd.find("en")
    assert bus.width == 4
    assert [bus.value_at(t) for t in (0, 5, 14, 15, 20, 30)] == ["xxxx", "0101", "0101", "1z1x", "zzzz", "zzzz"]
    assert [d.value_at(t) for t in (0, 4, 5)] == ["x", "x", "1"]
    assert [en.value_at(t) for t in (0, 10, 20)] == ["z", "0", "1"]
    assert [kd.format_value(v, "hex") for v in ("xxxx", "0101", "1z1x", "zzzz", "11110000z")] == \
        ["x", "5", "x", "z", "1Ex"]
    assert kd.format_value("0101", "dec") == "5" and kd.format_value("1z1x", "dec") == "x"
    assert kd.format_value("0101", "bin") == "0101"
    with pytest.raises(ValueError, match="not in the VCD"):
        vcd.find("nope")


def test_vcd_steps_follow_clock_edges_or_changes():
    vcd = kd.parse_vcd(FIXTURE_VCD)
    sigs = [vcd.find(n) for n in ("clk", "d", "bus", "en")]
    assert kd.wave_steps(vcd, sigs, vcd.find("clk"), None, None) == [0, 5, 15, 25, 30]
    assert kd.wave_steps(vcd, sigs, None, None, None) == [0, 5, 10, 15, 20, 25, 30]
    assert kd.wave_steps(vcd, sigs, None, 10, 20) == [10, 15, 20, 25]


def test_waveform_svg_is_cursor_ready_and_draws_x_and_z():
    vcd = kd.parse_vcd(FIXTURE_VCD)
    label = "Fixture waveform: clock, d, a four-bit bus and an enable"
    text = kd.wave_svg(vcd, ["clk", "d", "bus=data", "en"], "fx", label, clock="clk")
    root = _assert_accessible(text, label)
    cycles = [g for g in root.iter(f"{SVG}g") if g.get("class") == "kd-cycle"]
    assert [g.get("id") for g in cycles] == ["fx-c0", "fx-c1", "fx-c2", "fx-c3"]
    assert [g.get("data-values") for g in cycles] == [
        "clk=0;d=x;data=x;en=z", "clk=1;d=1;data=5;en=z", "clk=1;d=1;data=x;en=0", "clk=1;d=1;data=z;en=1"]
    assert [(int(g.get("data-x0")), int(g.get("data-x1"))) for g in cycles] == [(96, 160), (160, 224), (224, 288),
                                                                                  (288, 352)]
    classes = [e.get("class") or "" for e in root.iter()]
    assert "kd-x" in classes and "kd-line kd-z" in classes and "kd-bus kd-x" in classes and "kd-bus kd-z" in classes
    assert any(e.get("id") == "fx-cursor" for e in root.iter())
    assert "kd-sig kd-clk" in classes
    table = kd.wave_html(vcd, ["clk", "d", "bus=data", "en"], "fx", label, clock="clk")
    assert table.count("<tr data-cycle=") == 4 and "<td>5 ns</td>" in table


def test_same_input_gives_the_same_bytes():
    rows = kd.truth_rows(["a", "b"], {"y": "a ^ b"})
    vcd_a, vcd_b = kd.parse_vcd(FIXTURE_VCD), kd.parse_vcd(FIXTURE_VCD)
    pairs = [
        (kd.truth_table_svg(["a", "b"], ["y"], rows, "t", "x"), kd.truth_table_svg(["a", "b"], ["y"], rows, "t", "x")),
        (kd.bits_svg(-3, 4, True, "b", "x"), kd.bits_svg(-3, 4, True, "b", "x")),
        (kd.wave_svg(vcd_a, ["clk", "bus"], "w", "x", "clk"), kd.wave_svg(vcd_b, ["clk", "bus"], "w", "x", "clk")),
        (kd.wave_html(vcd_a, ["clk", "bus"], "w", "x"), kd.wave_html(vcd_b, ["clk", "bus"], "w", "x")),
    ]
    for first, second in pairs:
        assert first.encode() == second.encode()


def test_command_line_writes_the_same_file_twice(tmp_path, capsys):
    argv = ["truth-table", "--in", "a,b", "--out", "y=a & b", "--expect", "y=0001", "--id", "and", "--label", "AND"]
    assert kd.main([*argv, "-o", str(tmp_path / "one.svg")]) == 0
    assert kd.main([*argv, "-o", str(tmp_path / "two.svg")]) == 0
    assert (tmp_path / "one.svg").read_bytes() == (tmp_path / "two.svg").read_bytes()
    assert kd.main(["truth-table", "--in", "a,b", "--out", "y=a & b", "--expect", "y=0111", "--id", "t",
                    "--label", "t"]) == 2
    assert "disagrees" in capsys.readouterr().err


def test_committed_example_pictures_regenerate_byte_for_byte():
    assert kd.run_folder(EXAMPLE, check=True) == 0
    text = (EXAMPLE / "half_adder-wave.svg").read_text(encoding="utf-8")
    root = _svg(text)
    values = [g.get("data-values") for g in root.iter(f"{SVG}g") if g.get("class") == "kd-cycle"]
    assert values == [f"a={a};b={b};sum={(a + b) % 2};carry={(a + b) // 2};total={a + b}"
                      for a in (0, 1) for b in (0, 1)]


# --- run records ------------------------------------------------------------------------------------

STAND_IN = """#!{python}
# A stand-in for these tests only: it plays a tool so the recorder's own machinery can be tested.
import os, sys, time
if sys.argv[1:] == ["-V"]:
    print("stand-in version 1.0")
    sys.exit(0)
lines = int(os.environ.get("STAND_IN_LINES", "2"))
print("started", time.strftime("%Y-%m-%d %H:%M:%S"), "in", os.path.join(os.getcwd(), "top.v"))
for n in range(lines - 1):
    print("line", n)
with open("out.vcd", "w") as handle:
    handle.write("$date\\n " + time.ctime() + "\\n$end\\n#0\\n")
sys.exit(int(os.environ.get("STAND_IN_EXIT", "0")))
"""


@pytest.fixture()
def lab(tmp_path, monkeypatch):
    bin_dir = tmp_path / "bin"
    bin_dir.mkdir()
    tool = bin_dir / "iverilog"
    tool.write_text(STAND_IN.format(python=sys.executable), encoding="utf-8")
    tool.chmod(tool.stat().st_mode | stat.S_IEXEC)
    monkeypatch.setenv("PATH", f"{bin_dir}{os.pathsep}{os.environ['PATH']}")
    monkeypatch.setattr(kr, "suite_bin", lambda explicit: None)
    folder = tmp_path / "lab"
    folder.mkdir()
    (folder / "top.v").write_text("module top; endmodule\n", encoding="utf-8")
    (folder / "run.toml").write_text('inputs = ["top.v"]\noutputs = ["out.vcd"]\nsteps = [["iverilog", "top.v"]]\n',
                                     encoding="utf-8")
    return folder


def test_record_holds_every_field(lab):
    assert kr.main([str(lab)]) == 0
    record = json.loads((lab / "run-record.json").read_text(encoding="utf-8"))
    assert re.fullmatch(r"\d{4}-\d{2}-\d{2}", record["date"])
    assert record["tools"] == {"iverilog": {"version": "stand-in version 1.0", "from": "PATH"}}
    assert record["environment"]["OMP_NUM_THREADS"] == "1"
    assert record["inputs"] == {"top.v": kr.sha256((lab / "top.v").read_bytes())}
    (step,) = record["steps"]
    assert step["command"] == "iverilog top.v" and step["exit_code"] == 0 and step["log_lines"] == 2
    assert step["output"] == ["started <date> in top.v", "line 0"]
    assert step["log_sha256"] == kr.sha256("\n".join(step["output"]).encode())
    kept = (lab / "out.vcd").read_text(encoding="utf-8")
    assert kept.startswith("$date <stripped> $end") and record["outputs"]["out.vcd"] == kr.sha256(kept.encode())


def test_long_output_is_a_marked_excerpt_with_the_full_hash(lab, monkeypatch):
    monkeypatch.setenv("STAND_IN_LINES", "300")
    assert kr.main([str(lab)]) == 0
    (step,) = json.loads((lab / "run-record.json").read_text(encoding="utf-8"))["steps"]
    assert step["excerpt"] is True and step["log_lines"] == 300
    assert len(step["output"]) == kr.EXCERPT_LINES + 1 and "180 lines omitted" in step["output"][60]


def test_verify_passes_then_detects_a_changed_input_hash(lab, monkeypatch, capsys):
    assert kr.main([str(lab)]) == 0
    assert kr.main(["--verify", str(lab)]) == 0
    (lab / "top.v").write_text("module top; wire w; endmodule\n", encoding="utf-8")
    monkeypatch.setenv("PATH", "")  # the hash check needs no tool
    assert kr.main(["--verify", str(lab)]) == 1
    assert "drift: input top.v" in capsys.readouterr().out


def test_a_failed_step_is_recorded_and_exits_4(lab, monkeypatch, capsys):
    monkeypatch.setenv("STAND_IN_EXIT", "1")
    assert kr.main([str(lab)]) == 4
    (step,) = json.loads((lab / "run-record.json").read_text(encoding="utf-8"))["steps"]
    assert step["exit_code"] == 1
    assert "exited non-zero" in capsys.readouterr().err


def test_verify_detects_changed_exit_code_and_output(lab, monkeypatch, capsys):
    assert kr.main([str(lab)]) == 0
    monkeypatch.setenv("STAND_IN_EXIT", "1")
    assert kr.main(["--verify", str(lab)]) == 1
    out = capsys.readouterr().out
    assert "exit_code 1 here, 0 in the record" in out
    (lab / "out.vcd").write_text("edited\n", encoding="utf-8")
    assert kr.main(["--verify", str(lab)]) == 1
    assert "kept output out.vcd" in capsys.readouterr().out


def test_a_missing_tool_writes_no_record(lab, monkeypatch, capsys):
    monkeypatch.setenv("PATH", "")
    assert kr.main([str(lab)]) == 3
    assert "iverilog is not installed" in capsys.readouterr().err
    assert not (lab / "run-record.json").exists() and not (lab / "out.vcd").exists()


@pytest.mark.parametrize("steps", ['[["sh", "-c", "true"]]', '[["verilator", "--lint-only", "top.v"]]',
                                   '[["verilator", "-j", "4", "top.v"]]'])
def test_recipe_refuses_other_programs_and_threads(lab, steps):
    (lab / "run.toml").write_text(f'inputs = ["top.v"]\nsteps = {steps}\n', encoding="utf-8")
    assert kr.main([str(lab)]) == 2


def test_strip_removes_times_dates_and_paths_only():
    work = ["/tmp/knowledge-run-abc"]
    assert kr.strip_line("- Verilator: Walltime 0.012 s (elab=0.001); cpu 0.010 s", work) == \
        "- Verilator: Walltime <stripped>"
    assert kr.strip_line("End of script. Logfile hash: 1a2b3c, CPU: user 0.02s system 0.01s, MEM: 12.5 MB peak",
                         work) == "End of script. Logfile hash: <stripped>, CPU: <stripped>, MEM: <stripped>"
    assert kr.strip_line("/tmp/knowledge-run-abc/top.v:3: error", work) == "top.v:3: error"
    assert kr.strip_line("read /opt/oss-cad-suite/share/cells.v at 12:01:02", work) == \
        "read <path>/cells.v at <time>"
    assert kr.strip_line("PASS: all 4 rows match a + b, 10/20 ns", work) == "PASS: all 4 rows match a + b, 10/20 ns"


def test_committed_example_matches_its_record_without_tools():
    recipe = kr.load_recipe(EXAMPLE)
    record = json.loads((EXAMPLE / "run-record.json").read_text(encoding="utf-8"))
    assert kr.check_files(EXAMPLE, recipe, record) == []
    assert [s["exit_code"] for s in record["steps"]] == [0, 0, 0]
    assert "PASS: all 4 rows match a + b" in record["steps"][-1]["output"]
    assert set(record["tools"]) == {"iverilog", "vvp", "verilator"}


@needs("iverilog", "vvp", "verilator")
def test_example_runs_on_the_real_tools(tmp_path, monkeypatch):
    folder = tmp_path / "example"
    folder.mkdir()
    for name in ("half_adder.v", "half_adder_tb.v", "run.toml"):
        shutil.copyfile(EXAMPLE / name, folder / name)
    monkeypatch.setattr(kr, "suite_bin", lambda explicit: None)
    assert kr.main([str(folder)]) == 0
    record = json.loads((folder / "run-record.json").read_text(encoding="utf-8"))
    assert [s["exit_code"] for s in record["steps"]] == [0, 0, 0]
    assert "PASS: all 4 rows match a + b" in record["steps"][-1]["output"]
    assert not any(str(tmp_path) in line for s in record["steps"] for line in s["output"])
    assert kr.main(["--verify", str(folder)]) == 0
