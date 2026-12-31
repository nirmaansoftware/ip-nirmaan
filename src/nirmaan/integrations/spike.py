"""Reading the log of Spike, the reference simulator of RISC-V, as a trace (M96, roadmap C0.1).

Spike runs apart from this package, with ``-l --log-commits``; docs/TRACE.md has the
command and the pinned revision. The log is text, so it can be kept and read where
Spike is not installed.
"""

from __future__ import annotations

import re

from nirmaan.trace import Access, Csr, Event, Register, TraceError, Trap, access

_FETCH = re.compile(r"core +(\d+): 0x([0-9a-f]+) \(0x([0-9a-f]+)\)")
_COMMIT = re.compile(r"core +(\d+): ([0-3]) 0x([0-9a-f]+) \(0x([0-9a-f]+)\)(.*)")
_TRAP = re.compile(r"core +(\d+): exception (?:trap_(\w+)|interrupt #(\d+)), epc 0x([0-9a-f]+)")
_VALUE = re.compile(r"core +\d+: +tval 0x([0-9a-f]+)")
_EFFECT = re.compile(r" (?:([xf]\d+) +0x([0-9a-f]+)|c(\d+)_\w+ 0x([0-9a-f]+)|mem 0x([0-9a-f]+)(?: 0x([0-9a-f]+))?)(?= |$)")

_CAUSES = {name: cause for cause, name in {
    0: "instruction_address_misaligned", 1: "instruction_access_fault", 2: "illegal_instruction", 3: "breakpoint",
    4: "load_address_misaligned", 5: "load_access_fault", 6: "store_address_misaligned", 7: "store_access_fault",
    8: "user_ecall", 9: "supervisor_ecall", 11: "machine_ecall", 12: "instruction_page_fault", 13: "load_page_fault",
    15: "store_page_fault"}.items()}
_SIZED_BY_FUNCT3 = (0x03, 0x07, 0x2F)  # loads, loads of floating point, atomics


def parse(log: str, entry: int) -> list[Event]:
    """The events from the first instruction at ``entry`` on; what the boot ROM of Spike does before it is left out.

    Cycles and lanes mean nothing here: each event has its own cycle. A trap's own writes to mcause, mepc and the like
    are not in the log; the ``trap`` of the event stands for them. ``next_pc`` of the last event is not known.
    """
    events: list[dict] = []
    fetched, privilege = (0, 0), 3
    for number, line in enumerate(log.splitlines(), 1):
        if match := _VALUE.fullmatch(line):
            if events and events[-1]["trap"]:
                events[-1]["trap"] = events[-1]["trap"].model_copy(update={"value": int(match[1], 16)})
            continue
        if match := _COMMIT.fullmatch(line):
            hart, privilege, pc, word = int(match[1]), int(match[2]), int(match[3], 16), int(match[4], 16)
            fields = {"instruction": word, "trap": None, **_effects(match[5], word, number)}
        elif match := _TRAP.fullmatch(line):
            hart, pc = int(match[1]), int(match[4], 16)
            if match[2] and match[2] not in _CAUSES:
                raise TraceError(f"line {number}: the trap {match[2]!r} is not known here")
            trap = Trap(cause=int(match[3]), interrupt=True) if match[3] else Trap(cause=_CAUSES[match[2]])
            fields = {"instruction": 0 if trap.interrupt or fetched[0] != pc else fetched[1], "trap": trap}
        else:
            if match := _FETCH.match(line):
                fetched = int(match[2], 16), int(match[3], 16)
            continue
        if not events and pc != entry:
            continue
        if events:
            if events[0]["hart"] != hart:
                raise TraceError(f"line {number}: the log has more than one hart")
            events[-1]["next_pc"] = pc
        events.append({"hart": hart, "index": len(events), "cycle": len(events), "lane": 0, "pc": pc, "privilege": privilege} | fields)
    if not events:
        raise TraceError(f"the log never reaches {entry:#x}")
    return [Event(**fields) for fields in events]


def _effects(text: str, instruction: int, number: int) -> dict:
    register, csrs, memory, at = None, [], [], 0
    while match := _EFFECT.match(text, at):
        at = match.end()
        name, value, csr, csr_value, address, data = match.groups()
        if name:
            register = Register(name=name, value=int(value, 16))
        elif csr:
            csrs.append(Csr(number=int(csr), value=int(csr_value, 16)))
        elif data:  # Spike writes as many digits as were stored
            memory += access(int(address, 16), len(data) // 2, int(data, 16))
        else:
            memory += _load(int(address, 16), instruction, number, register)
    if text[at:].strip():
        raise TraceError(f"line {number}: {text[at:].strip()!r} is not understood")
    return {"register_write": register, "csrs": tuple(csrs), "memory": tuple(memory)}


def _load(address: int, instruction: int, number: int, register: Register | None) -> tuple[Access, ...]:
    """Spike does not say how many bytes a load reads; the instruction does."""
    if instruction & 3 != 3:  # 16 bits: c.fld and c.fldsp, c.lw and c.lwsp. 3 is c.ld in RV64, and c.flw in RV32, which writes a register f
        long = 8 if register and register.name.startswith("x") else 4 if register else None
        size = {1: 8, 2: 4, 3: long}.get(instruction >> 13) if instruction & 1 == 0 else None
        if size:
            return access(address, size)
    if instruction & 0x7F not in _SIZED_BY_FUNCT3:
        raise TraceError(f"line {number}: the size of the load {instruction:#x} is not known here")
    return access(address, 1 << (instruction >> 12 & 3))
