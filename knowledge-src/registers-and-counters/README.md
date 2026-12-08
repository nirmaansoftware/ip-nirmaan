# Registers, counters and shift registers: sources and runs

Not deployed. What the pictures and code on /knowledge/registers-and-counters/ are made from (council record 2026-12-07,
C10 and C17; `knowledge-src/README.md` has the commands). A lesson's folder is one of two kinds:

- Drawings only: `run.toml` holds only `[[picture]]` entries, each drawn by `scripts/knowledge_draw.py`
  from data alone (`python3 scripts/knowledge_draw.py folder knowledge-src/registers-and-counters --check`). No Verilog,
  no `run-record.json`; `scripts/knowledge_record.py` is never run on it.
- A recorded run: Verilog files byte-identical to the page's snippets, `run.toml` with the inputs, the
  steps and the pictures, the run record `knowledge_record.py` writes, and the pictures drawn from it.

Either way every drawn file is pasted into the page byte for byte (tests/test_knowledge_lesson_anatomy.py
checks it).

This folder is a recorded run. The page shows no code (blueprint decision 7: no Verilog on this
course's pages); the files here are what its waveforms, its stated values and its answers come from.
Every flip-flop delay is 1 ns, a teaching model, not a real process.

- `load_register.sv`: a register with a load enable: `WIDTH` rising-edge flip-flops, each D fed by a
  2-to-1 multiplexer that picks the new bit when `load` is 1 or the flip-flop's own `q` when it is 0.
- `shift_register.sv`: a 4-bit serial-in, parallel-out shift register, shifting left: at each edge stage 0
  copies `din` and every other stage the stage below it. Starts at 0000.
- `sync_counter.sv`: a synchronous counter: a `WIDTH`-bit register whose D inputs are `q + 1`, kept to
  `WIDTH` bits, so all ones wraps to zero.
- `ripple_counter.sv`: a 4-bit ripple counter: each bit a D flip-flop with D = NOT Q; bit 0 clocked by
  `clk`, every other bit by the bit below it inverted. Start values are set where the bits are declared,
  so no flip-flop sees a change from x at 0 ns as an edge (a `lint_off PROCASSINIT` pair says so).
- `shift_tb.sv`: the bench for the central picture and Check yourself questions 4 and 5. `clk` rises at
  10, 20, 30 and 40 ns; `sr` takes 1, 0, 1, 0 and `s5` 1, 1, 0, 1. It checks the words before and after
  each edge and that every change comes exactly 1 ns after an edge, prints PASS, and writes `shift.vcd`.
- `try_tb.sv`: the bench for "Try it": three shift registers taking 1, 1, 1, 0 / 0, 1, 0, 0 / 1, 0, 0, 1
  and a 4-bit counter from 1101, checked while `clk` is 0; writes `try.vcd`. Not drawn: the page states
  its words in the reveal.
- `counter_tb.sv`: the bench for stops 1 and 3 and Check yourself questions 1 to 3: the register with a
  load enable (0110 kept with load 0, 1010 taken with load 1), a 3-bit counter from 110, a ripple and a
  synchronous counter from 1111, and a ripple counter from 0011. It checks every value and every ripple
  change with its time, prints PASS, and writes `counter.vcd`.
- `run.toml`, `run-record.json`: the steps (a `verilator --lint-only -Wall` of each bench with its models,
  then `iverilog` and `vvp` for each) and the record `scripts/knowledge_record.py` wrote.
- `shift-wave.svg`, `shift-wave.html`: the central picture and its table; the four stages are the predict
  answer, marked by `--answer`.
- `ripple-wave.svg`, `ripple-wave.html`: stop 3, both counters from 1111, every change to 16 ns.
- `count-bits.svg`, `count-states.html`: the bit register of "Try it" and its 16 stored rows (no run).

Every bench uses `` `timescale 1ns / 1ns ``. The record was made with the OSS CAD Suite of 2026-09-28 that
CI pins: `python3 scripts/knowledge_record.py --suite ~/oss-cad-suite knowledge-src/registers-and-counters`,
then `python3 scripts/knowledge_draw.py folder knowledge-src/registers-and-counters`.
