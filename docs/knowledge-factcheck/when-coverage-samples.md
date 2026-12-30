# Fact check: When coverage samples (/knowledge/when-coverage-samples/)

Date: 2026-12-28. Written by the builder (agent).

Misconception: Coverage records every value a signal ever had.
Figures and code: original. Drawn from the concept; nothing traced or copied.

## Sources

- S1: lowRISC contributors, Verification methodology, OpenTitan, undated, https://opentitan.org/book/doc/contributing/dv/methodology/index.html. Access: free, no login, read on 2026-12-28. Licence: Apache-2.0 (project documentation). Copyright notice: Copyright lowRISC contributors; used as: cited, not quoted.
- S2: Verilator authors, Verilator user's guide: Simulating, coverage analysis, Verilator, undated, https://verilator.org/guide/latest/simulating.html. Access: free, no login, read on 2026-12-28. Licence: LGPL-3.0 or Artistic-2.0, as the page footer states. Copyright notice: Copyright 2026 by Wilson Snyder; used as: cited, not quoted.

Quoted words belong to their authors and stay under the licence named for their source; this repository's LICENSE does not cover them.

## Claims

| # | Claim as on the page | Source | Where in the source | Verdict |
|---|---|---|---|---|
| 1 | Covergroups are sampled in monitors or scoreboards, or inside RTL | S1 | Functional Coverage. | holds |
| 2 | A sampling event with an iff condition decides which edges are recorded | S2 | Own run of sample_tb.sv. | holds |
| 3 | Verilator builds covergroup points with --coverage-user | S2 | Covergroup Coverage. | holds |
| 4 | Run output shown | S2 | Own run of sample_tb.sv. | holds |
| 5 | Check yourself Q1: A covergroup records a value: when it is sampled | S2 | Own run shows the sampling rule deciding the figure. | holds |
| 6 | Check yourself Q2: For a handshake, sample on: valid and ready | S1 | Sampled in monitors. | holds |
| 7 | Check yourself Q3: Where is sampling often done?: In monitors and scoreboards | S1 | Functional Coverage. | holds |
| 8 | Check yourself Q4: From Crosses: a figure of 100 percent sampled on idle wires means: little, without checking the sampling | S1 | Coverage is a measure, not a proof. | holds |

Runs: knowledge-src/when-coverage-samples/sample_tb.sv, 2026-12-28, Verilator 5.053 devel: lint with --lint-only -Wall --timing -Wno-UNDRIVEN -Wno-UNUSEDSIGNAL clean (those two warnings come from the tool's own covergroup internals); --binary --coverage-user. The page shows the output without Verilator's report lines.
Check pass: independent checker (agent check), 2026-12-28. The writing session applied the findings; the changed text had no second independent pass.
Domain pass: not needed.
Browser check: see the course's entry in site/README.md.
Review by: none, textbook only.
