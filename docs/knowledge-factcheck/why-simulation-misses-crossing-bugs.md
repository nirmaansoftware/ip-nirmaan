# Fact check: Why simulation misses crossing bugs (/knowledge/why-simulation-misses-crossing-bugs/)

Date: 2026-12-28. Written by the builder (agent).

Misconception: If all simulation tests pass, the crossings are correct.
Figures and code: original. Drawn from the concept; nothing traced or copied.

## Sources

- S1: lowRISC contributors, prim_cdc_rand_delay.sv, random delay model for crossings, OpenTitan on GitHub, undated, https://github.com/lowRISC/opentitan/blob/master/hw/ip/prim/rtl/prim_cdc_rand_delay.sv. Access: free, no login, read on 2026-12-28. Licence: Apache-2.0. Copyright notice: Copyright lowRISC contributors; used as: cited, not quoted.
- S2: Aman Kumar, Muhammad Ul Haque Khan and Bijitendra Mittra, Pragmatic formal verification methodology for clock domain crossing (CDC), arXiv, 2024, https://arxiv.org/pdf/2406.06533. Access: free, no login, read on 2026-12-28. Licence: not stated in the paper. Copyright notice: authors' paper; used as: cited, not quoted.

Quoted words belong to their authors and stay under the licence named for their source; this repository's LICENSE does not cover them.

## Claims

| # | Claim as on the page | Source | Where in the source | Verdict |
|---|---|---|---|---|
| 1 | A module adds random delays at synchronizer inputs so that simulation can model crossing delays | S1 | Module comment. | holds |
| 2 | The delay makes the input be missed by at most one cycle | S1 | Module comment. | holds |
| 3 | A static tool looks for missing or wrongly placed synchronizers and for glitches on their paths | S2 | Section III. | holds |
| 4 | RTL simulation cannot usually detect setup and hold violations | S2 | Section II. | holds |
| 5 | Run output shown | S1 | Own runs of miss_tb.sv. The model here is our own, not the OpenTitan one. | holds |
| 6 | Check yourself Q1: A plain simulation of a crossing usually: moves all bits together | S1 | Module comment on modelling delays. | holds |
| 7 | Check yourself Q2: A delay model: lets simulation try late arrivals | S1 | Module comment. | holds |
| 8 | Check yourself Q3: A crossing analysis tool: examines the design's structure for crossings | S2 | Section III. | holds |
| 9 | Check yourself Q4: From Two clocks, two worlds: unrelated clocks let a change arrive: at any point of the period | this site | Recall of lesson 1 of this course. | holds |

Runs: knowledge-src/why-simulation-misses-crossing-bugs/miss_tb.sv, 2026-12-28, Verilator 5.053 devel: lint with --lint-only -Wall --timing clean; built with --binary --timing; run without and with +DELAY, seeds 1 to 3. The page shows the output without Verilator's report lines.
Check pass: no independent pass. The writing session checked the claims against the source text as it wrote them.
Domain pass: not needed.
Browser check: see the course's entry in site/README.md.
Review by: none, textbook only.
