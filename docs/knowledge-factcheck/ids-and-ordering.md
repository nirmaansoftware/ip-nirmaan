# Fact check: IDs and ordering (/knowledge/ids-and-ordering/)

Date: 2026-12-28. Written by the builder (agent).

Misconception: Responses always come back in the order the requests were sent.
Figures and code: original. Drawn from the concept; nothing traced or copied.

## Sources

- S1: Arm, AMBA AXI and ACE Protocol Specification (ARM IHI 0022E), Arm, 2013, https://documentation-service.arm.com/static/5f915b62f86e16515cdc3b1c. Access: free, no login, read on 2026-12-28. Licence: all rights reserved. Copyright notice: Copyright Arm; all rights reserved; used as: cited, not quoted.
- S2: PULP Platform, AXI SystemVerilog modules, README, GitHub, undated, https://github.com/pulp-platform/axi. Access: free, no login, read on 2026-12-28. Licence: SHL-0.51. Copyright notice: none shown; used as: cited, not quoted.

Quoted words belong to their authors and stay under the licence named for their source; this repository's LICENSE does not cover them.

## Claims

| # | Claim as on the page | Source | Where in the source | Verdict |
|---|---|---|---|---|
| 1 | Same ID stays ordered, different IDs do not | S1 | AXI A5.1 and A5.3. | holds |
| 2 | Read data of different IDs may be interleaved | S1 | AXI A5.3.1. | holds |
| 3 | No ordering between reads and writes | S1 | AXI A5.3. | holds |
| 4 | Interconnects extend IDs | S2 | Module list: a module that prepends and strips ID bits. | holds |
| 5 | IDs need not be used | S1 | AXI A5.1 note. | holds |
| 6 | Check yourself Q1: Two reads with the same ID return:: In the order sent | S1 | AXI A5.3 and A5.3.1. | holds |
| 7 | Check yourself Q2: A write and then a read, both ID 3: is their order fixed?: No | S1 | AXI A5.3: no ordering between read and write with a common ID. | holds |
| 8 | Check yourself Q3: Why might responses arrive out of order?: Different IDs carry no order | S1 | AXI A5.1. | holds |
| 9 | Check yourself Q4: From the five channels lesson: where does a write response arrive?: On B | S1 | AXI A1.3. | holds |

Runs: none; the pictures are drawn to explain.
Check pass: independent checker (agent check), 2026-12-28. The writing session applied the findings; the changed text had no second independent pass.
Domain pass: not needed.
Browser check: see the course's entry in site/README.md.
Review by: none, textbook only.
