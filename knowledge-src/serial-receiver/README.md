# Worked example: a serial receiver: sources and runs

Not deployed. What the pictures and code on /knowledge/serial-receiver/ are made from (council record 2026-12-07,
C10 and C17; `knowledge-src/README.md` has the commands). A lesson's folder is one of two kinds:

- Drawings only: `run.toml` holds only `[[picture]]` entries, each drawn by `scripts/knowledge_draw.py`
  from data alone (`python3 scripts/knowledge_draw.py folder knowledge-src/serial-receiver --check`). No Verilog,
  no `run-record.json`; `scripts/knowledge_record.py` is never run on it.
- A recorded run: Verilog files byte-identical to the page's snippets, `run.toml` with the inputs, the
  steps and the pictures, the run record `knowledge_record.py` writes, and the pictures drawn from it.

Either way every drawn file is pasted into the page byte for byte (tests/test_knowledge_lesson_anatomy.py
checks it).

This folder is a recorded run. The receiver is shown on the page byte for byte (HTML escaped inside
`<pre class="kcode"><code>`); the benches are not shown.

- `serial_rx.sv`: the receiver, `CLKS` clocks per bit (4 here). A five-state machine (IDLE, START,
  DATA, STOP, WAIT_HIGH) in one `always_comb`, with its state register, and three helpers in one
  `always_ff`: `cnt`, which counts down to the next sample point, `nbits`, the data bits taken in, and
  the shift register `data`. `valid` and `frame_error` are registered from the machine's `done` and
  `bad_stop`.
- `serial_rx_tb.sv`: the bench for the central picture, the machine's player, the worked example, Try
  it and Check yourself. `clk` rises at 10, 20, 30 ns and every 10 ns after; `rst_n` is low until 15 ns.
  Three runs on one line: 0xB2 with a good stop bit (rx falls at 92 ns, so clock 0 is the edge at
  100 ns), 0xB2 with a stop bit of 0 (clock 0 at 600 ns), and a low pulse one clock long (1052 to
  1062 ns). It checks every data sample time and sixteen fixed times, prints PASS, and writes
  `serial_rx.vcd`.
- `serial_rx16_tb.sv`: the same receiver at 16 clocks per bit, one good frame; it checks the start
  check at clock 8, bit k at clock 24 + 16k, the stop bit at clock 152 and `valid` with 0xB2, and
  prints PASS. No VCD.
- `rx.toml`: the machine as data for `knowledge_draw.py fsm` (Mealy; inputs `rx`, `mid`, `last`;
  outputs `done`, `bad_stop`), with the false start as its input sequence.
- `run.toml`, `run-record.json`: the steps (a `verilator --lint-only -Wall` of the receiver alone and
  of each bench with it, then `iverilog` and `vvp` for each bench) and the record
  `scripts/knowledge_record.py` wrote.
- `frame-wave.svg`, `frame-wave.html`: the central picture and its table, one column per rising edge
  from clock 0 (100 ns) to clock 10 (200 ns); `nbits` and `data` are the predict answer, marked by
  `--answer`.
- `rx-fsm.svg`, `rx-fsm.html`: the state diagram and the false start, edge by edge.

Every Verilog file uses `` `timescale 1ns/1ns ``. The record was made with the OSS CAD Suite of
2026-09-28 that CI pins: `python3 scripts/knowledge_record.py --suite ~/oss-cad-suite
knowledge-src/serial-receiver`, then `python3 scripts/knowledge_draw.py folder knowledge-src/serial-receiver`.
