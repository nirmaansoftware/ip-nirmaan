"""The program loader (M96, roadmap C0.1): a RISC-V ELF file to the bytes of one memory.

Only what a bare-metal test needs: little-endian executables, their loadable
segments, entry and symbols. Anything else is refused with ``ElfError``, because a
program that is half loaded fails later in a way that looks like a broken CPU. See
docs/TRACE.md.
"""

from __future__ import annotations

import struct
from dataclasses import dataclass

_RISCV = 243
_EXECUTABLE, _LOAD, _SYMTAB = 2, 1, 2
_COMPRESSED = 1  # e_flags: the code may contain 16-bit instructions
_LARGEST = 1 << 30  # bytes in one segment


class ElfError(ValueError):
    """The file is not a program this loader takes."""


@dataclass(frozen=True)
class Program:
    bits: int
    entry: int
    compressed: bool
    segments: tuple[tuple[int, bytes], ...]  # physical address and contents, with the zeros at the end written out
    symbols: dict[str, int]

    def image(self, base: int, size: int) -> bytes:
        """The memory from ``base``, ``size`` bytes long, with zeros where nothing is loaded."""
        memory = bytearray(size)
        for start, contents in self.segments:
            if start < base or start + len(contents) > base + size:
                raise ElfError(f"segment {start:#x} to {start + len(contents):#x} is outside the memory "
                               f"{base:#x} to {base + size:#x}")
            memory[start - base : start - base + len(contents)] = contents
        return bytes(memory)


def load(data: bytes, bits: int = 64) -> Program:
    if data[:4] != b"\x7fELF":
        raise ElfError("this is not an ELF file")
    try:
        return _load(data, bits)
    except ElfError:
        raise
    except (struct.error, IndexError, ValueError) as exc:
        raise ElfError(f"the file is cut off or damaged: {exc}") from exc


def _load(data: bytes, bits: int) -> Program:
    found = {1: 32, 2: 64}.get(data[4])
    if found != bits:
        raise ElfError(f"the program has {found or 'unknown'} bits, not {bits}")
    if data[5] != 1:
        raise ElfError("the program is not little-endian")
    word = "Q" if bits == 64 else "I"
    kind, machine, _, entry, ph_at, sh_at, flags, _, ph_size, ph_count, sh_size, sh_count, _ = struct.unpack_from(
        f"<HHI3{word}I6H", data, 16)
    if machine != _RISCV:
        raise ElfError(f"the program is for machine {machine}, not RISC-V ({_RISCV})")
    if kind != _EXECUTABLE:
        raise ElfError("the file is not a linked executable at fixed addresses")

    segments: list[tuple[int, bytes]] = []
    for n in range(ph_count):
        at = ph_at + n * ph_size
        if bits == 64:
            type_, _, offset, _, address, in_file, in_memory, _ = struct.unpack_from("<2I6Q", data, at)
        else:
            type_, offset, _, address, in_file, in_memory, _, _ = struct.unpack_from("<8I", data, at)
        if type_ != _LOAD or not in_memory:
            continue
        if in_memory > _LARGEST:
            raise ElfError(f"segment {n} wants {in_memory} bytes of memory; {_LARGEST} is the most")
        contents = data[offset : offset + in_file]
        if len(contents) != in_file or in_file > in_memory:
            raise ElfError(f"segment {n} has {len(contents)} bytes in the file, and its header says {in_file} of {in_memory}")
        segments.append((address, contents + bytes(in_memory - in_file)))
    segments.sort()
    for (first, contents), (second, _) in zip(segments, segments[1:]):
        if first + len(contents) > second:
            raise ElfError(f"the segments at {first:#x} and {second:#x} overlap")
    if not any(start <= entry < start + len(contents) for start, contents in segments):
        raise ElfError(f"the entry {entry:#x} is in no segment")
    return Program(bits, entry, bool(flags & _COMPRESSED), tuple(segments), _symbols(data, bits, sh_at, sh_size, sh_count))


def _symbols(data: bytes, bits: int, sh_at: int, sh_size: int, sh_count: int) -> dict[str, int]:
    shape, symbol = ("<2I4Q2I2Q", "<IBBHQQ") if bits == 64 else ("<10I", "<IIIBBH")
    sections = [struct.unpack_from(shape, data, sh_at + n * sh_size) for n in range(sh_count)]
    symbols: dict[str, int] = {}
    for _, type_, _, _, offset, size, link, _, _, _ in sections:
        if type_ != _SYMTAB:
            continue
        names = sections[link][4]
        for at in range(offset, offset + size, struct.calcsize(symbol)):
            fields = struct.unpack_from(symbol, data, at)
            name = data[names + fields[0] : data.index(b"\0", names + fields[0])].decode("ascii")
            section, value = (fields[3], fields[4]) if bits == 64 else (fields[5], fields[1])
            if name and section:  # section 0: used here, defined nowhere
                symbols[name] = value
    return symbols


def readmemh(image: bytes, width: int = 8) -> str:
    """The image for ``$readmemh``, one memory word of ``width`` bytes on each line, byte 0 in the lowest bits."""
    if len(image) % width:
        raise ElfError(f"{len(image)} bytes are no whole number of words of {width} bytes")
    return "".join(f"{int.from_bytes(image[at : at + width], 'little'):0{width * 2}x}\n" for at in range(0, len(image), width))
