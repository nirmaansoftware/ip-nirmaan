# Fact check: Reset crossings and the reset synchronizer (/knowledge/reset-crossings-and-the-reset-synchronizer/)

Date: 2026-12-28. Written by the builder (agent).

Misconception: Reset is not a signal that crosses clocks.
Figures and code: original. Drawn from the concept; nothing traced or copied.

## Sources

- S1: Wikipedia contributors, Clock domain crossing, Wikipedia, undated, https://en.wikipedia.org/wiki/Clock_domain_crossing. Access: free, no login, read on 2026-12-28. Licence: CC BY-SA 4.0 https://creativecommons.org/licenses/by-sa/4.0/. Copyright notice: none shown; used as: cited, not quoted.
- S2: lowRISC contributors, prim_pulse_sync.sv, pulse synchronizer, OpenTitan on GitHub, undated, https://github.com/lowRISC/opentitan/blob/master/hw/ip/prim/rtl/prim_pulse_sync.sv. Access: free, no login, read on 2026-12-28. Licence: Apache-2.0. Copyright notice: Copyright lowRISC contributors; used as: cited, not quoted.

Quoted words belong to their authors and stay under the licence named for their source; this repository's LICENSE does not cover them.

## Claims

| # | Claim as on the page | Source | Where in the source | Verdict |
|---|---|---|---|---|
| 1 | A reset bridge asserts without a clock and releases synchronously in each domain | S1 | Reset bridge. | holds |
| 2 | A release too near an edge can make the first flip-flop metastable, which the second blocks | S1 | Reset bridge. | holds |
| 3 | Resetting one domain alone may create a pulse at the destination | S2 | Header comment of the module. | holds |
| 4 | Run output shown | S1 | Own run of reset_tb.sv. | holds |
| 5 | Check yourself Q1: A reset synchronizer synchronizes: the release of reset | S1 | Reset bridge. | holds |
| 6 | Check yourself Q2: Reset can assert with the clock stopped: yes | S1 | Reset bridge. | holds |
| 7 | Check yourself Q3: With three clock domains you need: one in each domain | S1 | Reset bridge. | holds |
| 8 | Check yourself Q4: From Resets: an asynchronous reset acts: at once | this site | Recall of an earlier lesson; see the fact-check file of resets. | holds |

Runs: knowledge-src/reset-crossings-and-the-reset-synchronizer/reset_tb.sv, 2026-12-28, Verilator 5.053 devel: lint with --lint-only -Wall --timing clean; built with --binary --timing and run. The page shows the output without Verilator's report lines.
Check pass: no independent pass. The writing session checked the claims against the source text as it wrote them.
Domain pass: not needed.
Browser check: see the course's entry in site/README.md.
Review by: none, textbook only.
