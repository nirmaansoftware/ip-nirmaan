# Fact check: Verification IP (/knowledge/verification-ip/)

Date: 2026-12-28. Written by the builder (agent).

Misconception: Verification IP is part of the chip.
Figures and code: original. Drawn from the concept; nothing traced or copied.

## Sources

- S1: Accellera Systems Initiative, Universal Verification Methodology (UVM) 1.2 user's guide, Accellera, October 2015, https://www.accellera.org/images/downloads/standards/uvm/uvm_users_guide_1.2.pdf. Access: free, no login, read on 2026-12-28. Licence: Apache-2.0 (http://www.apache.org/licenses/). Copyright notice: Copyright 2011 to 2015 Accellera; used as: cited, not quoted.
- S2: lowRISC contributors, Verification methodology, OpenTitan, undated, https://opentitan.org/book/doc/contributing/dv/methodology/index.html. Access: free, no login, read on 2026-12-28. Licence: Apache-2.0 (project documentation). Copyright notice: Copyright lowRISC contributors; used as: cited, not quoted.

Quoted words belong to their authors and stay under the licence named for their source; this repository's LICENSE does not cover them.

## Claims

| # | Claim as on the page | Source | Where in the source | Verdict |
|---|---|---|---|---|
| 1 | An agent groups sequencer, driver and monitor and works active or passive | S1 | Sections 1.1.5 and 3.8.1. | holds |
| 2 | OpenTitan keeps reusable interface agents, for example for UART and TileLink | S2 | Interface agents. | holds |
| 3 | Run output shown | S1 | Own run of vip_tb.sv. | holds |
| 4 | Check yourself Q1: Verification IP is: testbench code for a protocol | S1 | Chapter 4, using verification components. | holds |
| 5 | Check yourself Q2: A passive agent contains: monitor only | S1 | Section 3.8.1. | holds |
| 6 | Check yourself Q3: Active mode is used when: the agent must drive the interface | S1 | Section 3.8.1. | holds |
| 7 | Check yourself Q4: From Factory and configuration database: the mode is usually given through: configuration | S1 | Section 4.4.2. | holds |

Runs: knowledge-src/verification-ip/vip_tb.sv, 2026-12-28: Verilator 5.053 devel with accellera-official/uvm-core (2020.3.1), verilator --binary --timing -Wno-fatal +define+UVM_NO_DPI, uvm_pkg.sv first; run with +UVM_NO_RELNOTES. The page shows the lines from this file. Not lint checked: the UVM library raises many lint warnings.
Check pass: independent checker (agent check), 2026-12-28. The writing session applied the findings; the changed text had no second independent pass.
Domain pass: not needed.
Browser check: see the course's entry in site/README.md.
Review by: none, textbook only.
