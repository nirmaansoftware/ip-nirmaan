# Fact check: Monitors, analysis ports and scoreboards (/knowledge/monitors-and-analysis-ports/)

Date: 2026-12-28. Written by the builder (agent).

Misconception: The scoreboard should ask the driver what was sent.
Figures and code: original. Drawn from the concept; nothing traced or copied.

## Sources

- S1: Accellera Systems Initiative, Universal Verification Methodology (UVM) 1.2 user's guide, Accellera, October 2015, https://www.accellera.org/images/downloads/standards/uvm/uvm_users_guide_1.2.pdf. Access: free, no login, read on 2026-12-28. Licence: Apache-2.0 (http://www.apache.org/licenses/). Copyright notice: Copyright 2011 to 2015 Accellera; used as: cited, not quoted.
- S2: Accellera and contributors, UVM reference library source (uvm-core, IEEE 1800.2-2020), Accellera, undated, https://github.com/accellera-official/uvm-core. Access: free, no login, read on 2026-12-28. Licence: Apache-2.0. Copyright notice: see NOTICE.txt in the repository; used as: cited, not quoted.
- S3: lowRISC contributors, Verification coding style guide, lowRISC, undated, https://github.com/lowRISC/style-guides/blob/master/DVCodingStyle.md. Access: free, no login, read on 2026-12-28. Licence: CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/). Copyright notice: lowRISC contributors; used as: cited, not quoted.

Quoted words belong to their authors and stay under the licence named for their source; this repository's LICENSE does not cover them.

## Claims

| # | Claim as on the page | Source | Where in the source | Verdict |
|---|---|---|---|---|
| 1 | Analysis port has write, calls connected exports, returns when none | S1 | Section 2.3.3.1. | holds |
| 2 | The monitor should not rely on state collected by the driver | S1 | Section 3.6. | holds |
| 3 | Scoreboard uses a reference model and compares | S1 | Section 1.1.4. | holds |
| 4 | uvm_subscriber provides an analysis_export and write | S2 | src/comps. | holds |
| 5 | A project guide has interface agents hold a monitor whose items a scoreboard consumes | S3 | uvm_scoreboard usage and Agents. | holds |
| 6 | Run output shown | S2 | Own run of score_tb.sv. | holds |
| 7 | Check yourself Q1: write on an unconnected analysis port: just returns | S1 | Section 2.3.3.1. | holds |
| 8 | Check yourself Q2: A monitor should: rebuild transactions from the interface | S1 | Section 1.1.9. | holds |
| 9 | Check yourself Q3: The scoreboard compares against: expected values from a reference model | S1 | Section 1.1.4. | holds |
| 10 | Check yourself Q4: From Queues and associative arrays: out of order responses with ids are matched with: an associative array | this site | Recall of an earlier lesson; see the fact-check file of queues-and-associative-arrays. | holds |

Runs: knowledge-src/monitors-and-analysis-ports/score_tb.sv, 2026-12-28: Verilator 5.053 devel with accellera-official/uvm-core (2020.3.1), verilator --binary --timing -Wno-fatal +define+UVM_NO_DPI, uvm_pkg.sv first; run with +UVM_NO_RELNOTES. The page shows the lines from this file. Not lint checked: the UVM library raises many lint warnings.
Check pass: independent checker (agent check), 2026-12-28. The writing session applied the findings; the changed text had no second independent pass.
Domain pass: not needed.
Browser check: see the course's entry in site/README.md.
Review by: none, textbook only.
