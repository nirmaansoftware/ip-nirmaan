# Fact check: Reading a UVM log (/knowledge/reading-a-uvm-log/)

Date: 2026-12-28. Written by the builder (agent).

Misconception: The last error in the log is the one to debug.
Figures and code: original. Drawn from the concept; nothing traced or copied.

## Sources

- S1: Accellera Systems Initiative, Universal Verification Methodology (UVM) 1.2 user's guide, Accellera, October 2015, https://www.accellera.org/images/downloads/standards/uvm/uvm_users_guide_1.2.pdf. Access: free, no login, read on 2026-12-28. Licence: Apache-2.0 (http://www.apache.org/licenses/). Copyright notice: Copyright 2011 to 2015 Accellera; used as: cited, not quoted.
- S2: Accellera and contributors, UVM reference library source (uvm-core, IEEE 1800.2-2020), Accellera, undated, https://github.com/accellera-official/uvm-core. Access: free, no login, read on 2026-12-28. Licence: Apache-2.0. Copyright notice: see NOTICE.txt in the repository; used as: cited, not quoted.
- S3: lowRISC contributors, Verification coding style guide, lowRISC, undated, https://github.com/lowRISC/style-guides/blob/master/DVCodingStyle.md. Access: free, no login, read on 2026-12-28. Licence: CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/). Copyright notice: lowRISC contributors; used as: cited, not quoted.

Quoted words belong to their authors and stay under the licence named for their source; this repository's LICENSE does not cover them.

## Claims

| # | Claim as on the page | Source | Where in the source | Verdict |
|---|---|---|---|---|
| 1 | +UVM_TESTNAME and +UVM_VERBOSITY are read at run time | S1 | Sections 6.6.3.1 and 6.6.3.2. | holds |
| 2 | Severities INFO, WARNING, ERROR, FATAL are counted in a report summary | S2 | src/base/uvm_report_server.svh and own run. | holds |
| 3 | A project guide asks for the UVM message macros rather than $display | S3 | Logging rules. | holds |
| 4 | Run output shown | S2 | Own run of log_tb.sv. | holds |
| 5 | Check yourself Q1: A UVM_HIGH message at default verbosity is: hidden | S1 | Section 6.6.3.2. | holds |
| 6 | Check yourself Q2: Debugging starts at: the first error | S2 | Own run: messages are in time order. | holds |
| 7 | Check yourself Q3: +UVM_TESTNAME chooses: the test class | S1 | Section 6.6.3.1. | holds |
| 8 | Check yourself Q4: From Phases and objections: a test ending at time 0 with no checks suggests: a missing objection | S2 | src/base/uvm_objection.svh and the task phase code. | holds |

Runs: knowledge-src/reading-a-uvm-log/log_tb.sv, 2026-12-28: Verilator 5.053 devel with accellera-official/uvm-core (2020.3.1), verilator --binary --timing -Wno-fatal +define+UVM_NO_DPI, uvm_pkg.sv first; run with +UVM_NO_RELNOTES. The page shows the lines from this file. Not lint checked: the UVM library raises many lint warnings.
Check pass: independent checker (agent check), 2026-12-28. The writing session applied the findings; the changed text had no second independent pass.
Domain pass: not needed.
Browser check: see the course's entry in site/README.md.
Review by: none, textbook only.
