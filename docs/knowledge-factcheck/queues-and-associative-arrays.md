# Fact check: Queues and associative arrays for scoreboards (/knowledge/queues-and-associative-arrays/)

Date: 2026-12-28. Written by the builder (agent).

Misconception: If every response matched, the test passed.
Figures and code: original. Drawn from the concept; nothing traced or copied.

## Sources

- S1: Wikipedia contributors, SystemVerilog, Wikipedia, undated, https://en.wikipedia.org/wiki/SystemVerilog. Access: free, no login, read on 2026-12-28. Licence: CC BY-SA 4.0. Copyright notice: none shown; used as: cited, not quoted.
- S2: Accellera Systems Initiative, Universal Verification Methodology (UVM) 1.2 user's guide, Accellera, October 2015, https://www.accellera.org/images/downloads/standards/uvm/uvm_users_guide_1.2.pdf. Access: free, no login, read on 2026-12-28. Licence: all rights reserved. Copyright notice: Copyright 2011 to 2015 Accellera; used as: cited, not quoted.
- S3: lowRISC contributors, Verification coding style guide, lowRISC, undated, https://github.com/lowRISC/style-guides/blob/master/DVCodingStyle.md. Access: free, no login, read on 2026-12-28. Licence: CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/). Copyright notice: lowRISC contributors; used as: cited, not quoted.

Quoted words belong to their authors and stay under the licence named for their source; this repository's LICENSE does not cover them.

## Claims

| # | Claim as on the page | Source | Where in the source | Verdict |
|---|---|---|---|---|
| 1 | SystemVerilog offers associative arrays and queues, used for scoreboarding | S1 | Data types. | holds |
| 2 | An associative array reads out in key order; a queue adds and removes at either end | S1 | Data types. | holds |
| 3 | Do not use wildcard indexed associative arrays | S3 | Associative Arrays. | holds |
| 4 | A scoreboard verifies functional operation | S2 | Section 4.9. | holds |
| 5 | Run output shown | S1 | Own run of sb_tb.sv. | holds |
| 6 | Check yourself Q1: Responses return out of order, each with an id. Use: an associative array by id | S1 | Arrays; queues. | holds |
| 7 | Check yourself Q2: A queue is good at: adding and removing at the ends | S1 | Queue description. | holds |
| 8 | Check yourself Q3: A request that never gets a response is found by: checking what is left at the end | S2 | Scoreboard section. | holds |
| 9 | Check yourself Q4: From Classes and transaction objects: before storing a reused object you should: copy it | S2 | Scoreboard stores data items. | holds |

Runs: knowledge-src/queues-and-associative-arrays/sb_tb.sv, 2026-12-28, Verilator 5.053 devel: lint with --lint-only -Wall --timing clean; verilator --binary --timing -j 1, run, output shown on the page without Verilator's report lines.
Check pass: no independent pass. The writing session checked the claims against the source text as it wrote them.
Domain pass: not needed.
Browser check: see the course's entry in site/README.md.
Review by: none, textbook only.
