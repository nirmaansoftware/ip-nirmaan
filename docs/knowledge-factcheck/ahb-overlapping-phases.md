# Fact check: Overlapping phases (AHB as the example) (/knowledge/ahb-overlapping-phases/)

Date: 2026-12-28. Written by the builder (agent).

Misconception: The data on the bus belongs to the address on the bus at the same moment.
Figures and code: original. Drawn from the concept; nothing traced or copied.

## Sources

- S1: Arm, AMBA AHB Protocol Specification (ARM IHI 0033C), Arm, 2021, https://documentation-service.arm.com/static/6141bf0d674a052ae36ca811. Access: free, no login, read on 2026-12-28. Licence: all rights reserved. Copyright notice: Copyright Arm; all rights reserved; used as: cited, not quoted.
- S2: Wikipedia contributors, Advanced Microcontroller Bus Architecture, Wikipedia, undated, https://en.wikipedia.org/wiki/Advanced_Microcontroller_Bus_Architecture. Access: free, no login, read on 2026-12-28. Licence: CC BY-SA 4.0 https://creativecommons.org/licenses/by-sa/4.0/. Copyright notice: none shown; used as: cited, not quoted.

Quoted words belong to their authors and stay under the licence named for their source; this repository's LICENSE does not cover them.

## Claims

| # | Claim as on the page | Source | Where in the source | Verdict |
|---|---|---|---|---|
| 1 | AHB is for high performance, high clock frequency systems | S1 | AHB 1.1. | holds |
| 2 | An address phase lasts one cycle unless extended by the previous transfer | S1 | AHB 3.1. | holds |
| 3 | Subordinates drive HREADYOUT, combined into HREADY | S1 | AHB 3.1. | holds |
| 4 | A simple transfer is an address phase then a data phase, two cycles without waits | S2 | Section on AHB. | holds |
| 5 | Check yourself Q1: While data for A returns, the address bus usually holds:: The next address | S1 | AHB 3.1: address phase of a transfer occurs during the data phase of the previous one. | holds |
| 6 | Check yourself Q2: What does HREADY low do?: Stretches the data phase and holds the pipeline | S1 | AHB 3.1: wait states; address phase extended by the previous transfer. | holds |
| 7 | Check yourself Q3: Does read data belong to the address shown in the same cycle?: No, to the one before | S1 | AHB 3.1, figures of read and write transfers. | holds |
| 8 | Check yourself Q4: From the APB lesson: does APB overlap transfers?: No | S2 | Section on APB; APB 1.1. | holds |

Runs: none; the pictures are drawn to explain.
Check pass: independent checker (agent check), 2026-12-28. The writing session applied the findings; the changed text had no second independent pass.
Domain pass: not needed.
Browser check: see the course's entry in site/README.md.
Review by: none, textbook only.
