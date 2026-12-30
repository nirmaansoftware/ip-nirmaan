# Fact check: Crosses and holes (/knowledge/crosses-and-holes/)

Date: 2026-12-28. Written by the builder (agent).

Misconception: If each value was seen, every combination was seen.
Figures and code: original. Drawn from the concept; nothing traced or copied.

## Sources

- S1: lowRISC contributors, Verification methodology, OpenTitan, undated, https://opentitan.org/book/doc/contributing/dv/methodology/index.html. Access: free, no login, read on 2026-12-28. Licence: Apache-2.0 (project documentation). Copyright notice: Copyright lowRISC contributors; used as: cited, not quoted.
- S2: Verilator authors, Verilator user's guide: Simulating, coverage analysis, Verilator, undated, https://verilator.org/guide/latest/simulating.html. Access: free, no login, read on 2026-12-28. Licence: LGPL-3.0 or Artistic-2.0, as the page footer states. Copyright notice: Copyright 2026 by Wilson Snyder; used as: cited, not quoted.

Quoted words belong to their authors and stay under the licence named for their source; this repository's LICENSE does not cover them.

## Claims

| # | Claim as on the page | Source | Where in the source | Verdict |
|---|---|---|---|---|
| 1 | Crosses capture scenarios that occur together | S1 | Functional Coverage. | holds |
| 2 | Verilator supports cross points | S2 | Covergroup Coverage. | holds |
| 3 | Run output shown; two cross bins unhit | S2 | Own run of group_tb.sv. | holds |
| 4 | Check yourself Q1: A cross counts: combinations of coverpoints | S1 | Crosses capture scenarios occurring together. | holds |
| 5 | Check yourself Q2: 2 bins crossed with 3 bins gives: 6 | S2 | Cross points; own run shows six. | holds |
| 6 | Check yourself Q3: A hole is: an unhit bin | S1 | Gaps need to be understood. | holds |
| 7 | Check yourself Q4: From Covergroups: more hits in an already covered bin: change nothing in the figure | S2 | Bin threshold. | holds |

Runs: knowledge-src/crosses-and-holes/group_tb.sv, 2026-12-28, Verilator 5.053 devel: lint with --lint-only -Wall --timing -Wno-UNDRIVEN -Wno-UNUSEDSIGNAL clean (those two warnings come from the tool's own covergroup internals); --binary --coverage-user, then verilator_coverage; the two empty cross bins are read from its coverage file. The page shows the output without Verilator's report lines.
Check pass: independent checker (agent check), 2026-12-28. The writing session applied the findings; the changed text had no second independent pass.
Domain pass: not needed.
Browser check: see the course's entry in site/README.md.
Review by: none, textbook only.
