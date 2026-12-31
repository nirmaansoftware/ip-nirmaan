"""What is made from a resolved system (M95, roadmap G1.2): decoder, header and table always agree.

The generated decoder is simulated and the generated header is compiled, each against addresses written
here by hand. A tool that is missing skips its test, unless CI names it in NIRMAAN_REQUIRE_EDA.
"""

import json
import re
import subprocess
from pathlib import Path

import pytest
from laws import needs
from typer.testing import CliRunner

from nirmaan import soc, soc_outputs
from nirmaan.cli import app
from nirmaan.registry import Registries

FIXTURES = Path(__file__).resolve().parent / "fixtures/soc"

BASES = {"uart0": 0x40000000, "timer0": 0x40001000, "gpio0": 0x40002000, "intc0": 0x40003000}


def _intent(timer_slot: int = 1, extra: tuple = ()) -> str:
    devices = [{"name": "uart0", "kind": "apb_uart", "slot": 0, "irq": 1}, {"name": "timer0", "kind": "apb_timer", "slot": timer_slot, "irq": 2},
               {"name": "gpio0", "kind": "apb_gpio", "slot": 2, "irq": 3}, {"name": "intc0", "kind": "apb_intc", "slot": 3, "output": "cpu_irq"}]
    return json.dumps({"schema": 1, "preset": "mcu32-sim", "cpu": "serv", "clocks": {"sys": {"hz": 25000000}}, "control": {
        "clock": "sys", "base": 0x40000000, "size": 0x10000, "slot_bytes": 4096, "bridge": {"kind": "axil_to_apb", "timeout_cycles": 256},
        "decoder": {"kind": "apb_decoder", "timeout_cycles": 0}, "devices": [*devices, *extra]}})


def _system(**kw) -> soc.System:
    return soc.resolve(soc.loads(_intent(**kw)))


def _run(argv: list, folder: Path) -> str:
    done = subprocess.run([str(a) for a in argv], cwd=folder, capture_output=True, text=True, timeout=60)
    assert done.returncode == 0, done.stdout + done.stderr
    return done.stdout


def _who_answers(folder: Path, system: soc.System, addresses: list[int]) -> list[str]:
    """Simulate the generated decoder: the device each address selects, or ``error``."""
    names = [i.path.split(".")[1] for i in system.instances]
    (folder / "control_decode.v").write_text(soc_outputs.lower(system, "control_decode.v"), encoding="utf-8")
    ports = "".join(f", .{n}_psel(sel[{k}]), .{n}_pready(1'b1), .{n}_prdata(32'd{k + 100}), .{n}_pslverr(1'b0)"
                    for k, n in enumerate(names))
    checks = "".join(f"a = 16'h{x & 0xFFFF:04x}; #1 $display(\"%b %b %0d %b\", sel, ready, data, err);\n" for x in addresses)
    (folder / "tb.v").write_text(
        f"module tb; reg [15:0] a; wire [{len(names) - 1}:0] sel; wire ready, err; wire [31:0] data;\n"
        "control_decode dut (.pclk(1'b0), .presetn(1'b1), .psel(1'b1), .penable(1'b1), .paddr(a), .pready(ready), "
        f".prdata(data), .pslverr(err){ports});\ninitial begin\n{checks}$finish(0); end endmodule\n", encoding="utf-8")
    _run(["iverilog", "-g2005", "-Wall", "-s", "tb", "-o", "sim", "tb.v", "control_decode.v", FIXTURES / "apb_decoder_model.v"], folder)
    answers = []
    for line in _run(["vvp", "-n", "sim"], folder).splitlines():
        select, ready, data, error = line.split()
        assert ready == "1"
        hit = [n for k, n in enumerate(names) if select[::-1][k] == "1"]
        assert len(hit) <= 1 and (hit == []) == (error == "1")
        assert not hit or int(data) == 100 + names.index(hit[0])
        answers.append(hit[0] if hit else "error")
    return answers


@needs("iverilog", "vvp")
def test_the_decoder_answers_at_the_expected_addresses_and_nowhere_else(tmp_path):
    ends = [b + 0xFFF for b in BASES.values()]
    assert _who_answers(tmp_path, _system(), [*BASES.values(), *ends]) == [*BASES] * 2
    assert _who_answers(tmp_path, _system(), [0x40004000, 0x40005000, 0x4000FFFF]) == ["error"] * 3


@needs("iverilog", "vvp")
def test_a_moved_timer_leaves_its_old_address_dead(tmp_path):
    got = _who_answers(tmp_path, _system(timer_slot=5), [0x40001000, 0x40001FFF, 0x40005000, 0x40002000, 0x40004000, 0x40006000])
    assert got == ["error", "error", "timer0", "gpio0", "error", "error"]


@needs("iverilog", "vvp")
def test_a_second_uart_answers_where_there_was_a_hole(tmp_path):
    assert _who_answers(tmp_path, _system(extra=({"name": "uart1", "kind": "apb_uart", "slot": 4, "irq": 4},)), [0x40004000, 0x40005000]) == ["uart1", "error"]


