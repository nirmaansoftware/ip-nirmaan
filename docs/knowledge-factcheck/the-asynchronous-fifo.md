# Fact check: The asynchronous FIFO (/knowledge/the-asynchronous-fifo/)

Date: 2026-12-28. Written by the builder (agent).

Misconception: The data words pass through synchronizers.
Figures and code: original. Drawn from the concept; nothing traced or copied.

## Sources

- S1: Dan Gisselquist, Crossing clock domains with an asynchronous FIFO, ZipCPU, 2018, https://zipcpu.com/blog/2018/07/06/afifo.html. Access: free, no login, read on 2026-12-28. Licence: not stated. Copyright notice: none shown; used as: cited, not quoted.
- S2: Wikipedia contributors, Clock domain crossing, Wikipedia, undated, https://en.wikipedia.org/wiki/Clock_domain_crossing. Access: free, no login, read on 2026-12-28. Licence: CC BY-SA 4.0 https://creativecommons.org/licenses/by-sa/4.0/. Copyright notice: none shown; used as: cited, not quoted.
- S3: lowRISC contributors, prim_fifo_async.sv, asynchronous FIFO, OpenTitan on GitHub, undated, https://github.com/lowRISC/opentitan/blob/master/hw/ip/prim/rtl/prim_fifo_async.sv. Access: free, no login, read on 2026-12-28. Licence: Apache-2.0. Copyright notice: Copyright lowRISC contributors; used as: cited, not quoted.

Quoted words belong to their authors and stay under the licence named for their source; this repository's LICENSE does not cover them.

## Claims

| # | Claim as on the page | Source | Where in the source | Verdict |
|---|---|---|---|---|
| 1 | Both sides of the FIFO are reset together, and the pointer wires need a delay limit | this lesson | Domain pass reasoning. | holds |
| 2 | An asynchronous FIFO passes Gray coded pointers through two flip-flop synchronizers | S1 | Gray Codes. | holds |
| 3 | An extra pointer bit distinguishes full from empty | S1 | Basic FIFO, the extra pointer bit. | holds |
| 4 | Each flag is worked out from the other side's pointer, which arrives two clocks late | S1 | Comparing Gray coded pointers. | holds |
| 5 | So a flag is set at once by its own side and cleared late | this lesson | Reasoning from the delayed pointer. | holds |
| 6 | Depth must be a power of two for Gray pointers | S3 | Comment on the Depth parameter. | holds |
| 7 | Run output shown | this lesson | Own run of afifo_tb.sv. | holds |
| 8 | Check yourself Q1: What crosses between the domains?: the two pointers | S1 | Gray Codes. | holds |
| 9 | Check yourself Q2: A stale read pointer can make the writer: think full a little too long | S1 | Comparing Gray coded pointers. | holds |
| 10 | Check yourself Q3: The extra pointer bit is used to: tell full from empty | S1 | Basic FIFO, the extra pointer bit. | holds |
| 11 | Check yourself Q4: From Crossing many bits: the pointers use Gray code so that: a sample is the old or the new value | S2 | Gray code encoding. | holds |

Runs: knowledge-src/the-asynchronous-fifo/afifo_tb.sv, 2026-12-28, Verilator 5.053 devel: lint with --lint-only -Wall --timing clean; built with --binary --timing and run. The page shows the output without Verilator's report lines.
Check pass: independent checker (agent check), 2026-12-28, sources reopened and examples rerun. The writing session applied the findings; the changed text had no second independent pass.
Domain pass: clock domain crossing reviewer (agent check), 2026-12-28, separate from the check pass. Findings applied by the writing session.
Browser check: see the course's entry in site/README.md.
Review by: none, textbook only.
