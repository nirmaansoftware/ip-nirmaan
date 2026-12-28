# Fact check: Phases and objections (/knowledge/uvm-phases-and-objections/)

Date: 2026-12-28. Written by the builder (agent).

Misconception: The run phase lasts as long as any component still has something to do.
Figures and code: original. Drawn from the concept; nothing traced or copied.

## Sources

- S1: Accellera Systems Initiative, Universal Verification Methodology (UVM) 1.2 user's guide, Accellera, October 2015, https://www.accellera.org/images/downloads/standards/uvm/uvm_users_guide_1.2.pdf. Access: free, no login, read on 2026-12-28. Licence: Apache-2.0 (http://www.apache.org/licenses/). Copyright notice: Copyright 2011 to 2015 Accellera; used as: cited, not quoted.
- S2: Accellera and contributors, UVM reference library source (uvm-core, IEEE 1800.2-2020), Accellera, undated, https://github.com/accellera-official/uvm-core. Access: free, no login, read on 2026-12-28. Licence: Apache-2.0. Copyright notice: see NOTICE.txt in the repository; used as: cited, not quoted.
- S3: lowRISC contributors, Verification coding style guide, lowRISC, undated, https://github.com/lowRISC/style-guides/blob/master/DVCodingStyle.md. Access: free, no login, read on 2026-12-28. Licence: CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/). Copyright notice: lowRISC contributors; used as: cited, not quoted.

Quoted words belong to their authors and stay under the licence named for their source; this repository's LICENSE does not cover them.

## Claims

| # | Claim as on the page | Source | Where in the source | Verdict |
|---|---|---|---|---|
| 1 | Objections synchronise the end of a phase; it ends when all are dropped | S1 | Section 3.11. | holds |
| 2 | build is a top-down phase, connect and report are bottom-up, run is a task phase | S2 | src/base/uvm_common_phases.svh. | holds |
| 3 | Monitors may object in phase_ready_to_end | S3 | Objections and Coordinating End of Test. | holds |
| 4 | Run output shown | S2 | Own run of phase_tb.sv. | holds |
| 5 | Check yourself Q1: Build phase order is: parent first | S2 | uvm_build_phase is a top-down phase. | holds |
| 6 | Check yourself Q2: The run phase ends when: all objections are dropped | S1 | Section 3.11. | holds |
| 7 | Check yourself Q3: A sign of a missing objection: a test that ends at time 0 and checks nothing | S2 | src/base/uvm_objection.svh and the task phase code: with no objection the phase ends at once. | holds |
| 8 | Check yourself Q4: From Sequences, sequencer and driver: a driver loop ends: never by itself | S1 | Section 3.5.1. | holds |

Runs: knowledge-src/uvm-phases-and-objections/phase_tb.sv, 2026-12-28: Verilator 5.053 devel with accellera-official/uvm-core (2020.3.1), verilator --binary --timing -Wno-fatal +define+UVM_NO_DPI, uvm_pkg.sv first; run with +UVM_NO_RELNOTES. The page shows the lines from this file. Not lint checked: the UVM library raises many lint warnings.
Check pass: independent checker (agent check), 2026-12-28. The writing session applied the findings; the changed text had no second independent pass.
Domain pass: not needed.
Browser check: see the course's entry in site/README.md.
Review by: none, textbook only.
