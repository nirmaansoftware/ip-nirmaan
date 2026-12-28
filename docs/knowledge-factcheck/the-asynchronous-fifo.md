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
| 1 | An asynchronous FIFO passes Gray coded pointers through two flip-flop synchronizers | S1 | Gray Codes. | holds |
| 2 | An extra pointer bit distinguishes full from empty | S1 | Full and empty flags. | holds |
| 3 | Delayed pointers make the flags conservative | S2 | Asynchronous FIFO. | holds |
| 4 | Depth must be a power of two for Gray pointers | S3 | Comment on the Depth parameter. | holds |
| 5 | Run output shown | S1 | Own run of afifo_tb.sv. | holds |
| 6 | Check yourself Q1: What crosses between the domains?: the two pointers | S1 | Two clocks and Gray codes. | holds |
| 7 | Check yourself Q2: A stale read pointer can make the writer: think full a little too long | S2 | Asynchronous FIFO. | holds |
| 8 | Check yourself Q3: The extra pointer bit is used to: tell full from empty | S1 | Full and empty. | holds |
| 9 | Check yourself Q4: From Crossing many bits: the pointers use Gray code so that: a sample is the old or the new value | S2 | Gray code encoding. | holds |

Runs: knowledge-src/the-asynchronous-fifo/afifo_tb.sv, 2026-12-28, Verilator 5.053 devel: lint with --lint-only -Wall --timing clean; built with --binary --timing and run. The page shows the output without Verilator's report lines.
Check pass: no independent pass. The writing session checked the claims against the source text as it wrote them.
Domain pass: not needed.
Browser check: see the course's entry in site/README.md.
Review by: none, textbook only.
