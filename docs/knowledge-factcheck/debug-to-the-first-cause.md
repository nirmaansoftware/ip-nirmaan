# Fact check: Debug to the first cause (/knowledge/debug-to-the-first-cause/)

Date: 2026-12-28. Written by the builder (agent).

Misconception: The place where the test fails is the place where the bug is.
Figures and code: original. Drawn from the concept; nothing traced or copied.

## Sources

- S1: Andreas Zeller, Introduction to debugging, The Debugging Book, undated, https://www.debuggingbook.org/html/Intro_Debugging.html. Access: free, no login, read on 2026-12-28. Licence: CC BY-NC-SA 4.0 https://creativecommons.org/licenses/by-nc-sa/4.0/. Copyright notice: Copyright Andreas Zeller; used as: cited, not quoted.
- S2: Stuart Sutherland, Who put assertions in my RTL code? And why? (SNUG Silicon Valley), Sutherland HDL, 2015, https://sutherland-hdl.com/papers/2015-SNUG-SV_SVA-for-RTL-Designers_paper.pdf. Access: free, no login, read on 2026-12-28. Licence: not stated. Copyright notice: author and Sutherland HDL; used as: cited, not quoted.

Quoted words belong to their authors and stay under the licence named for their source; this repository's LICENSE does not cover them.

## Claims

| # | Claim as on the page | Source | Where in the source | Verdict |
|---|---|---|---|---|
| 1 | Defect, fault and failure, and how a fault propagates into a failure | S1 | From Defect to Failure. | holds |
| 2 | Not every defect causes a failure | S1 | From Defect to Failure. | holds |
| 3 | A defect is found by tracing faults back to a step with correct input and faulty output | S1 | From Failure to Defect. | holds |
| 4 | Debugging by hypothesis, prediction and experiment | S1 | The Scientific Method. | holds |
| 5 | A check on an internal condition reports when and where a value breaks what was assumed | S2 | Section 3. | holds |
| 6 | Run output shown | S1 | Own runs of fifo_tb.sv. | holds |
| 7 | Check yourself Q1: A fault, in these names, is: a wrong value in the running state | S1 | From Defect to Failure. | holds |
| 8 | Check yourself Q2: You have found the defect when: right inputs to a step give a wrong result | S1 | From Failure to Defect. | holds |
| 9 | Check yourself Q3: A prediction that turns out false: removes or changes the hypothesis | S1 | The Scientific Method. | holds |
| 10 | Check yourself Q4: From Immediate and concurrent assertions: an assertion reports: when and where the rule broke | S2 | Section 3. | holds |

Runs: knowledge-src/debug-to-the-first-cause/fifo_tb.sv, 2026-12-28, Verilator 5.053 devel: lint with --lint-only -Wall --timing clean; built with --binary --timing; run without and with +CHECK. The page shows the output without Verilator's report lines.
Check pass: independent checker (agent check), 2026-12-28, sources reopened and examples rerun. The writing session applied the findings; the changed text had no second independent pass.
Domain pass: not needed.
Browser check: see the course's entry in site/README.md.
Review by: none, textbook only.
