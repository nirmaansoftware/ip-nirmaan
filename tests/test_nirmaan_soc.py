"""From system intent to resolved addresses (M95, roadmap G1.1): deterministic, or refused with every reason."""

import copy
import json
from pathlib import Path

import pytest

from nirmaan import soc

ROOT = Path(__file__).resolve().parents[1]
PLAN = ROOT / "docs/technical-roadmap"
SNAPSHOTS = ROOT / "tests/fixtures/soc"

#: Worked out by hand from the roadmap's address rules, not by the resolver.
EXPECTED = {
    "picorv32": {"uart0": (0x40000000, 1), "timer0": (0x40001000, 2), "gpio0": (0x40002000, 3), "intc0": (0x40003000, None)},
    "serv": {"uart0": (0x40000000, 1), "timer0": (0x40001000, 2), "gpio0": (0x40002000, 3), "intc0": (0x40003000, None),
             "uart1": (0x40004000, 4)},
}


def _intent(name: str = "picorv32") -> dict:
    return json.loads((PLAN / f"{name}.json").read_text(encoding="utf-8"))


def _resolve(intent: dict) -> soc.System:
    return soc.resolve(soc.loads(json.dumps(intent)))


def _refused(intent: dict) -> str:
    with pytest.raises(soc.IntentError) as caught:
        _resolve(intent)
    return str(caught.value)


@pytest.mark.parametrize("name", EXPECTED)
def test_addresses_and_interrupts_of_both_fixtures(name):
    system = _resolve(_intent(name))
    assert {i.path: (i.base, i.irq) for i in system.instances} == {f"control.{k}": v for k, v in EXPECTED[name].items()}
    assert all(i.end - i.base == 0x1000 for i in system.instances)


@pytest.mark.parametrize("name", EXPECTED)
def test_the_resolved_system_is_the_committed_snapshot(name):
    assert _resolve(_intent(name)).text() == (SNAPSHOTS / f"{name}.resolved.json").read_text(encoding="utf-8")


def test_the_order_of_object_keys_does_not_matter_and_that_of_devices_does():
    intent = _intent()
    assert _resolve(dict(reversed(intent.items()))).text() == _resolve(intent).text()
    swapped = copy.deepcopy(intent)
    swapped["control"]["devices"].reverse()
    assert _resolve(swapped).intent_sha256 != _resolve(intent).intent_sha256


def test_moving_the_timer_moves_nothing_else():
    intent = _intent()
    intent["control"]["devices"][1]["slot"] = 5
    before, after = ({i.path: i.base for i in _resolve(x).instances} for x in (_intent(), intent))
    assert after.pop("control.timer0") == 0x40005000 and before.pop("control.timer0") == 0x40001000
    assert after == before


def _set(path: str, value: object):
    def edit(intent: dict) -> None:
        *parents, last = [int(p) if p.isdigit() else p for p in path.split(".")]
        for p in parents:
            intent = intent[p]
        intent[last] = value
    return edit


def _drop(path: str):
    def edit(intent: dict) -> None:
        *parents, last = [int(p) if p.isdigit() else p for p in path.split(".")]
        for p in parents:
            intent = intent[p]
        del intent[last]
    return edit


@pytest.mark.parametrize("edit, words", [
    (_set("control.devices.2.slot", 1), ["devices[1]", "timer0", "devices[2]", "gpio0", "slot 1"]),
    (_set("control.devices.2.irq", 2), ["devices[1]", "timer0", "devices[2]", "gpio0", "irq 2"]),
    (_set("control.devices.1.slot", 16), ["devices[1].slot", "timer0", "16"]),
    (_set("control.devices.1.slot", -1), ["devices[1].slot", "timer0", "-1"]),
    (_set("control.devices.1.irq", 0), ["devices[1].irq", "timer0", "0"]),
    (_set("control.devices.1.irq", 32), ["devices[1].irq", "timer0", "32"]),
    (_set("control.devices.1.name", "uart0"), ["devices[0]", "devices[1]", "uart0"]),
    (_set("control.devices.1.name", "timer 0"), ["devices[1].name", "timer 0"]),
    (_set("control.devices.1.name", "soc_control"), ["devices[1].name", "soc_control"]),
    (_set("control.devices.1.kind", "apb_clock"), ["devices[1].kind", "apb_clock"]),
    (_set("control.devices.1.slot", True), ["devices[1].slot", "True"]),
    (_set("control.devices.1.slot", 1.0), ["devices[1].slot", "1.0"]),
    (_set("control.devices.1.colour", "red"), ["devices[1].colour"]),
    (_drop("control.devices.1.slot"), ["devices[1].slot"]),
    (_drop("control.devices.1.irq"), ["devices[1].irq", "timer0"]),
    (_drop("control.devices.3"), ["interrupt controller"]),
    (_set("control.devices.3.output", "led"), ["devices[3].output", "led"]),
    (_set("control.devices.3.irq", 5), ["devices[3].irq", "intc0"]),
    (_set("control.devices", []), ["control.devices"]),
    (_drop("clocks.sys"), ["control.clock", "sys"]),
    (_set("clocks.sys.hz", 0), ["clocks.sys.hz", "0"]),
    (_set("cpu", "m0"), ["cpu", "m0"]),
    (_set("preset", "mcu64"), ["preset", "mcu64"]),
    (_set("schema", 2), ["schema", "2"]),
    (_set("schema", True), ["schema", "True"]),
    (_set("control.base", 0x40000800), ["control.base", "0x40000800"]),
    (_set("control.base", 0xFFFF8000), ["control", "32-bit"]),
    (_set("control.slot_bytes", 3000), ["control.slot_bytes", "3000"]),
    (_set("control.slot_bytes", 2048), ["control.slot_bytes", "4096"]),
    (_set("control.size", 0x10800), ["control.size"]),
    (_set("control.bridge.timeout_cycles", 0), ["control.bridge.timeout_cycles", "control.decoder.timeout_cycles", "wait for ever"]),
    (_set("control.decoder.timeout_cycles", 9), ["control.bridge.timeout_cycles", "control.decoder.timeout_cycles", "one"]),
    (_set("control.bridge.timeout_cycles", -1), ["control.bridge.timeout_cycles", "-1"]),
    (_set("control.bridge.kind", "ahb"), ["control.bridge.kind", "ahb"]),
], ids=lambda x: "" if callable(x) else "-".join(x)[:40])
def test_an_invalid_edit_is_refused_and_named(edit, words):
    intent = _intent()
    edit(intent)
    message = _refused(intent)
    assert all(w in message for w in words), message


