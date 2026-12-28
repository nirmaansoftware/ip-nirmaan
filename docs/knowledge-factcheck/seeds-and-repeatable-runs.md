# Fact check: Seeds and repeatable runs (/knowledge/seeds-and-repeatable-runs/)

Date: 2026-12-28. Written by the builder (agent).

Misconception: A random failure cannot be reproduced.
Figures and code: original. Drawn from the concept; nothing traced or copied.

## Sources

- S1: Doug Smith, Random stability in SystemVerilog (summary page), Doulos, 2013, https://www.doulos.com/knowhow/systemverilog/random-stability-in-systemverilog/. Access: free, no login, read on 2026-12-28. Licence: not stated on the page. Copyright notice: company page; used as: cited, not quoted.
- S2: lowRISC contributors, Verification methodology, OpenTitan, undated, https://opentitan.org/book/doc/contributing/dv/methodology/index.html. Access: free, no login, read on 2026-12-28. Licence: Apache-2.0 (project documentation). Copyright notice: Copyright lowRISC contributors; used as: cited, not quoted.
- S3: Verilator authors, Verilator user's guide: verilator arguments, Verilator, undated, https://verilator.org/guide/latest/exe_verilator.html. Access: free, no login, read on 2026-12-28. Licence: not stated on the page. Copyright notice: none shown; used as: cited, not quoted.

Quoted words belong to their authors and stay under the licence named for their source; this repository's LICENSE does not cover them.

## Claims

| # | Claim as on the page | Source | Where in the source | Verdict |
|---|---|---|---|---|
| 1 | Reproducing random stimulus depends on random stability: thread locality and seeding | S1 | Summary. | holds |
| 2 | Nightly runs use many random seeds, 100 per test in OpenTitan | S2 | Nightly. | holds |
| 3 | +verilator+seed+value seeds the run; print seeds and allow rerunning | S3 | --x-assign and --x-initial. | holds |
| 4 | Run output shown | S3 | Own runs of seed_tb.sv. | holds |
| 5 | Check yourself Q1: To rerun a random failure you need: the seed and the same code | S1 | Random Stability abstract. | holds |
| 6 | Check yourself Q2: A regression runs a random test with: many seeds | S2 | Nightly. | holds |
| 7 | Check yourself Q3: In Verilator the seed is set: at run time | S3 | --x-initial and --x-assign. | holds |
| 8 | Check yourself Q4: From Constraints and the solver: constraints decide: which values are legal | S1 | Random Stability abstract. | holds |

Runs: knowledge-src/seeds-and-repeatable-runs/seed_tb.sv, 2026-12-28, Verilator 5.053 devel with the z3 solver on the path: lint with --lint-only -Wall --timing -Wno-UNUSEDSIGNAL clean (the tool does not see reads through a class); run with +verilator+seed+5, again with 5, then 9; verilator --binary --timing -j 1, run, output shown on the page without Verilator's report lines.
Check pass: no independent pass. The writing session checked the claims against the source text as it wrote them.
Domain pass: not needed.
Browser check: see the course's entry in site/README.md.
Review by: none, textbook only.
