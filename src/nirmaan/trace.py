"""Execution traces of a CPU and their comparison with a reference (M96, roadmap C0.1).

An ``Event`` is one architectural step of one hart: an instruction that retired, or a
trap. A trace is a file with one event on each line, in the order of the program,
whatever order the core executed in. ``compare`` checks the order of the trace
itself, then walks along the reference and stops at the first difference, because
everything after it may only be its consequence.

``check_bus`` compares the retired stores with the writes seen outside the core: a
store that was killed must not reach the bus, and the trace alone cannot show that it
did. See docs/TRACE.md.
"""

from __future__ import annotations

from collections.abc import Iterable, Sequence
from typing import Annotated, Any

from pydantic import BaseModel, BeforeValidator, ConfigDict, Field, PlainSerializer, ValidationError, model_validator

from nirmaan import strict_json

VERSION = 1
_ALL = (1 << 64) - 1


class TraceError(ValueError):
    """The text is not a trace."""


def _from_hex(value: Any) -> Any:
    if isinstance(value, int) and not isinstance(value, bool):
        return value
    if not isinstance(value, str) or not value.startswith("0x"):
        raise ValueError("this must be a hexadecimal number that starts with 0x")
    return int(value, 16)


def _word(largest: int) -> Any:
    return Annotated[int, Field(ge=0, le=largest), BeforeValidator(_from_hex), PlainSerializer(hex, return_type=str, when_used="json")]


Word = _word(_ALL)
Count = Annotated[int, Field(ge=0)]


class _Record(BaseModel):
    model_config = ConfigDict(frozen=True, extra="forbid", strict=True)


class Access(_Record):
    """The bytes of one aligned doubleword that a load or store touches. An access across two of them is two records."""

    write: bool
    address: Word  # a multiple of 8
    mask: _word(0xFF)  # bit n: the byte at address + n
    data: Word = 0  # of a write, each byte in its lane, 0 in the others; 0 for a read

    @model_validator(mode="after")
    def _consistent(self) -> Access:
        if self.address % 8 or not self.mask:
            raise ValueError("the address must be a multiple of 8, and the mask must name a byte")
        if self.data & ~(lanes(self.mask) if self.write else 0):
            raise ValueError("data stands in a byte that is not written")
        return self


class Register(_Record):
    name: Annotated[str, Field(pattern=r"^([xf]([1-9]|[12][0-9]|3[01])|f0)$")]  # x0 is never written
    value: Word


class Csr(_Record):
    number: _word(0xFFF)
    value: Word


class Trap(_Record):
    cause: Word  # as in mcause, without its interrupt bit
    interrupt: bool = False
    value: Word = 0  # as in mtval


class Event(_Record):
    hart: Count = 0
    index: Count  # 0, 1, 2 and so on, without a gap
    cycle: Count
    lane: Count  # the older of two events in one cycle has the lower lane
    pc: Word
    instruction: _word(0xFFFFFFFF)
    next_pc: Word | None = None  # None: not known, in a reference only
    privilege: Annotated[int, Field(ge=0, le=3)] = 3
    trap: Trap | None = None  # the instruction did not retire
    register_write: Register | None = None
    csrs: tuple[Csr, ...] = ()
    memory: tuple[Access, ...] = ()


class BusWrite(_Record):
    """A write that left the core, as the memory system saw it."""

    cycle: Count
    access: Access


def lanes(mask: int) -> int:
    """The bits of the bytes a mask names."""
    return sum(0xFF << (8 * n) for n in range(8) if mask >> n & 1)


def access(address: int, size: int, data: int | None = None) -> tuple[Access, ...]:
    """The records of a load, or with ``data`` of a store, of ``size`` bytes at any address."""
    parts = []
    for base in range(address & ~7, address + size, 8):
        shift = address - base  # negative in the second doubleword
        mask = _shift((1 << size) - 1, shift) & 0xFF
        moved = 0 if data is None else _shift(data, 8 * shift) & lanes(mask)
        parts.append(Access(write=data is not None, address=base, mask=mask, data=moved))
    return tuple(parts)


def _shift(value: int, by: int) -> int:
    return value << by if by >= 0 else value >> -by


# --- Files ------------------------------------------------------------------------------------------


def dumps(records: Iterable[Event] | Iterable[BusWrite]) -> str:
    return "".join(r.model_dump_json(exclude_defaults=True) + "\n" for r in records)


def loads(text: str) -> list[Event]:
    return _loads(text, Event)


def loads_bus(text: str) -> list[BusWrite]:
    return _loads(text, BusWrite)


def _loads(text: str, kind: type[_Record]) -> list[Any]:
    records = []
    for number, line in enumerate(text.splitlines(), 1):
        try:
            strict_json.loads(line)  # refuses a name written twice, which pydantic does not
            records.append(kind.model_validate_json(line))
        except ValidationError as exc:
            first = exc.errors()[0]
            raise TraceError(f"line {number}: {'.'.join(map(str, first['loc'])) or 'event'}: {first['msg']}") from exc
        except ValueError as exc:
            raise TraceError(f"line {number}: {exc}") from exc
    return records