def test_a_slot_beyond_what_the_decoder_takes_is_refused():
    intent = _intent()
    intent["control"]["size"] = 0x40000
    intent["control"]["devices"][1]["slot"] = 32
    assert "devices[1].slot (timer0): 32" in _refused(intent)


def test_every_problem_is_listed_at_once():
    intent = _intent()
    intent["cpu"] = "m0"
    intent["control"]["devices"][2]["slot"] = 1
    message = _refused(intent)
    assert "m0" in message and "gpio0" in message


def test_a_key_written_twice_is_refused():
    text = json.dumps(_intent()).replace('"slot": 1,', '"slot": 5, "slot": 1,')
    with pytest.raises(soc.IntentError, match="slot"):
        soc.loads(text)


def test_a_new_kind_of_device_needs_no_change_to_the_resolver():
    intent = _intent()
    intent["control"]["devices"].append({"name": "adc0", "kind": "sample_adc", "slot": 7, "irq": 9})
    assert "sample_adc" in _refused(intent)
    from nirmaan.registry import Registries
    with Registries.scoped():
        soc.register_device("sample_adc", soc.DeviceKind(bytes=4096, interrupts=True))
        assert _resolve(intent).instances[-1].base == 0x40007000


def test_a_new_cpu_needs_no_change_to_the_resolver():
    intent = _intent() | {"cpu": "own_core"}
    assert "own_core" in _refused(intent)
    from nirmaan.registry import Registries
    with Registries.scoped():
        soc.register_cpu("own_core")
        assert _resolve(intent).cpu == "own_core"
    assert "own_core" in _refused(intent)


def test_revisions_are_carried_and_a_missing_one_is_left_open():
    system = soc.resolve(soc.loads(json.dumps(_intent())), revisions={"apb_timer": "r7"})
    found = {i.kind: i.revision for i in system.instances}
    assert found["apb_timer"] == "r7" and found["apb_uart"] is None


# --- A second clock ---------------------------------------------------------------------------------


def _two_clocks() -> dict:
    intent = _intent()
    intent["preset"] = "mcu32-dma-sim"
    intent["clocks"]["per"] = {"hz": 16000000}
    intent["control"]["devices"][0]["clock"] = "per"
    intent["control"]["devices"].append({"name": "dma0", "kind": "axi_dma", "slot": 8, "irq": 8})
    return intent


def test_a_device_on_a_second_clock_changes_no_address():
    system, plain = _resolve(_two_clocks()), _resolve(_intent())
    assert {i.path: i.clock for i in system.instances} == {
        "control.uart0": "per", "control.timer0": "sys", "control.gpio0": "sys", "control.intc0": "sys", "control.dma0": "sys"}
    assert [(i.path, i.base, i.irq) for i in system.instances][:4] == [(i.path, i.base, i.irq) for i in plain.instances]
    assert system.clocks == {"sys": 25000000, "per": 16000000}


@pytest.mark.parametrize("edit, words", [
    (_set("control.devices.0.clock", "usb"), ["devices[0].clock", "uart0", "usb"]),
    (_set("control.devices.3.clock", "per"), ["devices[3].clock", "intc0", "per"]),
    (_set("control.devices.4.clock", "per"), ["devices[4].clock", "dma0", "per"]),
    (_set("control.devices.0.clock", 5), ["devices[0].clock", "uart0", "5"]),
    (_set("preset", "mcu32-sim"), ["per, sys", "mcu32-sim"]),
], ids=lambda x: "" if callable(x) else x[0])
def test_a_clock_that_cannot_be_is_refused(edit, words):
    intent = _two_clocks()
    edit(intent)
    message = _refused(intent)
    assert all(w in message for w in words), message


def test_a_third_clock_is_one_too_many():
    intent = _two_clocks()
    intent["clocks"]["usb"] = {"hz": 48000000}
    _resolve(intent)  # named, and used by nobody
    intent["control"]["devices"][1]["clock"] = "usb"
    assert "per, sys, usb" in _refused(intent)
