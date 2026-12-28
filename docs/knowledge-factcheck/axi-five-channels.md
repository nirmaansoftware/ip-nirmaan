# Fact check: Five channels (AXI as the example) (/knowledge/axi-five-channels/)

Date: 2026-12-28. Written by the builder (agent).

Misconception: A sender should wait for the receiver to be ready before it says it has something.
Figures and code: original. Drawn from the concept; nothing traced or copied.

## Sources

- S1: Arm, AMBA AXI and ACE Protocol Specification (ARM IHI 0022E), Arm, 2013, https://documentation-service.arm.com/static/5f915b62f86e16515cdc3b1c. Access: free, no login, read on 2026-12-28. Licence: all rights reserved. Copyright notice: Copyright Arm; all rights reserved; used as: cited, not quoted.
- S2: Dan Gisselquist, Building the perfect AXI4-lite slave, ZipCPU, 2018, https://zipcpu.com/formal/2018/12/28/axilite.html. Access: free, no login, read on 2026-12-28. Licence: not stated. Copyright notice: none shown; used as: cited, not quoted.

Quoted words belong to their authors and stay under the licence named for their source; this repository's LICENSE does not cover them.

## Claims

| # | Claim as on the page | Source | Where in the source | Verdict |
|---|---|---|---|---|
| 1 | Five channels, each with VALID and READY | S1 | AXI A1.3.1 and A3.2.1. | holds |
| 2 | VALID must stay until the handshake | S1 | AXI A3.2.1. | holds |
| 3 | A receiver may wait for VALID | S1 | AXI A3.3.1. | holds |
| 4 | AXI4 write response follows the address and last data | S1 | AXI A3.3, AXI4 write response dependency. | holds |
| 5 | Handshake rules are a common source of broken designs | S2 | Article on an AXI-lite subordinate. | holds |
| 6 | Check yourself Q1: How many channels does AXI have?: Five | S1 | AXI A1.3 and A3.2: five transaction channels. | holds |
| 7 | Check yourself Q2: VALID rises in cycle 1, READY in cycle 4. When is the transfer?: Cycle 4 | S1 | AXI A3.2.1: transfer when both VALID and READY are high. | holds |
| 8 | Check yourself Q3: May a sender wait for READY before raising VALID?: No | S2 | AXI-lite article on handshake rules; AXI specification A3.3.1. | holds |
| 9 | Check yourself Q4: From the AHB lesson: what do its two phases carry?: Address, then data | this site | Recall of an earlier lesson; see the fact-check file of ahb-overlapping-phases. | holds |

Runs: none; the pictures are drawn to explain.
Check pass: independent checker (agent check), 2026-12-28. The writing session applied the findings; the changed text had no second independent pass.
Domain pass: not needed.
Browser check: see the course's entry in site/README.md.
Review by: none, textbook only.
