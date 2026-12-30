# Fact check: Coverage closure and waivers (/knowledge/coverage-closure-and-waivers/)

Date: 2026-12-28. Written by the builder (agent).

Misconception: The goal is to make the percentage reach the target by any means.
Figures and code: original. Drawn from the concept; nothing traced or copied.

## Sources

- S1: lowRISC contributors, Verification methodology, OpenTitan, undated, https://opentitan.org/book/doc/contributing/dv/methodology/index.html. Access: free, no login, read on 2026-12-28. Licence: Apache-2.0 (project documentation). Copyright notice: Copyright lowRISC contributors; used as: cited, not quoted.
- S2: Verilator authors, Verilator user's guide: Simulating, coverage analysis, Verilator, undated, https://verilator.org/guide/latest/simulating.html. Access: free, no login, read on 2026-12-28. Licence: LGPL-3.0 or Artistic-2.0, as the page footer states. Copyright notice: Copyright 2026 by Wilson Snyder; used as: cited, not quoted.
- S3: lowRISC contributors, Project stage checklists, OpenTitan, undated, https://opentitan.org/book/doc/project_governance/checklist/index.html. Access: free, no login, read on 2026-12-28. Licence: Apache-2.0 (project documentation). Copyright notice: Copyright lowRISC contributors; used as: cited, not quoted.

Quoted words belong to their authors and stay under the licence named for their source; this repository's LICENSE does not cover them.

## Claims

| # | Claim as on the page | Source | Where in the source | Verdict |
|---|---|---|---|---|
| 1 | Coverage from all regression tests is merged for analysis | S1 | Coverage Collection. | holds |
| 2 | Gaps are waived or closed by testing, with the designer; the goal is 100 percent of applicable metrics | S1 | Coverage Collection. | holds |
| 3 | Coverage flushes out design bugs and deficiencies | S1 | Why do we need coverage. | holds |
| 4 | Code and functional coverage targets of 90 percent at stage V2 | S3 | SIM_CODE_COVERAGE_V2, SIM_FUNCTIONAL_COVERAGE_V2. | holds |
| 5 | Verilator can suppress coverage for chosen code | S2 | Suppressing Coverage. | holds |
| 6 | Check yourself Q1: A waiver needs: a reason | S1 | Waived: no need to cover. | holds |
| 7 | Check yourself Q2: Coverage from many tests is: merged, then analysed | S1 | Merged into a database. | holds |
| 8 | Check yourself Q3: A gap that should be reachable and is not: may be a design bug | S1 | Coverage flushes out flaws. | holds |
| 9 | Check yourself Q4: From Code coverage: a missing feature shows up in code coverage: never by itself | S1 | Do we need both types. | holds |

Runs: none; the pictures are drawn to explain.
Check pass: independent checker (agent check), 2026-12-28. The writing session applied the findings; the changed text had no second independent pass.
Domain pass: not needed.
Browser check: see the course's entry in site/README.md.
Review by: none, textbook only.
