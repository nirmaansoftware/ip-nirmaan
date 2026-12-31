# Execution traces

Roadmap package C0 (`technical-roadmap.md`), milestone M96.

A generated CPU is compared with a reference, instruction by instruction. For that
both must write down what they did in the same form. This page fixes that form and
says what the comparison looks at.

```sh
nirmaan trace image program.elf --base 0x80000000 --size 0x10000 --out memory.hex   # the memory of the simulation
nirmaan trace reference spike.log --elf program.elf --out reference.jsonl           # what Spike says
nirmaan trace compare device.jsonl reference.jsonl --bus bus.jsonl
```

`compare` stops at the first difference, because what follows may only be its
consequence, and exits 1.

## An event

One line of JSON for each instruction that retired and for each trap, in the order
of the program. Numbers that belong to the machine are strings that start with `0x`;
counts are numbers. A field at its default may be left out.

| Field | Meaning | Default |
|---|---|---|
| `hart` | The hart. A file holds one | 0 |
| `index` | 0, 1, 2 and so on, without a gap | |
| `cycle`, `lane` | When it retired, and in which lane. The older event of a cycle has the lower lane, and lanes are used from 0 on | |
| `pc`, `instruction` | The address and the original encoding. The encoding is 0 for an interrupt | |
| `next_pc` | The address of the next event. After a trap that is the handler | not known; for a reference only |
| `privilege` | 0, 1 or 3, before the instruction | 3 |
| `trap` | `cause` and `value` as in `mcause` and `mtval`, and `interrupt`. The instruction did not retire | none |
| `register_write` | `name` (`x1` to `x31`, `f0` to `f31`) and `value`. A write to `x0` is not an event | none |
| `csrs` | `number` and `value` of each CSR an instruction wrote. What a trap itself writes is not listed | none |
| `memory` | The bytes that a load or store touched | none |

An access is `write`, `address`, `mask` and `data`: a doubleword at a multiple of 8,
one mask bit for each byte, and for a store the data with each byte in its lane. An
access that crosses a doubleword is two of them. Loads have no data, because the
register shows it.

A write on the bus, for `--bus`, is `cycle` and `access`.

## What is compared

1. The device's trace by itself: no gap in the index, lanes in order, each event at
   the address its predecessor led to, no register or memory written by a trap.
2. Each event with the reference, field by field. `cycle` and `lane` are the
   device's own business and are not compared.
3. With `--bus`, the stores that retired with the writes that left the core, in
   order. **A store on a wrong path can reach memory while the trace looks perfect.**
   Only this step sees it. One write on the bus stands for one store; a core that
   merges stores needs a different rule.

`--ignore-csr` leaves a CSR out. Name one only for a written reason. Spike, for
example, writes `tcontrol` (`0x7a5`) on every `mret`, also for a core without debug
triggers.

A trace that agrees does not show that a core executed anything out of order. That
needs its execution log.

## The reference

Spike, built from the pinned revision in `tests/fixtures/rv64/README.md`, with the
command given there. It is not needed to run the tests: the log of the test program
is kept next to it. Its boot ROM sets `t0`, `a0` and `a1` before the program begins,
so a program gives every register a value before it uses it.

The test program ends with a store to `tohost`. The comparison ends with it too.

There is no RV64 core yet. In the tests its place is taken by a small model in
Python that retires one or two instructions in a cycle (`tests/rv64_model.py`).
It was written apart from Spike, and agrees with it on every event of the program.

## Limits

- Integer instructions, and the loads, stores and atomics whose size stands in
  `funct3`, and the compressed loads `c.lw`, `c.lwsp`, `c.fld` and `c.fldsp`. The
  encoding that is `c.flw` in RV32 and `c.ld` in RV64 is refused in Spike's log,
  because the log does not say which of the two it is.
- One hart. Traces of several harts cannot be compared one after another.
- The loader takes linked little-endian programs. It does not relocate.
