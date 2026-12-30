# Fact check: Why a methodology: the layered testbench (/knowledge/why-a-methodology/)

Date: 2026-12-28. Written by the builder (agent).

Misconception: UVM is a simulator or a tool you buy.
Figures and code: original. Drawn from the concept; nothing traced or copied.

## Sources

- S1: Accellera Systems Initiative, Universal Verification Methodology (UVM) 1.2 user's guide, Accellera, October 2015, https://www.accellera.org/images/downloads/standards/uvm/uvm_users_guide_1.2.pdf. Access: free, no login, read on 2026-12-28. Licence: Apache-2.0 (http://www.apache.org/licenses/). Copyright notice: Copyright 2011 to 2015 Accellera; used as: cited, not quoted.
- S2: lowRISC contributors, Verification methodology, OpenTitan, undated, https://opentitan.org/book/doc/contributing/dv/methodology/index.html. Access: free, no login, read on 2026-12-28. Licence: Apache-2.0 (project documentation). Copyright notice: Copyright lowRISC contributors; used as: cited, not quoted.

Quoted words belong to their authors and stay under the licence named for their source; this repository's LICENSE does not cover them.

## Claims

| # | Claim as on the page | Source | Where in the source | Verdict |
|---|---|---|---|---|
| 1 | Testbench, test, environment, scoreboard, agent, sequencer, sequence, driver, monitor roles | S1 | Sections 1.1.1 to 1.1.9. | holds |
| 2 | UVM provides base classes, utilities and macros | S1 | Section 1.2. | holds |
| 3 | OpenTitan builds UVM environments with reusable interface agents | S2 | UVM testbench and agents. | holds |
| 4 | Run output shown | S1 | Own run of layers_tb.sv. | holds |
| 5 | Check yourself Q1: UVM is: a class library and methodology | S1 | Section 1.2. | holds |
| 6 | Check yourself Q2: Which part turns transactions into pin activity?: driver | S1 | Section 1.1.8. | holds |
| 7 | Check yourself Q3: Where is the agent?: inside the environment | S1 | Sections 1.1.3 and 1.1.5. | holds |
| 8 | Check yourself Q4: From Interfaces and virtual interfaces: a driver reaches wires through: a virtual interface | S1 | Sections 3.3 and 3.6. | holds |

Runs: knowledge-src/why-a-methodology/layers_tb.sv, 2026-12-28: Verilator 5.053 devel with accellera-official/uvm-core (2020.3.1), verilator --binary --timing -Wno-fatal +define+UVM_NO_DPI, uvm_pkg.sv first; run with +UVM_NO_RELNOTES. The page shows the lines from this file. Not lint checked: the UVM library raises many lint warnings.
Check pass: independent checker (agent check), 2026-12-28. The writing session applied the findings; the changed text had no second independent pass.
Domain pass: not needed.
Browser check: see the course's entry in site/README.md.
Review by: none, textbook only.
