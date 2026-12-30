# Fact check: Interconnects and bridges (/knowledge/interconnects-and-bridges/)

Date: 2026-12-28. Written by the builder (agent).

Misconception: An interconnect is just wires.
Figures and code: original. Drawn from the concept; nothing traced or copied.

## Sources

- S1: Arm, AMBA APB Protocol Specification (ARM IHI 0024D), Arm, 2021, https://documentation-service.arm.com/static/60d5b505677cf7536a55c245. Access: free, no login, read on 2026-12-28. Licence: all rights reserved. Copyright notice: Copyright Arm; all rights reserved; used as: cited, not quoted.
- S2: Arm, AMBA AHB Protocol Specification (ARM IHI 0033C), Arm, 2021, https://documentation-service.arm.com/static/6141bf0d674a052ae36ca811. Access: free, no login, read on 2026-12-28. Licence: all rights reserved. Copyright notice: Copyright Arm; all rights reserved; used as: cited, not quoted.
- S3: PULP Platform, AXI SystemVerilog modules, README, GitHub, undated, https://github.com/pulp-platform/axi. Access: free, no login, read on 2026-12-28. Licence: SHL-0.51. Copyright notice: none shown; used as: cited, not quoted.
- S4: Wikipedia contributors, Crossbar switch, Wikipedia, undated, https://en.wikipedia.org/wiki/Crossbar_switch. Access: free, no login, read on 2026-12-28. Licence: CC BY-SA 4.0 https://creativecommons.org/licenses/by-sa/4.0/. Copyright notice: none shown; used as: cited, not quoted.
- S5: Wikipedia contributors, Network on a chip, Wikipedia, undated, https://en.wikipedia.org/wiki/Network_on_a_chip. Access: free, no login, read on 2026-12-28. Licence: CC BY-SA 4.0 https://creativecommons.org/licenses/by-sa/4.0/. Copyright notice: none shown; used as: cited, not quoted.

Quoted words belong to their authors and stay under the licence named for their source; this repository's LICENSE does not cover them.

## Claims

| # | Claim as on the page | Source | Where in the source | Verdict |
|---|---|---|---|---|
| 1 | An APB bridge connects peripherals to an AXI system | S1 | APB 1.1. | holds |
| 2 | Multiple managers need arbitration and routing in an interconnect | S2 | AHB 1.1. | holds |
| 3 | Crossbars, width and ID converters, error subordinates and an AXI4-Lite to APB converter exist as modules | S3 | README module list. | holds |
| 4 | On-chip networks are built from multiplexers and demultiplexers | S3 | README, topology independence. | holds |
| 5 | A non-blocking switch allows concurrent connections from other inputs to other outputs | S4 | Implementations, blocking and non-blocking. | holds |
| 6 | A network on chip is a router based packet switching network between modules | S5 | Opening section. | holds |
| 7 | A bridge is a subordinate on one bus and the manager on the other | S1 | APB 1.1. | holds |
| 8 | Check yourself Q1: What is a bridge?: A block that translates between two buses | S1 | APB 1.1: an APB bridge, for example from AXI to APB. | holds |
| 9 | Check yourself Q2: Two managers want the same subordinate. What decides?: An arbiter | S2 | AHB 1.1: arbitration by an interconnect component. | holds |
| 10 | Check yourself Q3: Is an interconnect just wires?: No, it decodes, arbitrates and routes | S2 | AHB 1.1; README module list. | holds |
| 11 | Check yourself Q4: From the register block lesson: AXI4-Lite transactions have:: One beat | this site | Recall of an earlier lesson; see the fact-check file of register-blocks-axi4-lite. | holds |

Runs: none; the pictures are drawn to explain.
Check pass: independent checker (agent check), 2026-12-28. The writing session applied the findings; the changed text had no second independent pass.
Domain pass: not needed.
Browser check: see the course's entry in site/README.md.
Review by: none, textbook only.
