# Fact check: Factory and configuration database (/knowledge/factory-and-configuration/)

Date: 2026-12-28. Written by the builder (agent).

Misconception: To change a driver for one test you must edit the environment.
Figures and code: original. Drawn from the concept; nothing traced or copied.

## Sources

- S1: Accellera Systems Initiative, Universal Verification Methodology (UVM) 1.2 user's guide, Accellera, October 2015, https://www.accellera.org/images/downloads/standards/uvm/uvm_users_guide_1.2.pdf. Access: free, no login, read on 2026-12-28. Licence: Apache-2.0 (http://www.apache.org/licenses/). Copyright notice: Copyright 2011 to 2015 Accellera; used as: cited, not quoted.
- S2: lowRISC contributors, Verification coding style guide, lowRISC, undated, https://github.com/lowRISC/style-guides/blob/master/DVCodingStyle.md. Access: free, no login, read on 2026-12-28. Licence: CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/). Copyright notice: lowRISC contributors; used as: cited, not quoted.

Quoted words belong to their authors and stay under the licence named for their source; this repository's LICENSE does not cover them.

## Claims

| # | Claim as on the page | Source | Where in the source | Verdict |
|---|---|---|---|---|
| 1 | create returns the overridden type; overrides by type or instance | S1 | Section 6.2. | holds |
| 2 | uvm_config_db set and get, including virtual interfaces | S1 | Section 4.4.2. | holds |
| 3 | Success of a get must always be checked, with uvm_fatal on failure | S2 | Configuration Mechanism, rule 5. | holds |
| 4 | Run output shown | S1 | Own run of factory_tb.sv. | holds |
| 5 | Check yourself Q1: An override works only for objects made with: type_id::create | S1 | Section 6.2. | holds |
| 6 | Check yourself Q2: If a needed setting is not found, the testbench should: stop with a fatal error | S2 | Configuration Mechanism, rule 5. | holds |
| 7 | Check yourself Q3: config_db is commonly used to pass: a virtual interface | S1 | Section 4.4.2. | holds |
| 8 | Check yourself Q4: From Monitors and analysis ports: write is: a function that takes no time | S1 | Section 2.3.3. | holds |

Runs: knowledge-src/factory-and-configuration/factory_tb.sv, 2026-12-28: Verilator 5.053 devel with accellera-official/uvm-core (2020.3.1), verilator --binary --timing -Wno-fatal +define+UVM_NO_DPI, uvm_pkg.sv first; run with +UVM_NO_RELNOTES. The page shows the lines from this file. Not lint checked: the UVM library raises many lint warnings.
Check pass: independent checker (agent check), 2026-12-28. The writing session applied the findings; the changed text had no second independent pass.
Domain pass: not needed.
Browser check: see the course's entry in site/README.md.
Review by: none, textbook only.
