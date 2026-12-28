# Fact check: dist, soft and inline constraints (/knowledge/dist-soft-and-inline-constraints/)

Date: 2026-12-28. Written by the builder (agent).

Misconception: Random means every value is equally likely, and that is what you want.
Figures and code: original. Drawn from the concept; nothing traced or copied.

## Sources

- S1: Stuart Sutherland and Tom Fitzpatrick, Keeping up with chip: the proposed SystemVerilog 2012 standard, DVCon, hosted by Sutherland HDL, 2012, https://sutherland-hdl.com/papers/2012-DVCon_SystemVerilog-2012_paper.pdf. Access: free, no login, read on 2026-12-28. Licence: not stated in the paper. Copyright notice: authors' paper; used as: cited, not quoted.
- S2: Wikipedia contributors, SystemVerilog, Wikipedia, undated, https://en.wikipedia.org/wiki/SystemVerilog. Access: free, no login, read on 2026-12-28. Licence: CC BY-SA 4.0. Copyright notice: none shown; used as: cited, not quoted.
- S3: Doulos, Testbench automation and constraints tutorial, Doulos, undated, https://www.doulos.com/knowhow/systemverilog/systemverilog-tutorials/testbench-automation-and-constraints-tutorial/. Access: free, no login, read on 2026-12-28. Licence: not stated on the page. Copyright notice: company page; used as: cited, not quoted.
- S4: Accellera Systems Initiative, Universal Verification Methodology (UVM) 1.2 user's guide, Accellera, October 2015, https://www.accellera.org/images/downloads/standards/uvm/uvm_users_guide_1.2.pdf. Access: free, no login, read on 2026-12-28. Licence: Apache-2.0 (http://www.apache.org/licenses/). Copyright notice: Copyright 2011 to 2015 Accellera; used as: cited, not quoted.
- S5: Verification Guide, SystemVerilog distribution constraint, verificationguide.com, undated, https://verificationguide.com/?p=219. Access: free, no login, read on 2026-12-28. Licence: not stated on the page. Copyright notice: none shown; used as: cited, not quoted.

Quoted words belong to their authors and stay under the licence named for their source; this repository's LICENSE does not cover them.

## Claims

| # | Claim as on the page | Source | Where in the source | Verdict |
|---|---|---|---|---|
| 1 | Soft constraints are defaults that a conflicting randomize with overrides | S1 | Soft constraints. | holds |
| 2 | :/ shares a weight across a range | S5 | Text and example on the :/ operator. | holds |
| 3 | := gives the weight to every value in a range | S5 | Text and example on the := operator. | holds |
| 4 | dist is used with := in UVM item constraints | S4 | Data items. | holds |
| 5 | with adds constraints at the call | S3 | Writing the Testbench. | holds |
| 6 | Run output shown | S1 | Own run of dist_tb.sv. | holds |
| 7 | Check yourself Q1: In [1:14] :/ 20, each value in the range has weight: about 1.4 | S2 | Ethernet frame example. | holds |
| 8 | Check yourself Q2: A soft constraint: gives way to a conflicting with rule | S1 | Soft constraints. | holds |
| 9 | Check yourself Q3: Rules in randomize() with apply: to that call only | S3 | Writing the Testbench. | holds |
| 10 | Check yourself Q4: From Seeds and repeatable runs: the same seed, code and simulator give: the same draws | S3 | Writing the Testbench. | holds |

Runs: knowledge-src/dist-soft-and-inline-constraints/dist_tb.sv, 2026-12-28, Verilator 5.053 devel with the z3 solver on the path: lint with --lint-only -Wall --timing -Wno-UNUSEDSIGNAL clean (the tool does not see reads through a class); verilator --binary --timing -j 1, run, output shown on the page without Verilator's report lines.
Check pass: independent checker (agent check), 2026-12-28. The writing session applied the findings; the changed text had no second independent pass.
Domain pass: not needed.
Browser check: see the course's entry in site/README.md.
Review by: none, textbook only.
