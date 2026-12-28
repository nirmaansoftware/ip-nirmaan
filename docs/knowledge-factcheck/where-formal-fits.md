# Fact check: Where formal fits on a real chip (/knowledge/where-formal-fits/)

Date: 2026-12-28. Written by the builder (agent).

Misconception: Formal verification will replace simulation.
Figures and code: original. Drawn from the concept; nothing traced or copied.

## Sources

- S1: lowRISC contributors, Verification methodology, OpenTitan, undated, https://opentitan.org/book/doc/contributing/dv/methodology/index.html. Access: free, no login, read on 2026-12-28. Licence: not stated on the page. Copyright notice: none shown; used as: cited, not quoted.
- S2: lowRISC contributors, Formal property verification, OpenTitan, undated, https://opentitan.org/book/hw/formal/index.html. Access: free, no login, read on 2026-12-28. Licence: not stated on the page. Copyright notice: none shown; used as: cited, not quoted.

Quoted words belong to their authors and stay under the licence named for their source; this repository's LICENSE does not cover them.

## Claims

| # | Claim as on the page | Source | Where in the source | Verdict |
|---|---|---|---|---|
| 1 | Some OpenTitan blocks have formal testbenches with SystemVerilog assertions, beside UVM testbenches | S1 | Verification approaches. | holds |
| 2 | Formal assertion monitors are reused in UVM testbenches | S1 | Assertions. | holds |
| 3 | Unreachability analysis finds unreachable coverage objects | S1 | Unreachable coverage analysis. | holds |
| 4 | Connectivity tests use formal methods to verify system level connections | S2 | Running connectivity tests. | holds |
| 5 | Which block types suit formal | this lesson | General guidance reasoned from state size; not stated as a list by the sources. | holds |
| 6 | Check yourself Q1: A good first target for formal: an arbiter | S1 | Verification approaches. | holds |
| 7 | Check yourself Q2: Connectivity checking verifies: that listed connections exist | S2 | Running connectivity tests. | holds |
| 8 | Check yourself Q3: A formal unreachability check is used to: explain coverage holes that cannot be hit | S1 | Unreachable coverage analysis. | holds |
| 9 | Check yourself Q4: From Coverage closure and waivers: a gap that cannot occur is: waived with a reason | this site | Recall of an earlier lesson. | holds |

Runs: none; the pictures are drawn to explain.
Check pass: no independent pass. The writing session checked the claims against the source text as it wrote them.
Domain pass: not needed.
Browser check: see the course's entry in site/README.md.
Review by: none, textbook only.
