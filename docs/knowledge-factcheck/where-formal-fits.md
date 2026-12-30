# Fact check: Where formal fits on a real chip (/knowledge/where-formal-fits/)

Date: 2026-12-28. Written by the builder (agent).

Misconception: Formal verification will replace simulation.
Figures and code: original. Drawn from the concept; nothing traced or copied.

## Sources

- S1: lowRISC contributors, Verification methodology, OpenTitan, undated, https://opentitan.org/book/doc/contributing/dv/methodology/index.html. Access: free, no login, read on 2026-12-28. Licence: not stated on the page. Copyright notice: none shown; used as: cited, not quoted.
- S2: lowRISC contributors, Assertions, OpenTitan, undated, https://opentitan.org/book/hw/formal/index.html. Access: free, no login, read on 2026-12-28. Licence: not stated on the page. Copyright notice: none shown; used as: cited, not quoted.
- S3: Wikipedia contributors, Model checking, Wikipedia, undated, https://en.wikipedia.org/wiki/Model_checking. Access: free, no login, read on 2026-12-28. Licence: CC BY-SA 4.0 https://creativecommons.org/licenses/by-sa/4.0/. Copyright notice: none shown; used as: cited, not quoted.
- S4: Wikipedia contributors, Formal verification, Wikipedia, undated, https://en.wikipedia.org/wiki/Formal_verification. Access: free, no login, read on 2026-12-28. Licence: CC BY-SA 4.0 https://creativecommons.org/licenses/by-sa/4.0/. Copyright notice: none shown; used as: cited, not quoted.
- S5: Dan Gisselquist, Getting started with formal methods, ZipCPU, 2017, https://zipcpu.com/blog/2017/10/19/formal-intro.html. Access: free, no login, read on 2026-12-28. Licence: not stated. Copyright notice: none shown; used as: cited, not quoted.

Quoted words belong to their authors and stay under the licence named for their source; this repository's LICENSE does not cover them.

## Claims

| # | Claim as on the page | Source | Where in the source | Verdict |
|---|---|---|---|---|
| 1 | Some OpenTitan blocks have formal testbenches with SystemVerilog assertions, beside UVM testbenches | S1 | Language and Tool Selection. | holds |
| 2 | Formal assertion monitors are reused in UVM testbenches | S1 | Assertions. | holds |
| 3 | Unreachability analysis finds unreachable coverage objects | S1 | Unreachable coverage analysis. | holds |
| 4 | Connectivity tests use formal methods to verify system level connections | S2 | Running connectivity tests. | holds |
| 5 | Large state spaces are the main limit of formal methods | S3 | Techniques section, state explosion. | holds |
| 6 | Formal verification is used on digital circuits with internal memory | S4 | Opening section. | holds |
| 7 | A FIFO is a block where formal found bugs that tests had missed | S5 | Opening story. | holds |
| 8 | Which block types suit formal | this lesson | Reasoned from state size; not stated as a list by the sources. | holds |
| 9 | Check yourself Q1: A good first target for formal: an arbiter | this lesson | Reasoned from state explosion, S3. | holds |
| 10 | Check yourself Q2: Connectivity checking verifies: that listed connections exist | S2 | Running connectivity tests. | holds |
| 11 | Check yourself Q3: A formal unreachability check is used to: explain coverage holes that cannot be hit | S1 | Unreachable coverage analysis. | holds |
| 12 | Check yourself Q4: From Coverage closure and waivers: a gap that cannot occur is: waived with a reason | this site | Recall of an earlier lesson. | holds |

Runs: none; the pictures are drawn to explain.
Check pass: independent agent, 2026-12-28. Every source reopened and every run repeated; its findings were applied afterwards, and the applied text had no second pass.
Domain pass: not needed.
Browser check: see the course's entry in site/README.md.
Review by: none, textbook only.
