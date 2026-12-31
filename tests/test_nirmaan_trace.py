"""Traces of a CPU against a reference (M96, roadmap C0.1): the loader, the order of the lanes, and every way to differ."""

import hashlib
import random
import re
import struct
from pathlib import Path

import pytest
from typer.testing import CliRunner

import rv64_model
from nirmaan import elf, trace
from nirmaan.cli import app
from nirmaan.integrations import spike

FIXTURE = Path(__file__).parent / "fixtures/rv64"
ELF = (FIXTURE / "steps.elf").read_bytes()
LOG = (FIXTURE / "steps.spike.log").read_text(encoding="utf-8")
PROGRAM = elf.load(ELF)
REFERENCE = trace.until_store(spike.parse(LOG, PROGRAM.entry), PROGRAM.symbols["tohost"])
DEVICE, BUS = rv64_model.run(PROGRAM)
TCONTROL = frozenset({0x7A5})  # Spike writes it on mret; it belongs to the debug triggers, which the program does not use


def differs(events) -> str | None:
    return trace.compare(events, REFERENCE, ignored_csrs=TCONTROL)


def renumbered(events):
    return [e.model_copy(update={"index": n}) for n, e in enumerate(events)]


def find(**wanted) -> int:
    """Index of the first event whose fields are the wanted ones."""
    return next(n for n, e in enumerate(DEVICE) if all(getattr(e, k) == v for k, v in wanted.items()))


def changed(n: int, **fields):
    return [*DEVICE[:n], DEVICE[n].model_copy(update=fields), *DEVICE[n + 1 :]]


def one_lane(events):
    """The same trace with every event in its own cycle, so that an edit in it can only be found by the comparison."""
    return [e.model_copy(update={"index": n, "cycle": n, "lane": 0}) for n, e in enumerate(events)]


# --- The program and its reference ------------------------------------------------------------------


def test_the_log_belongs_to_the_program():
    assert hashlib.sha256(ELF).hexdigest() in (FIXTURE / "README.md").read_text(encoding="utf-8")


@pytest.mark.parametrize("seed", range(20))
def test_two_lanes_agree_with_the_reference(seed):
    events, bus = rv64_model.run(PROGRAM, seed=seed)
    assert {e.lane for e in events} == {0, 1}
    assert differs(events) is None
    assert trace.check_bus(events, bus) is None


def test_the_program_has_every_kind_of_event():
    assert len(REFERENCE) == 139
    assert [e.trap.cause for e in REFERENCE if e.trap] == [11, 3, 2]
    assert [e.trap.value for e in REFERENCE if e.trap] == [0, 0x800001DC, 0xFFFFFFFF]
    sizes = {(a.write, a.mask.bit_count()) for e in REFERENCE for a in e.memory}
    assert sizes == {(w, n) for w in (False, True) for n in (1, 2, 4, 8)}
    assert PROGRAM.symbols["device"] not in {a.address for e in REFERENCE for a in e.memory}  # on the wrong path only


def test_a_register_the_core_does_not_have_must_be_named():
    assert "0x7a5" in trace.compare(DEVICE, REFERENCE)


# --- What must be refused, each by itself -----------------------------------------------------------


def test_a_missing_event_is_found():
    n = find(pc=PROGRAM.symbols["target"])
    without = [*DEVICE[:n], *DEVICE[n + 1 :]]
    assert f"event {n} is missing" in differs(without)
    # A core that numbers what it wrote hides the gap; then the next pc of the event before it tells.
    assert "leads to 0x800000ac" in differs(one_lane(without))
    # With no next pc either, only the reference knows.
    blind = [e.model_copy(update={"next_pc": None}) for e in one_lane(without)]
    assert differs(blind).startswith("event 0 ") and "next_pc is nothing" in differs(blind)
    unknown = [e.model_copy(update={"next_pc": None}) for e in REFERENCE]
    assert f"event {n}: missing; the reference has pc 0x800000ac" in trace.compare(blind, unknown, ignored_csrs=TCONTROL)


def test_a_missing_last_event_is_found():
    assert "event 138: missing at the end" in differs(DEVICE[:-1])


