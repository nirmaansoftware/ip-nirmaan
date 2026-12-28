# Fact check: Why random (/knowledge/why-random/)

Date: 2026-12-28. Written by the builder (agent).

Misconception: Random tests are unplanned tests that need no checking.
Figures and code: original. Drawn from the concept; nothing traced or copied.

## Sources

- S1: Doulos, Testbench automation and constraints tutorial, Doulos, undated, https://www.doulos.com/knowhow/systemverilog/systemverilog-tutorials/testbench-automation-and-constraints-tutorial/. Access: free, no login, read on 2026-12-28. Licence: not stated on the page. Copyright notice: company page; used as: cited, not quoted.
- S2: Wikipedia contributors, SystemVerilog, Wikipedia, undated, https://en.wikipedia.org/wiki/SystemVerilog. Access: free, no login, read on 2026-12-28. Licence: CC BY-SA 4.0. Copyright notice: none shown; used as: cited, not quoted.
- S3: lowRISC contributors, Verification methodology, OpenTitan, undated, https://opentitan.org/book/doc/contributing/dv/methodology/index.html. Access: free, no login, read on 2026-12-28. Licence: Apache-2.0 (project documentation). Copyright notice: Copyright lowRISC contributors; used as: cited, not quoted.

Quoted words belong to their authors and stay under the licence named for their source; this repository's LICENSE does not cover them.

## Claims

| # | Claim as on the page | Source | Where in the source | Verdict |
|---|---|---|---|---|
| 1 | Directed testing uses specific values and can miss errors with certain addresses or data | S1 | Directed-Random Verification. | holds |
| 2 | Constraints control how random values are | S1 | Directed-Random Verification. | holds |
| 3 | Coverage measures how good a test is | S1 | Directed-Random Verification. | holds |
| 4 | Constrained random tests are run with many seeds | S3 | Nightly. | holds |
| 5 | The testbench must check results itself, here with scoreboards | S3 | Testbench description: scoreboards check the results. | holds |
| 6 | Run output shown | S1 | Own run of why_tb.sv. | holds |
| 7 | Check yourself Q1: A directed test: checks a case you chose | S1 | Directed-Random Verification. | holds |
| 8 | Check yourself Q2: Random stimulus without a checker: finds little, because nobody judges the results | S3 | Testbench description: scoreboards check the results. | holds |
| 9 | Check yourself Q3: What tells you which cases happened?: functional coverage | S1 | Using coverage to measure and guide verification. | holds |
| 10 | Check yourself Q4: From Classes and transaction objects: a class is often used here to hold: one operation and its fields | S1 | Using classes to represent data structures. | holds |

Runs: knowledge-src/why-random/why_tb.sv, 2026-12-28, Verilator 5.053 devel with the z3 solver on the path: lint with --lint-only -Wall --timing -Wno-UNUSEDSIGNAL clean (the tool does not see reads through a class); verilator --binary --timing -j 1, run, output shown on the page without Verilator's report lines.
Check pass: independent checker (agent check), 2026-12-28. The writing session applied the findings; the changed text had no second independent pass.
Domain pass: not needed.
Browser check: see the course's entry in site/README.md.
Review by: none, textbook only.
