# Fact check: Constraints and the solver (/knowledge/constraints-and-the-solver/)

Date: 2026-12-28. Written by the builder (agent).

Misconception: Constraints run top to bottom like assignments.
Figures and code: original. Drawn from the concept; nothing traced or copied.

## Sources

- S1: Doulos, Testbench automation and constraints tutorial, Doulos, undated, https://www.doulos.com/knowhow/systemverilog/systemverilog-tutorials/testbench-automation-and-constraints-tutorial/. Access: free, no login, read on 2026-12-28. Licence: not stated on the page. Copyright notice: company page; used as: cited, not quoted.
- S2: Wikipedia contributors, SystemVerilog, Wikipedia, undated, https://en.wikipedia.org/wiki/SystemVerilog. Access: free, no login, read on 2026-12-28. Licence: CC BY-SA 4.0. Copyright notice: none shown; used as: cited, not quoted.
- S3: Stuart Sutherland and Don Mills, More gotchas in Verilog and SystemVerilog, SNUG San Jose, hosted by Sutherland HDL, 2007, https://sutherland-hdl.com/papers/2007-SNUG-SanJose_gotcha_again_paper.pdf. Access: free, no login, read on 2026-12-28. Licence: not stated in the paper. Copyright notice: authors' paper; used as: cited, not quoted.
- S4: lowRISC contributors, Verification coding style guide, lowRISC, undated, https://github.com/lowRISC/style-guides/blob/master/DVCodingStyle.md. Access: free, no login, read on 2026-12-28. Licence: CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/). Copyright notice: lowRISC contributors; used as: cited, not quoted.

Quoted words belong to their authors and stay under the licence named for their source; this repository's LICENSE does not cover them.

## Claims

| # | Claim as on the page | Source | Where in the source | Verdict |
|---|---|---|---|---|
| 1 | Constraints describe properties and the solver chooses values that satisfy them | S1 | Generation (randomize). | holds |
| 2 | Only rand and randc properties are randomized | S3 | Section 5.1. | holds |
| 3 | randc takes every value once before repeating; solving is NP-hard in general | S2 | Constrained random generation. | holds |
| 4 | lo < med < hi evaluates left to right | S3 | Section 5.2. | holds |
| 5 | Avoid loops in constraints where possible | S4 | Randomization. | holds |
| 6 | Run output shown | S1 | Own run of solve_tb.sv. | holds |
| 7 | Check yourself Q1: A constraint is: a condition the values must satisfy | S1 | Generation (randomize). | holds |
| 8 | Check yourself Q2: Which fields get new values from randomize()?: those marked rand or randc | S3 | Section 5.1. | holds |
| 9 | Check yourself Q3: lo < med < hi means: (lo < med) < hi | S3 | Section 5.2. | holds |
| 10 | Check yourself Q4: From Why random: a directed test: is chosen by the writer | S1 | Directed-Random Verification. | holds |

Runs: knowledge-src/constraints-and-the-solver/solve_tb.sv, 2026-12-28, Verilator 5.053 devel with the z3 solver on the path: lint with --lint-only -Wall --timing -Wno-UNUSEDSIGNAL clean (the tool does not see reads through a class) except one WIDTHEXPAND warning on the deliberate lo < med < hi line, which is the lesson's point; built with -Wno-WIDTHEXPAND; verilator --binary --timing -j 1, run, output shown on the page without Verilator's report lines.
Check pass: independent checker (agent check), 2026-12-28. The writing session applied the findings; the changed text had no second independent pass.
Domain pass: not needed.
Browser check: see the course's entry in site/README.md.
Review by: none, textbook only.
