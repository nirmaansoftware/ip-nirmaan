# Fact check: Managers, subordinates and the address map (/knowledge/managers-and-address-maps/)

Date: 2026-12-28. Written by the builder (agent).

Misconception: Every block sees an address as meant for itself and decides alone.
Figures and code: original. Drawn from the concept; nothing traced or copied.

## Sources

- S1: Arm, AMBA AHB Protocol Specification (ARM IHI 0033C), Arm, 2021, https://documentation-service.arm.com/static/6141bf0d674a052ae36ca811. Access: free, no login, read on 2026-12-28. Licence: all rights reserved. Copyright notice: Copyright Arm; all rights reserved; used as: cited, not quoted.
- S2: Arm, AMBA AXI and ACE Protocol Specification (ARM IHI 0022E), Arm, 2013, https://documentation-service.arm.com/static/5f915b62f86e16515cdc3b1c. Access: free, no login, read on 2026-12-28. Licence: all rights reserved. Copyright notice: Copyright Arm; all rights reserved; used as: cited, not quoted.
- S3: PULP Platform, AXI SystemVerilog modules, README, GitHub, undated, https://github.com/pulp-platform/axi. Access: free, no login, read on 2026-12-28. Licence: SHL-0.51. Copyright notice: none shown; used as: cited, not quoted.

Quoted words belong to their authors and stay under the licence named for their source; this repository's LICENSE does not cover them.

## Claims

| # | Claim as on the page | Source | Where in the source | Verdict |
|---|---|---|---|---|
| 1 | A manager starts and a subordinate answers | S1 | AHB 1.1 and figure of a single manager system. | holds |
| 2 | Older documents say master and slave | S1 | AXI A1.3 and A3.4 use master and slave. | holds |
| 3 | A decoder selects by address and a multiplexer returns data | S1 | AHB 1.1, paragraph on decoder and multiplexor. | holds |
| 4 | DECERR is typically made by an interconnect when no subordinate is at the address | S2 | AXI A3.4.4, response list (AXI specification). | holds |
| 5 | A bus system is built from multiplexers, demultiplexers and crossbars | S3 | README, design goals. | holds |
| 6 | Check yourself Q1: Who starts a transfer?: The manager | S1 | AHB 1.1, about the protocol: managers, interconnects and subordinates; AXI A3.4 calls the starter the master. | holds |
| 7 | Check yourself Q2: Which block answers 0x4000_1010 in our map?: Timer | S1 | AHB 1.1: the decoder selects by address; the map is our own. | holds |
| 8 | Check yourself Q3: Does every subordinate decide alone whether an address is its own?: No: in this design a decoder selects one | S1 | AHB 1.1: one address decoder monitors the address and selects the subordinate. | holds |
| 9 | Check yourself Q4: From Registers, counters and shift registers: what holds a value between clock edges?: A register | this site | Recall of an earlier lesson; see the fact-check file of registers-and-counters. | holds |

Runs: none; the pictures are drawn to explain.
Check pass: independent checker (agent check), 2026-12-28. The writing session applied the findings; the changed text had no second independent pass.
Domain pass: not needed.
Browser check: see the course's entry in site/README.md.
Review by: none, textbook only.
