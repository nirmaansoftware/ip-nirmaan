# Fact check: Register blocks on a light bus (AXI4-Lite as the example) (/knowledge/register-blocks-axi4-lite/)

Date: 2026-12-28. Written by the builder (agent).

Misconception: AXI4-Lite is a different protocol with different handshake rules.
Figures and code: original. Drawn from the concept; nothing traced or copied.

## Sources

- S1: Arm, AMBA AXI and ACE Protocol Specification (ARM IHI 0022E), Arm, 2013, https://documentation-service.arm.com/static/5f915b62f86e16515cdc3b1c. Access: free, no login, read on 2026-12-28. Licence: all rights reserved. Copyright notice: Copyright Arm; all rights reserved; used as: cited, not quoted.
- S2: Dan Gisselquist, Building the perfect AXI4-lite slave, ZipCPU, 2018, https://zipcpu.com/formal/2018/12/28/axilite.html. Access: free, no login, read on 2026-12-28. Licence: not stated. Copyright notice: none shown; used as: cited, not quoted.

Quoted words belong to their authors and stay under the licence named for their source; this repository's LICENSE does not cover them.

## Claims

| # | Claim as on the page | Source | Where in the source | Verdict |
|---|---|---|---|---|
| 1 | AXI4-Lite: burst length 1, full width, 32 or 64 bits, no exclusive accesses | S1 | AXI B1.1. | holds |
| 2 | No EXOKAY | S1 | AXI B1.1.1. | holds |
| 3 | One strobe bit per byte of write data | S1 | AXI A1.3, write data channel. | holds |
| 4 | An AXI4-Lite subordinate may use the strobes, ignore them and write the full width, or answer an unsupported pattern with an error | S1 | AXI B1.1.3, write strobes. | holds |
| 5 | A subordinate reports a failed register access with SLVERR | S1 | AXI A3.4.4. | holds |
| 6 | A subordinate must handle the address and data channels independently | S2 | Article on the write side of an AXI4-lite subordinate. | holds |
| 7 | Check yourself Q1: A register that supports strobes holds 0x00000000. Data 0xFFFFFFFF, strobe 0001. Result?: 0x000000FF | S1 | AXI A3.4 write strobes and B1.1.1 signal list. | holds |
| 8 | Check yourself Q2: How long is an AXI4-Lite burst?: 1 beat | S1 | AXI B1.1. | holds |
| 9 | Check yourself Q3: Does AXI4-Lite change the handshake rules?: No, they are the same | S2 | Article on an AXI4-lite subordinate; AXI B1.1. | holds |
| 10 | Check yourself Q4: From the bursts lesson: what does the length field hold?: Beats minus one | S1 | AXI A3.4.1. | holds |

Runs: none; the pictures are drawn to explain.
Check pass: independent checker (agent check), 2026-12-28. The writing session applied the findings; the changed text had no second independent pass.
Domain pass: not needed.
Browser check: see the course's entry in site/README.md.
Review by: none, textbook only.
