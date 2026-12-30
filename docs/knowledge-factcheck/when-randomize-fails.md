# Fact check: When randomize fails (/knowledge/when-randomize-fails/)

Date: 2026-12-28. Written by the builder (agent).

Misconception: If randomization is impossible, the simulator stops.
Figures and code: original. Drawn from the concept; nothing traced or copied.

## Sources

- S1: Stuart Sutherland and Don Mills, More gotchas in Verilog and SystemVerilog, SNUG San Jose, hosted by Sutherland HDL, 2007, https://sutherland-hdl.com/papers/2007-SNUG-SanJose_gotcha_again_paper.pdf. Access: free, no login, read on 2026-12-28. Licence: not stated in the paper. Copyright notice: authors' paper; used as: cited, not quoted.
- S2: lowRISC contributors, Verification coding style guide, lowRISC, undated, https://github.com/lowRISC/style-guides/blob/master/DVCodingStyle.md. Access: free, no login, read on 2026-12-28. Licence: CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/). Copyright notice: lowRISC contributors; used as: cited, not quoted.
- S3: Wikipedia contributors, SystemVerilog, Wikipedia, undated, https://en.wikipedia.org/wiki/SystemVerilog. Access: free, no login, read on 2026-12-28. Licence: CC BY-SA 4.0. Copyright notice: none shown; used as: cited, not quoted.

Quoted words belong to their authors and stay under the licence named for their source; this repository's LICENSE does not cover them.

## Claims

| # | Claim as on the page | Source | Where in the source | Verdict |
|---|---|---|---|---|
| 1 | An unsolvable constraint leaves variables unrandomized and randomize returns 0 | S1 | Section 5.3. | holds |
| 2 | Do not wrap randomize in assert | S2 | Side effects in assert. | holds |
| 3 | With assertions switched off, a randomize call inside assert did not run | this lesson | Own run of assertoff_tb.sv, 2026-12-28, Verilator 5.053 with --assert: the field stayed 100. | holds |
| 4 | Name constraints | S2 | Randomization. | holds |
| 5 | This Verilator build changed a second, unconstrained field on a failed call | this lesson | Own run, 2026-12-28, Verilator 5.053 devel. | holds |
| 6 | constraint_mode turns a constraint on and off | S3 | Constraint control. | holds |
| 7 | Run output shown | S1 | Own run of fail_tb.sv. | holds |
| 8 | Check yourself Q1: A failed randomize(): returns 0 | S1 | Section 5.3. | holds |
| 9 | Check yourself Q2: After the failure the variables: keep their old values | S1 | Section 5.3. | holds |
| 10 | Check yourself Q3: Why not write assert(x.randomize())?: with assertions off the call may not happen | S2 | Do not assert the output of randomize. | holds |
| 11 | Check yourself Q4: From dist, soft and inline constraints: := gives the weight: to each value | S3 | Ethernet frame example. | holds |

Runs: knowledge-src/when-randomize-fails/fail_tb.sv, 2026-12-28, Verilator 5.053 devel with the z3 solver on the path: lint with --lint-only -Wall --timing -Wno-UNUSEDSIGNAL clean (the tool does not see reads through a class); verilator --binary --timing -j 1, run, output shown on the page without Verilator's report lines.
Check pass: independent checker (agent check), 2026-12-28. The writing session applied the findings; the changed text had no second independent pass.
Domain pass: not needed.
Browser check: see the course's entry in site/README.md.
Review by: none, textbook only.