def test_an_event_too_many_is_found():
    n = find(pc=PROGRAM.symbols["target"])
    twice = one_lane([*DEVICE[:n], DEVICE[n], *DEVICE[n:]])
    unknown = [e.model_copy(update={"next_pc": None}) for e in twice]
    assert "leads to" in differs(twice)
    reference = [e.model_copy(update={"next_pc": None}) for e in REFERENCE]
    assert trace.compare(unknown, reference, ignored_csrs=TCONTROL).startswith(f"event {n + 1}: one too many")
    more = DEVICE[-1].model_copy(update={"index": 139, "cycle": 999, "lane": 0, "pc": DEVICE[-1].next_pc})
    assert "event 139: one too many; the reference has ended" in differs([*DEVICE, more])


@pytest.mark.parametrize("bit", [0, 31, 32, 63])
def test_a_wrong_register_value_is_found(bit):
    n = find(pc=PROGRAM.symbols["target"])
    good = DEVICE[n].register_write
    assert (good.name, good.value) == ("x8", 11)
    message = differs(changed(n, register_write=good.model_copy(update={"value": good.value ^ 1 << bit})))
    assert message.startswith(f"event {n} (pc 0x800000ac") and "register_write" in message


@pytest.mark.parametrize("fields", [
    {"register_write": trace.Register(name="x9", value=11)}, {"register_write": None}, {"instruction": 0x13},
    {"privilege": 0}, {"csrs": (trace.Csr(number=0x300, value=0),)}, {"memory": trace.access(0x80000240, 8)}])
def test_every_other_wrong_field_is_found(fields):
    n = find(pc=PROGRAM.symbols["target"])
    assert next(iter(fields)) in differs(changed(n, **fields))


def test_a_wrong_trap_is_found():
    n = next(n for n, e in enumerate(DEVICE) if e.trap)
    assert "trap is" in differs(changed(n, trap=trace.Trap(cause=8)))
    assert "trap is nothing" in differs(changed(n, trap=None))


def test_a_killed_store_that_reaches_the_bus_is_found():
    """The store behind the taken branch. The trace stays right, so only the bus can tell."""
    killed = trace.access(PROGRAM.symbols["device"], 8, 10)[0]
    bus = [trace.BusWrite(cycle=1, access=killed), *BUS]
    assert differs(DEVICE) is None
    message = trace.check_bus(DEVICE, bus)
    assert message.startswith("write 0 on the bus (cycle 1") and '"0x80000280"' in message
    assert "no store that retired made it" in trace.check_bus(DEVICE, [*BUS, trace.BusWrite(cycle=999, access=killed)])


def test_a_killed_store_that_retires_is_found():
    n = find(pc=PROGRAM.symbols["target"])
    branch = DEVICE[n - 1]
    store = trace.Event(index=n, cycle=branch.cycle + 1, lane=0, pc=branch.pc + 4, instruction=0x0074B023,
                        memory=trace.access(PROGRAM.symbols["device"], 8, 10))
    assert "leads to 0x800000ac" in differs(renumbered([*DEVICE[:n], store, *DEVICE[n:]]))


def test_a_store_that_never_leaves_or_changes_is_found():
    assert "never reached the bus" in trace.check_bus(DEVICE, BUS[:-1])
    first = BUS[0].access
    wrong = trace.BusWrite(cycle=BUS[0].cycle, access=first.model_copy(update={"data": first.data ^ 1}))
    assert "the next store that retired is event" in trace.check_bus(DEVICE, [wrong, *BUS[1:]])
    assert "the next store that retired" in trace.check_bus(DEVICE, [BUS[1], BUS[0], *BUS[2:]])


def test_an_empty_reference_compares_nothing():
    assert "empty" in trace.compare([], [])


# --- The order of the lanes -------------------------------------------------------------------------


def pair(**second):
    base = {"index": 0, "cycle": 5, "lane": 0, "pc": 0x100, "instruction": 0x13, "next_pc": 0x104}
    return [trace.Event(**base), trace.Event(**base | {"index": 1, "lane": 1, "pc": 0x104, "next_pc": 0x108} | second)]


def test_the_order_of_a_good_pair():
    assert trace.check_order(pair()) is None
    assert trace.check_order(pair(cycle=6, lane=0)) is None


@pytest.mark.parametrize("second, reason", [
    ({"lane": 0}, "lanes"), ({"cycle": 6}, "lanes"), ({"lane": 2}, "lanes"), ({"cycle": 4, "lane": 0}, "older"),
    ({"index": 2}, "event 1 is missing"), ({"index": 0}, "event 1 is missing"), ({"hart": 1}, "one hart"), ({"pc": 0x108}, "leads to 0x104"),
    ({"trap": trace.Trap(cause=5), "register_write": trace.Register(name="x1", value=1)}, "traps"),
    ({"trap": trace.Trap(cause=7), "memory": trace.access(0, 8, 1)}, "traps")])
