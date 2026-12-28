# Fact check: Emulation and FPGA prototypes (/knowledge/emulation-and-fpga-prototypes/)

Date: 2026-12-28. Written by the builder (agent).

Misconception: An emulator is a faster simulator that shows the same things.
Figures and code: original. Drawn from the concept; nothing traced or copied.

## Sources

- S1: Wikipedia contributors, Hardware emulation, Wikipedia, undated, https://en.wikipedia.org/wiki/Hardware_emulation. Access: free, no login, read on 2026-12-28. Licence: CC BY-SA 4.0 https://creativecommons.org/licenses/by-sa/4.0/. Copyright notice: none shown; used as: cited, not quoted.
- S2: Wikipedia contributors, FPGA prototyping, Wikipedia, undated, https://en.wikipedia.org/wiki/FPGA_prototyping. Access: free, no login, read on 2026-12-28. Licence: CC BY-SA 4.0 https://creativecommons.org/licenses/by-sa/4.0/. Copyright notice: none shown; used as: cited, not quoted.
- S3: Wikipedia contributors, Logic simulation, Wikipedia, undated, https://en.wikipedia.org/wiki/Logic_simulation. Access: free, no login, read on 2026-12-28. Licence: CC BY-SA 4.0 https://creativecommons.org/licenses/by-sa/4.0/. Copyright notice: none shown; used as: cited, not quoted.
- S4: lowRISC contributors, FPGA setup, OpenTitan, undated, https://opentitan.org/book/doc/getting_started/setup_fpga.html. Access: free, no login, read on 2026-12-28. Licence: not stated on the page. Copyright notice: none shown; used as: cited, not quoted.

Quoted words belong to their authors and stay under the licence named for their source; this repository's LICENSE does not cover them.

## Claims

| # | Claim as on the page | Source | Where in the source | Verdict |
|---|---|---|---|---|
| 1 | Emulation imitates the design on a special purpose system, for debugging and functional verification | S1 | Opening section. | holds |
| 2 | Emulators have two logic states and do not model precise timing | S1 | Emulation and 2-state logic. | holds |
| 3 | FPGA prototyping is used for hardware verification and early software development | S2 | Opening section. | holds |
| 4 | Designs may be partitioned across FPGAs; crossings kept inside one | S2 | Partitioning and timing requirements. | holds |
| 5 | Probes are added to the RTL to observe signals | S2 | Debugging. | holds |
| 6 | Simulation becomes slow for large designs; emulation on FPGA is one answer | S3 | Length of simulation. | holds |
| 7 | A project runs its software tests on FPGA | S4 | Automatically loading FPGA bitstreams. | holds |
| 8 | A flip-flop starting at a definite value can hide an unknown | this lesson | Reasoned from the two logic states, S1. | holds |
| 9 | Check yourself Q1: 10 million cycles at 1 kHz take: about 3 hours | this lesson | Arithmetic. | holds |
| 10 | Check yourself Q2: An emulator usually does not show: unknown values | S1 | Emulation and 2-state logic. | holds |
| 11 | Check yourself Q3: On an FPGA prototype, the signals you can watch are: those probed | S2 | Debugging. | holds |
| 12 | Check yourself Q4: From Clock domain crossing: a crossing needs: a synchronizer or protocol | this site | Recall of an earlier lesson. | holds |

Runs: none; the pictures are drawn to explain.
Check pass: independent agent, 2026-12-28. Every source reopened and every run repeated; its findings were applied afterwards, and the applied text had no second pass.
Domain pass: not needed.
Browser check: see the course's entry in site/README.md.
Review by: none, textbook only.