# --- Comparison -------------------------------------------------------------------------------------

_COMPARED = ("pc", "instruction", "privilege", "trap", "register_write", "csrs", "memory", "next_pc")


def check_order(events: Sequence[Event], width: int = 2) -> str | None:
    """What is wrong with the trace by itself, or None. ``width`` is the number of lanes that can retire in a cycle."""
    last: Event | None = None
    for event in events:
        here = f"event {event.index} (hart {event.hart}, cycle {event.cycle}, lane {event.lane}, pc {event.pc:#x})"
        if last is None:
            if event.index:
                return f"{here}: the first event must have index 0"
            first_lane = True
        else:
            if event.hart != last.hart:
                return f"{here}: a trace holds one hart, and this one began with hart {last.hart}"
            if event.index != last.index + 1:
                return f"{here}: event {last.index + 1} is missing"
            if event.cycle < last.cycle:
                return f"{here}: it is older than the event before it, in cycle {last.cycle}"
            first_lane = event.cycle != last.cycle
            if last.next_pc is not None and event.pc != last.next_pc:
                return f"{here}: the event before it leads to {last.next_pc:#x}"
        if event.lane != (0 if first_lane or last is None else last.lane + 1) or event.lane >= width:
            return f"{here}: the lanes of a cycle are used from 0 on, in the order of the program, and there are {width}"
        if event.trap and (event.register_write or any(a.write for a in event.memory)):
            return f"{here}: an instruction that traps writes no register and no memory"
        last = event
    return None


def compare(device: Sequence[Event], reference: Sequence[Event], width: int = 2, ignored_csrs: frozenset[int] = frozenset()) -> str | None:
    """The first difference between a device and its reference, or None. Cycles and lanes are the device's own.

    ``ignored_csrs`` names registers that may differ, such as counters. Name each one for a reason: a difference in them
    is no longer seen.
    """
    if not reference:
        return "the reference is empty, so nothing would be compared"
    if problem := check_order(device, width):
        return problem
    for n, wanted in enumerate(reference):
        if n == len(device):
            return f"event {n}: missing at the end; the reference has {_place(wanted)}"
        got = device[n]
        if _place(got) != _place(wanted):
            if n + 1 < len(reference) and _place(got) == _place(reference[n + 1]):
                return f"event {n}: missing; the reference has {_place(wanted)}, the device goes on with {_place(got)}"
            if n + 1 < len(device) and _place(device[n + 1]) == _place(wanted):
                return f"event {n}: one too many; the device has {_place(got)}, the reference goes on with {_place(wanted)}"
        for field in _COMPARED:
            a, b = getattr(got, field), getattr(wanted, field)
            if field == "csrs":
                a, b = (tuple(c for c in found if c.number not in ignored_csrs) for found in (a, b))
            if a != b and not (field == "next_pc" and b is None):
                return f"event {n} ({_place(wanted)}): {field} is {_show(a)}, the reference has {_show(b)}"
    if len(device) > len(reference):
        return f"event {len(reference)}: one too many; the reference has ended, the device goes on with {_place(device[len(reference)])}"
    return None


def check_bus(events: Iterable[Event], writes: Sequence[BusWrite]) -> str | None:
    """The first difference between the stores that retired and the writes that left the core, in order, or None."""
    stores = [(e, a) for e in events for a in e.memory if a.write]
    for n, write in enumerate(writes):
        seen = f"write {n} on the bus (cycle {write.cycle}, {_show(write.access)})"
        if n == len(stores):
            return f"{seen}: no store that retired made it"
        event, store = stores[n]
        if write.access != store:
            return f"{seen}: the next store that retired is event {event.index} ({_place(event)}) with {_show(store)}"
    if len(writes) < len(stores):
        event, store = stores[len(writes)]
        return f"event {event.index} ({_place(event)}): its store, {_show(store)}, never reached the bus"
    return None


def until_store(events: Sequence[Event], address: int) -> list[Event]:
    """The trace up to and with the first store to the doubleword at ``address``, which is how a test program ends."""
    for n, event in enumerate(events):
        if any(a.write and a.address == address & ~7 for a in event.memory):
            return list(events[: n + 1])
    raise TraceError(f"no store to {address:#x}: the program did not reach its end")


def _place(event: Event) -> str:
    return f"pc {event.pc:#x}, instruction {event.instruction:#010x}"


def _show(value: Any) -> str:
    if isinstance(value, int):
        return hex(value)
    if isinstance(value, tuple):
        return "[" + ", ".join(map(_show, value)) + "]"
    return value.model_dump_json() if isinstance(value, BaseModel) else "nothing"