def test_a_wrong_order_is_refused(second, reason):
    assert reason in trace.check_order(pair(**second))


def test_lanes_need_a_core_that_has_them():
    assert "there are 1" in trace.check_order(pair(), width=1)
    assert "index 0" in trace.check_order(pair()[1:])


# --- Records and files ------------------------------------------------------------------------------


def test_a_trace_is_the_same_after_a_file():
    assert trace.loads(trace.dumps(DEVICE)) == DEVICE
    assert trace.loads(trace.dumps(REFERENCE)) == REFERENCE
    assert trace.loads_bus(trace.dumps(BUS)) == BUS


@pytest.mark.parametrize("line, reason", [
    ("{", "line 1"), ("[]", "line 1"), ('{"index":0,"index":1}', "written twice"),
    ('{"index":0,"cycle":0,"lane":0,"pc":"100","instruction":"0x13"}', "pc: "),
    ('{"index":0,"cycle":0,"lane":0,"pc":"0x1ffffffffffffffff","instruction":"0x13"}', "pc: "),
    ('{"index":0,"cycle":0,"lane":0,"pc":"0x0"}', "instruction: "),
    ('{"index":0,"cycle":0,"lane":0,"pc":"0x0","instruction":"0x13","colour":1}', "colour: "),
    ('{"index":0,"cycle":0,"lane":0,"pc":"0x0","instruction":"0x13","register_write":{"name":"x0","value":"0x0"}}', "name: ")])
def test_a_line_that_is_no_event_is_refused(line, reason):
    with pytest.raises(trace.TraceError, match=re.escape(reason)):
        trace.loads(line)


@pytest.mark.parametrize("fields", [{"address": 4, "mask": 1}, {"address": 0, "mask": 0}, {"address": 0, "mask": 1, "data": 0x100},
                                    {"address": 0, "mask": 1, "data": 1, "write": False}])
def test_an_access_that_contradicts_itself_is_refused(fields):
    with pytest.raises(ValueError):
        trace.Access(**{"write": True} | fields)


def test_accesses_of_every_size_at_every_address():
    """Each byte lands in its own place, also where an access crosses a doubleword."""
    dice = random.Random(1)
    for at in range(16):
        for size in (1, 2, 4, 8):
            data = dice.randbytes(size)
            found = {}
            for part in trace.access(0x1000 + at, size, int.from_bytes(data, "little")):
                found |= {part.address + n: part.data >> 8 * n & 0xFF for n in range(8) if part.mask >> n & 1}
            assert found == {0x1000 + at + n: byte for n, byte in enumerate(data)}


def test_the_end_of_a_program():
    end = PROGRAM.symbols["tohost"]
    assert trace.until_store([*DEVICE, DEVICE[0]], end) == DEVICE
    with pytest.raises(trace.TraceError, match="did not reach its end"):
        trace.until_store(DEVICE[:-1], end)


# --- Spike's log ------------------------------------------------------------------------------------


@pytest.mark.parametrize("line, reason", [
    ("core   0: 3 0x0000000080000000 (0x00000093) x1  0x0000000000000000 vl 0x4", "is not understood"),
    ("core   0: exception trap_unheard_of, epc 0x0000000080000000", "is not known"),
    ("core   0: 3 0x0000000080000000 (0x00008188) x10 0x0000000000000000 mem 0x0000000080000000", "size of the load"),
    ("core   0: 3 0x0000000080000000 (0x00000093) x1  0x0000000000000000\ncore   1: 3 0x0000000080000000 (0x00000093)", "more than one hart"),
    ("core   0: 3 0x0000000080000004 (0x00000093)", "never reaches")])
def test_a_log_that_is_not_understood_is_refused(line, reason):
    with pytest.raises(trace.TraceError, match=reason):
        spike.parse(line, 0x80000000)


@pytest.mark.parametrize("word, register, size", [("4188", "x10", 4), ("4502", "x10", 4), ("2188", "f10", 8), ("2502", "f10", 8),  # c.lw c.lwsp c.fld c.fldsp
                                                  ("6188", "x10", 8), ("6502", "x10", 8), ("6188", "f10", 4), ("6502", "f10", 4)])  # c.ld c.ldsp c.flw c.flwsp
