# Fact check: Covergroups, coverpoints and bins (/knowledge/covergroups-and-bins/)

Date: 2026-12-28. Written by the builder (agent).

Misconception: The simulator knows which cases are important.
Figures and code: original. Drawn from the concept; nothing traced or copied.

## Sources

- S1: lowRISC contributors, Verification methodology, OpenTitan, undated, https://opentitan.org/book/doc/contributing/dv/methodology/index.html. Access: free, no login, read on 2026-12-28. Licence: Apache-2.0 (project documentation). Copyright notice: Copyright lowRISC contributors; used as: cited, not quoted.
- S2: Verilator authors, Verilator user's guide: Simulating, coverage analysis, Verilator, undated, https://verilator.org/guide/latest/simulating.html. Access: free, no login, read on 2026-12-28. Licence: LGPL-3.0 or Artistic-2.0, as the page footer states. Copyright notice: Copyright 2026 by Wilson Snyder; used as: cited, not quoted.

Quoted words belong to their authors and stay under the licence named for their source; this repository's LICENSE does not cover them.

## Claims

| # | Claim as on the page | Source | Where in the source | Verdict |
|---|---|---|---|---|
| 1 | This Verilator divides covered bins by all bins, while the standard averages the items of a covergroup | S2 | Own run of bins_tb.sv; the tool's verilated_covergroup.cpp source notes that the IEEE 1800 weighted average is not yet done. | holds |
| 2 | Functional coverage is written by engineers and captures interesting values | S1 | Functional Coverage. | holds |
| 3 | Verilator supports covergroups, value and transition bins | S2 | Covergroup Coverage. | holds |
| 4 | Run output shown | S2 | Own run of bins_tb.sv. | holds |
| 5 | Check yourself Q1: A bin is: a bucket of values to count | S2 | Coverpoints with value bins. | holds |
| 6 | Check yourself Q2: Who decides the bins?: You, from the specification | S1 | Functional coverage requires writing. | holds |
| 7 | Check yourself Q3: Functional coverage needs extra code: Yes | S1 | Functional Coverage. | holds |
| 8 | Check yourself Q4: From Code coverage: which is collected automatically?: Toggle | S1 | Code Coverage. | holds |

Runs: knowledge-src/covergroups-and-bins/bins_tb.sv, 2026-12-28, Verilator 5.053 devel: lint with --lint-only -Wall --timing -Wno-UNDRIVEN -Wno-UNUSEDSIGNAL clean (those two warnings come from the tool's own covergroup internals); --binary --coverage-user, then verilator_coverage. The page shows the output without Verilator's report lines.
Check pass: independent checker (agent check), 2026-12-28. The writing session applied the findings; the changed text had no second independent pass.
Domain pass: not needed.
Browser check: see the course's entry in site/README.md.
Review by: none, textbook only.
