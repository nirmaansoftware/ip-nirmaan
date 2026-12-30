# Fact check: Merging coverage and ranking tests (/knowledge/merging-coverage-and-ranking-tests/)

Date: 2026-12-28. Written by the builder (agent).

Misconception: Merged coverage is the average of the runs.
Figures and code: original. Drawn from the concept; nothing traced or copied.

## Sources

- S1: Verilator authors, Verilator user's guide: verilator_coverage, Verilator, undated, https://verilator.org/guide/latest/exe_verilator_coverage.html. Access: free, no login, read on 2026-12-28. Licence: LGPL-3.0 or Artistic-2.0. Copyright notice: Copyright 2026 by Wilson Snyder; used as: cited, not quoted.
- S2: lowRISC contributors, Verification methodology, OpenTitan, undated, https://opentitan.org/book/doc/contributing/dv/methodology/index.html. Access: free, no login, read on 2026-12-28. Licence: not stated on the page. Copyright notice: none shown; used as: cited, not quoted.

Quoted words belong to their authors and stay under the licence named for their source; this repository's LICENSE does not cover them.

## Claims

| # | Claim as on the page | Source | Where in the source | Verdict |
|---|---|---|---|---|
| 1 | verilator_coverage combines data files with --write | S1 | --write. | holds |
| 2 | --rank reports covered points, rank and points contributed; rank 0 means not needed to cover the points; it is marked experimental | S1 | --rank. | holds |
| 3 | OpenTitan merges coverage from all tests of a regression | S2 | Coverage collection. | holds |
| 4 | Only listed points are counted, and a random test varies with its seed | this lesson | Reasoning from how coverage and seeds work. | holds |
| 5 | Runs of one design version are merged | this lesson | Practice described as reasoning; points can change with the design. | holds |
| 6 | Run output shown | S1 | Own run of merge_tb.sv. | holds |
| 7 | Check yourself Q1: A point is covered in the merged data if: any run hit it | S1 | --write combines data files. | holds |
| 8 | Check yourself Q2: Rank 0 means the test: adds no point the others miss | S1 | --rank. | holds |
| 9 | Check yourself Q3: Two runs hit 50 percent each. Merged, they reach: between 50 and 100 | this lesson | Set arithmetic: the union of two halves. | holds |
| 10 | Check yourself Q4: From Coverage closure and waivers: what is done with a gap that cannot occur?: It is waived with a reason | S2 | Coverage, waivers. | holds |

Runs: knowledge-src/merging-coverage-and-ranking-tests/merge_tb.sv, 2026-12-28, Verilator 5.053 devel: lint with --lint-only -Wall --timing clean; built with --binary --assert --coverage-user; three runs, then verilator_coverage --write, --report summary and --rank. The page shows the output without Verilator's report lines.
Check pass: independent checker (agent check), 2026-12-28, sources reopened and examples rerun. The writing session applied the findings; the changed text had no second independent pass.
Domain pass: not needed.
Browser check: see the course's entry in site/README.md.
Review by: none, textbook only.
