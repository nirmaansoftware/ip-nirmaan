"""A stand-in for a core: RV64I in Python that retires one or two instructions in a cycle and writes its trace.

It lets the trace harness be tested before there is a core. It is written from the ISA manual and shares nothing with
Spike, whose log is the reference it is compared with."""

import random

from nirmaan.elf import Program
from nirmaan.trace import BusWrite, Csr, Event, Register, Trap, access

M = (1 << 64) - 1


def sx(value: int, bits: int) -> int:
    value &= (1 << bits) - 1
    return value - (1 << bits) if value >> (bits - 1) else value


def alu(f3: int, alt: int, a: int, b: int, bits: int) -> int:
    """All integer operations. ``bits`` is 64, or 32 for the words, whose shifts look at 32 bits only."""
    by, low = b % bits, a & ((1 << bits) - 1)
    return [a - b if alt else a + b, low << by, int(sx(a, 64) < sx(b, 64)), int(a < b), a ^ b,
            sx(low, bits) >> by if alt else low >> by, a | b, a & b][f3]


def run(program: Program, base: int = 0x80000000, size: int = 0x1000, seed: int = 1) -> tuple[list[Event], list[BusWrite]]:
    memory, x, csr = bytearray(program.image(base, size)), [0] * 32, {}
    end, pc, cycle, lane, dice = program.symbols["tohost"], program.entry, 0, 0, random.Random(seed)
    events, bus = [], []
    while True:
        i = int.from_bytes(memory[pc - base : pc - base + 4], "little")
        op, rd, f3, rs1, rs2, f7 = i & 127, i >> 7 & 31, i >> 12 & 7, i >> 15 & 31, i >> 20 & 31, i >> 25
        a, b, imm = x[rs1], x[rs2], sx(i >> 20, 12)
        result = trap = None
        next_pc, touched, csrs = pc + 4, (), {}
        if op == 0x37 or op == 0x17:
            result = sx(i & 0xFFFFF000, 32) + (pc if op == 0x17 else 0)
        elif op == 0x6F:
            result = pc + 4
            next_pc = pc + sx((i >> 31) << 20 | (i >> 12 & 255) << 12 | (i >> 20 & 1) << 11 | (i >> 21 & 1023) << 1, 21)
        elif op == 0x67 and f3 == 0:
            result, next_pc = pc + 4, a + imm & M & ~1
        elif op == 0x63 and f3 not in (2, 3):
            taken = [a == b, None, None, None, sx(a, 64) < sx(b, 64), None, a < b][f3 & 6]
            if taken != (f3 & 1):
                next_pc = pc + sx((i >> 31) << 12 | (i >> 7 & 1) << 11 | (i >> 25 & 63) << 5 | (i >> 8 & 15) << 1, 13)
        elif op == 0x03 and f3 != 7:
            n, at = 1 << (f3 & 3), a + imm & M
            result = int.from_bytes(memory[at - base : at - base + n], "little")
            result, touched = result if f3 & 4 else sx(result, 8 * n), access(at, n)
        elif op == 0x23 and f3 < 4:
            n, at = 1 << f3, a + sx(f7 << 5 | rd, 12) & M
            data = b & ((1 << 8 * n) - 1)
            memory[at - base : at - base + n], touched = data.to_bytes(n, "little"), access(at, n, data)
        elif op in (0x13, 0x1B, 0x33, 0x3B):
            register, bits = op & 0x20, 32 if op & 8 else 64
            alt = f7 & 0x20 if register or f3 == 5 else 0
            result = alu(f3, alt, a, b if register else imm & M, bits)
            result = sx(result, 32) if bits == 32 else result
        elif op == 0x0F:
            pass
        elif i == 0x73 or i == 0x100073:
            trap = Trap(cause=3, value=pc) if i >> 20 else Trap(cause=11)
        elif i == 0x30200073:
            next_pc, csrs = csr[0x341], {0x300: 0x1880 | csr[0x300] >> 4 & 8}
            csr |= csrs
        elif op == 0x73 and f3 in (1, 2):
            number, old = i >> 20, csr.get(i >> 20, 0)
            result = old
            if f3 == 1 or rs1:
                csr[number] = a if f3 == 1 else old | a
                csrs = {number: csr[number]}
        else:
            trap = Trap(cause=2, value=i)
        if trap:
            csr[0x341], csr[0x342], next_pc = pc, trap.cause, csr[0x305]
            csr[0x300] = 0x1800 | (csr.get(0x300, 0) & 8) << 4
        written = None
        if result is not None and rd:
            x[rd] = result & M
            written = Register(name=f"x{rd}", value=x[rd])
        events.append(Event(index=len(events), cycle=cycle, lane=lane, pc=pc, instruction=i, next_pc=next_pc, trap=trap,
                            register_write=written, csrs=tuple(Csr(number=n, value=v) for n, v in csrs.items()), memory=touched))
        bus += [BusWrite(cycle=cycle + 1, access=t) for t in touched if t.write]
        if any(t.write and t.address == end for t in touched):
            return events, bus
        pc = next_pc
        # The second lane is used at random, and never after an instruction that changes the path.
        if lane == 0 and next_pc == events[-1].pc + 4 and dice.random() < 0.7:
            lane = 1
        else:
            cycle, lane = cycle + dice.randrange(1, 4), 0
