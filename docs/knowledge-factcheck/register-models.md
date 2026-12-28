# Fact check: Register models (/knowledge/register-models/)

Date: 2026-12-28. Written by the builder (agent).

Misconception: The register model reads the real value out of the design by itself.
Figures and code: original. Drawn from the concept; nothing traced or copied.

## Sources

- S1: Accellera Systems Initiative, Universal Verification Methodology (UVM) 1.2 user's guide, Accellera, October 2015, https://www.accellera.org/images/downloads/standards/uvm/uvm_users_guide_1.2.pdf. Access: free, no login, read on 2026-12-28. Licence: all rights reserved. Copyright notice: Copyright 2011 to 2015 Accellera; used as: cited, not quoted.
- S2: lowRISC contributors, Verification methodology, OpenTitan, undated, https://opentitan.org/book/doc/contributing/dv/methodology/index.html. Access: free, no login, read on 2026-12-28. Licence: Apache-2.0 (project documentation). Copyright notice: Copyright lowRISC contributors; used as: cited, not quoted.

Quoted words belong to their authors and stay under the licence named for their source; this repository's LICENSE does not cover them.

## Claims

| # | Claim as on the page | Source | Where in the source | Verdict |
|---|---|---|---|---|
| 1 | The register layer gives an object model of registers and memories, with front and back door access | S1 | Section 5.1. | holds |
| 2 | The mirror is updated on reads and writes and is not a scoreboard | S1 | Section 5.2.2. | holds |
| 3 | Models are normally generated | S1 | Section 5.1. | holds |
| 4 | OpenTitan generates RAL models with reggen | S2 | UVM Register Abstraction Layer. | holds |
| 5 | Run output shown | S1 | Own run of reg_tb.sv. | holds |
| 6 | Check yourself Q1: The mirrored value is: what the model believes | S1 | Section 5.2.2. | holds |
| 7 | Check yourself Q2: Register models are usually: generated from a specification | S1 | Section 5.1. | holds |
| 8 | Check yourself Q3: A mirror can check a value the hardware updated: no, not by itself | S1 | Section 5.2.2. | holds |
| 9 | Check yourself Q4: From Factory and configuration database: an override needs: type_id::create | S1 | Section 6.2. | holds |

Runs: knowledge-src/register-models/reg_tb.sv, 2026-12-28: Verilator 5.053 devel with accellera-official/uvm-core (2020.3.1), verilator --binary --timing -Wno-fatal +define+UVM_NO_DPI, uvm_pkg.sv first; run with +UVM_NO_RELNOTES. The page shows the lines from this file. Not lint checked: the UVM library raises many lint warnings.
Check pass: no independent pass. The writing session checked the claims against the source text as it wrote them.
Domain pass: not needed.
Browser check: see the course's entry in site/README.md.
Review by: none, textbook only.
