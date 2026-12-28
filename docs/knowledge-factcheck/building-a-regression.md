# Fact check: Building a regression (/knowledge/building-a-regression/)

Date: 2026-12-28. Written by the builder (agent).

Misconception: A test that passed once stays passed.
Figures and code: original. Drawn from the concept; nothing traced or copied.

## Sources

- S1: lowRISC contributors, Verification methodology, OpenTitan, undated, https://opentitan.org/book/doc/contributing/dv/methodology/index.html. Access: free, no login, read on 2026-12-28. Licence: not stated on the page. Copyright notice: none shown; used as: cited, not quoted.
- S2: lowRISC contributors, Development checklist, OpenTitan, undated, https://opentitan.org/book/doc/project_governance/checklist/index.html. Access: free, no login, read on 2026-12-28. Licence: not stated on the page. Copyright notice: none shown; used as: cited, not quoted.
- S3: Wikipedia contributors, Regression testing, Wikipedia, undated, https://en.wikipedia.org/wiki/Regression_testing. Access: free, no login, read on 2026-12-28. Licence: CC BY-SA 4.0 https://creativecommons.org/licenses/by-sa/4.0/. Copyright notice: none shown; used as: cited, not quoted.
- S4: Verilator authors, Verilator user's guide: simulation runtime arguments, Verilator, undated, https://verilator.org/guide/latest/exe_sim.html. Access: free, no login, read on 2026-12-28. Licence: LGPL-3.0 or Artistic-2.0. Copyright notice: Copyright 2026 by Wilson Snyder; used as: cited, not quoted.

Quoted words belong to their authors and stay under the licence named for their source; this repository's LICENSE does not cover them.

## Claims

| # | Claim as on the page | Source | Where in the source | Verdict |
|---|---|---|---|---|
| 1 | Regression testing is running tests again to check that changes did not break what worked | S3 | Opening section. | holds |
| 2 | Sanity or smoke regressions are small and frequent; nightly regressions run everything with many seeds | S1 | Regressions and Nightly. | holds |
| 3 | OpenTitan runs 100 seeds per constrained random test, a number it calls arbitrary | S1 | Nightly. | holds |
| 4 | The number of iterations depends on coverage, mean time between failures and compute | S2 | SIM_NIGHTLY_REGRESSION_SETUP. | holds |
| 5 | Nightly results should be ready the next morning for triage | S2 | SIM_NIGHTLY_REGRESSION_SETUP. | holds |
| 6 | A run with no verdict must count as a failure | this lesson | Reasoning: a crash prints nothing. | holds |
| 7 | Run output shown | S4 | Own run of regress.py. | holds |
| 8 | Check yourself Q1: A regression is: tests run again as the design changes | S3 | Opening section. | holds |
| 9 | Check yourself Q2: A smoke regression is: small and quick | S1 | Regressions, sanity. | holds |
| 10 | Check yourself Q3: To repeat a random failure, the report needs: the test and the seed | S4 | +verilator+seed. | holds |
| 11 | Check yourself Q4: From Seeds and repeatable runs: the same seed, code and simulator give: the same values | S4 | +verilator+seed. | holds |

Runs: knowledge-src/building-a-regression/regress.py, 2026-12-28, Verilator 5.053 devel: python3 regress.py built clamp_tb.sv with --binary --timing and ran seeds 1 to 10. The page shows the output without Verilator's report lines.
Check pass: independent checker (agent check), 2026-12-28, sources reopened and examples rerun. The writing session applied the findings; the changed text had no second independent pass.
Domain pass: not needed.
Browser check: see the course's entry in site/README.md.
Review by: none, textbook only.
