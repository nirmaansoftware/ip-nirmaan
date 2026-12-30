# Fact check: Sequences, sequencer and driver (/knowledge/sequences-sequencer-and-driver/)

Date: 2026-12-28. Written by the builder (agent).

Misconception: The sequence drives the signals itself.
Figures and code: original. Drawn from the concept; nothing traced or copied.

## Sources

- S1: Accellera Systems Initiative, Universal Verification Methodology (UVM) 1.2 user's guide, Accellera, October 2015, https://www.accellera.org/images/downloads/standards/uvm/uvm_users_guide_1.2.pdf. Access: free, no login, read on 2026-12-28. Licence: Apache-2.0 (http://www.apache.org/licenses/). Copyright notice: Copyright 2011 to 2015 Accellera; used as: cited, not quoted.
- S2: Accellera and contributors, UVM reference library source (uvm-core, IEEE 1800.2-2020), Accellera, undated, https://github.com/accellera-official/uvm-core. Access: free, no login, read on 2026-12-28. Licence: Apache-2.0. Copyright notice: see NOTICE.txt in the repository; used as: cited, not quoted.
- S3: lowRISC contributors, Verification coding style guide, lowRISC, undated, https://github.com/lowRISC/style-guides/blob/master/DVCodingStyle.md. Access: free, no login, read on 2026-12-28. Licence: CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/). Copyright notice: lowRISC contributors; used as: cited, not quoted.

Quoted words belong to their authors and stay under the licence named for their source; this repository's LICENSE does not cover them.

## Claims

| # | Claim as on the page | Source | Where in the source | Verdict |
|---|---|---|---|---|
| 1 | Sequencer controls the flow of sequence items; sequences are not part of the component hierarchy | S1 | Sections 1.1.6 and 1.1.7. | holds |
| 2 | Driver uses get_next_item, which blocks, and item_done | S1 | Section 3.5.1. | holds |
| 3 | Sequences can call child sequences | S1 | Section 1.1.7. | holds |
| 4 | uvm_sequence_item, start_item and finish_item are library classes and tasks | S2 | src/seq. | holds |
| 5 | A project guide asks for start_item and finish_item rather than the uvm_do macros | S3 | Sequences. | holds |
| 6 | Run output shown | S2 | Own run of seq_tb.sv. | holds |
| 7 | Check yourself Q1: A sequence is: an object that produces items | S1 | Section 1.1.7. | holds |
| 8 | Check yourself Q2: get_next_item blocks until: an item is provided | S1 | Section 3.5.1. | holds |
| 9 | Check yourself Q3: The sequencer mainly: controls the flow of items to the driver | S1 | Section 1.1.6. | holds |
| 10 | Check yourself Q4: From Constraints and the solver: rules on random item fields are written in: constraint blocks | S1 | Section 3.1. | holds |

Runs: knowledge-src/sequences-sequencer-and-driver/seq_tb.sv, 2026-12-28: Verilator 5.053 devel with accellera-official/uvm-core (2020.3.1), verilator --binary --timing -Wno-fatal +define+UVM_NO_DPI, uvm_pkg.sv first; run with +UVM_NO_RELNOTES. The page shows the lines from this file. Not lint checked: the UVM library raises many lint warnings.
Check pass: independent checker (agent check), 2026-12-28. The writing session applied the findings; the changed text had no second independent pass.
Domain pass: not needed.
Browser check: see the course's entry in site/README.md.
Review by: none, textbook only.