def test_a_load_of_16_bits_has_its_size(word, register, size):
    line = f"core   0: 3 0x0000000080000000 (0x{word}) {register} 0x0000000000000000 mem 0x0000000080000008"
    assert spike.parse(line, 0x80000000)[0].memory == trace.access(0x80000008, size)


def test_an_interrupt_in_the_log_has_no_instruction():
    log = ("core   0: 0x0000000080000000 (0x00000093) li ra, 0\ncore   0: 3 0x0000000080000000 (0x00000093) x1  0x0000000000000000\n"
           "core   0: exception interrupt #7, epc 0x0000000080000004\n")
    event = spike.parse(log, 0x80000000)[1]
    assert (event.pc, event.instruction, event.trap) == (0x80000004, 0, trace.Trap(cause=7, interrupt=True))


# --- The loader -------------------------------------------------------------------------------------


def test_the_memory_of_the_program():
    image = PROGRAM.image(0x80000000, 0x1000)
    assert len(image) == 0x1000 and not any(image[0x308:])
    assert image[0x240:0x248] == (7).to_bytes(8, "little")
    words = elf.readmemh(image).split()
    assert len(words) == 0x200 and words[0x48] == f"{7:016x}" and words[0x50] == "5" * 16
    assert b"".join(int(w, 16).to_bytes(8, "little") for w in words) == image


@pytest.mark.parametrize("at, new, reason", [
    (0, b"\0", "not an ELF"), (4, b"\1", "32 bits"), (5, b"\2", "little-endian"), (16, b"\3", "linked executable"), (18, b"\x3e", "machine 62"),
    (24, struct.pack("<Q", 0x1000), "in no segment")])
def test_a_program_it_cannot_run_is_refused(at, new, reason):
    with pytest.raises(elf.ElfError, match=reason):
        elf.load(ELF[:at] + new + ELF[at + len(new) :])


@pytest.mark.parametrize("length", [3, 20, 70, 0x1000, len(ELF) - 1])
def test_a_file_that_is_cut_off_is_refused(length):
    with pytest.raises(elf.ElfError):
        elf.load(ELF[:length])


def test_a_segment_outside_the_memory_is_refused():
    for base, size in ((0x80000000, 0x100), (0x80000100, 0x1000), (0, 0x1000)):
        with pytest.raises(elf.ElfError, match="outside the memory"):
            PROGRAM.image(base, size)


def test_segments_that_overlap_are_refused():
    header = lambda address: struct.pack("<2I6Q", 1, 7, 0, address, address, 64, 64, 8)  # noqa: E731
    head = b"\x7fELF\2\1\1" + bytes(9) + struct.pack("<HHI3Q I6H", 2, 243, 1, 0x100, 64, 0, 0, 64, 56, 2, 64, 0, 0)
    with pytest.raises(elf.ElfError, match="overlap"):
        elf.load(head + header(0x100) + header(0x120))
    assert elf.load(head + header(0x100) + header(0x140)).entry == 0x100


# --- The command ------------------------------------------------------------------------------------


def test_the_commands(tmp_path):
    call = lambda *args: CliRunner().invoke(app, ["trace", *map(str, args)])  # noqa: E731
    reference, device, bus, image = (tmp_path / n for n in ("reference.jsonl", "device.jsonl", "bus.jsonl", "memory.hex"))
    program = FIXTURE / "steps.elf"
    assert call("reference", FIXTURE / "steps.spike.log", "--elf", program, "--out", reference).exit_code == 0
    assert trace.loads(reference.read_text()) == REFERENCE
    assert call("image", program, "--base", "0x80000000", "--size", "0x1000", "--out", image).exit_code == 0
    assert image.read_text() == elf.readmemh(PROGRAM.image(0x80000000, 0x1000))
    device.write_text(trace.dumps(DEVICE))
    bus.write_text(trace.dumps(BUS))
    good = call("compare", device, reference, "--bus", bus, "--ignore-csr", "0x7a5")
    assert good.exit_code == 0 and "139 events" in good.output
    assert call("compare", device, reference).exit_code == 1
    bus.write_text(trace.dumps(BUS[1:]))
    assert call("compare", device, reference, "--bus", bus, "--ignore-csr", "0x7a5").exit_code == 1
    device.write_text("nonsense")
    assert call("compare", device, reference).exit_code == 1
    assert call("image", FIXTURE / "steps.S", "--base", "0", "--size", "8", "--out", image).exit_code == 1