@needs("cc")
@pytest.mark.parametrize("slot, base", [(1, 0x40001000), (5, 0x40005000)])
def test_the_header_compiles_to_the_expected_numbers(tmp_path, slot, base):
    (tmp_path / "address_map.h").write_text(soc_outputs.lower(_system(timer_slot=slot), "address_map.h"), encoding="utf-8")
    (tmp_path / "t.c").write_text(
        '#include "address_map.h"\n#include "address_map.h"\n#include <stdio.h>\n'
        'int main(void) { printf("%lx %lx %d %lx %lu", TIMER0_BASE, TIMER0_SIZE, TIMER0_IRQ, INTC0_BASE, SOC_CLOCK_SYS_HZ); return 0; }\n',
        encoding="utf-8")
    _run(["cc", "-std=c99", "-Wall", "-Wextra", "-Werror", "-o", "t", "t.c"], tmp_path)
    assert _run(["./t"], tmp_path) == f"{base:x} 1000 2 40003000 25000000"


def test_a_device_without_an_interrupt_gets_no_interrupt_constant():
    assert "INTC0_IRQ" not in soc_outputs.lower(_system(), "address_map.h")


def test_the_table_lists_every_device_and_every_hole():
    table = soc_outputs.lower(_system(timer_slot=5), "address_map.md")
    rows = re.findall(r"^\| `(0x\w+)` \| `(0x\w+)` \| (\S+)", table, re.M)
    assert rows == [("0x40000000", "0x40000FFF", "`uart0`"), ("0x40001000", "0x40001FFF", "nothing:"),
                    ("0x40002000", "0x40002FFF", "`gpio0`"), ("0x40003000", "0x40003FFF", "`intc0`"),
                    ("0x40004000", "0x40004FFF", "nothing:"), ("0x40005000", "0x40005FFF", "`timer0`"),
                    ("0x40006000", "0x4000FFFF", "nothing:")]


def test_two_builds_are_the_same_bytes_and_check_clean(tmp_path):
    for folder in ("a", "b"):
        soc_outputs.write(_system(), tmp_path / folder)
    names = sorted(p.name for p in (tmp_path / "a").iterdir())
    assert names == sorted(soc_outputs.outputs())
    assert all((tmp_path / "a" / n).read_bytes() == (tmp_path / "b" / n).read_bytes() for n in names)
    assert soc_outputs.differences(_system(), tmp_path / "a") == []


@pytest.mark.parametrize("name, old, new", [("address_map.h", "0x40001000", "0x40005000"), ("control_decode.v", "T_PSEL[1]", "T_PSEL[5]"),
                                            ("address_map.md", "`timer0`", "`timer1`")])
def test_one_stale_value_in_any_output_is_found(tmp_path, name, old, new):
    soc_outputs.write(_system(), tmp_path)
    text = (tmp_path / name).read_text(encoding="utf-8")
    assert old in text
    (tmp_path / name).write_text(text.replace(old, new, 1), encoding="utf-8")
    (problem,) = soc_outputs.differences(_system(), tmp_path)
    assert name in problem and new in problem


def test_a_missing_output_is_found(tmp_path):
    soc_outputs.write(_system(), tmp_path)
    (tmp_path / "control_decode.v").unlink()
    assert ["control_decode.v: missing"] == soc_outputs.differences(_system(), tmp_path)


def test_a_new_output_needs_no_change_to_the_others(tmp_path):
    with Registries.scoped():
        soc_outputs.register_output("devices.txt")(lambda system: f"{len(system.instances)}\n")
        soc_outputs.write(_system(), tmp_path)
        assert (tmp_path / "devices.txt").read_text() == "4\n"


def test_the_command_builds_checks_and_leaves_nothing_after_a_refusal(tmp_path):
    good, bad, out = tmp_path / "good.json", tmp_path / "bad.json", tmp_path / "out"
    good.write_text(_intent(), encoding="utf-8")
    bad.write_text(_intent(timer_slot=2), encoding="utf-8")
    refused = CliRunner().invoke(app, ["soc", "build", str(bad), "--out", str(out)])
    assert refused.exit_code == 1 and "gpio0" in refused.output and not out.exists()
    assert CliRunner().invoke(app, ["soc", "build", str(good), "--out", str(out)]).exit_code == 0
    assert CliRunner().invoke(app, ["soc", "check", str(good), str(out)]).exit_code == 0
    moved = tmp_path / "moved.json"
    moved.write_text(_intent(timer_slot=5), encoding="utf-8")
    stale = CliRunner().invoke(app, ["soc", "check", str(moved), str(out)])
    assert stale.exit_code == 1 and "address_map.h" in stale.output


def test_the_header_and_the_table_name_a_second_clock():
    plain = soc.System.model_validate_json((FIXTURES / "picorv32.resolved.json").read_text(encoding="utf-8"))
    uart, *others = plain.instances
    system = plain.model_copy(update={"clocks": {"sys": 25000000, "per": 16000000}, "instances": [uart.model_copy(update={"clock": "per"}), *others]})
    header, table = (soc_outputs.lower(system, name) for name in ("address_map.h", "address_map.md"))
    assert "/* apb_uart, on clock per */" in header and "/* apb_timer */" in header
    assert "#define SOC_CLOCK_PER_HZ 16000000UL" in header
    assert "`apb_uart`, on clock per |" in table and table.count("on clock") == 1
