# Fact check: Bursts and the 4 KB rule (/knowledge/bursts-and-4kb/)

Date: 2026-12-28. Written by the builder (agent).

Misconception: A burst may start anywhere and run as long as its length allows.
Figures and code: original. Drawn from the concept; nothing traced or copied.

## Sources

- S1: Arm, AMBA AXI and ACE Protocol Specification (ARM IHI 0022E), Arm, 2013, https://documentation-service.arm.com/static/5f915b62f86e16515cdc3b1c. Access: free, no login, read on 2026-12-28. Licence: all rights reserved. Copyright notice: Copyright Arm; all rights reserved; used as: cited, not quoted.
- S2: Dan Gisselquist, AXI addressing, ZipCPU, 2019, https://zipcpu.com/blog/2019/04/27/axi-addr.html. Access: free, no login, read on 2026-12-28. Licence: not stated. Copyright notice: none shown; used as: cited, not quoted.

Quoted words belong to their authors and stay under the licence named for their source; this repository's LICENSE does not cover them.

## Claims

| # | Claim as on the page | Source | Where in the source | Verdict |
|---|---|---|---|---|
| 1 | One address starts a burst; the subordinate works out the rest | S1 | AXI A3.4.1. | holds |
| 2 | AXI4 INCR up to 256 beats, other types 16 | S1 | AXI A3.4.1. | holds |
| 3 | FIXED, INCR and WRAP and their uses | S1 | AXI A3.4.1, burst type. | holds |
| 4 | Bursts cannot end early | S1 | AXI A3.4.1. | holds |
| 5 | WLAST or RLAST marks the last beat | S1 | AXI A1.3.1 and A3.2.2. | holds |
| 6 | A wrapping burst has 2, 4, 8 or 16 beats | S1 | AXI A3.4.1. | holds |
| 7 | The 4 KB rule keeps a burst within one subordinate | S1 | AXI A3.4.1 note. | holds |
| 8 | Addresses within a burst never cross 4 kB | S2 | Section on burst addresses. | holds |
| 9 | Check yourself Q1: A length field of 7 means:: 8 beats | S1 | AXI A3.4.1, burst length. | holds |
| 10 | Check yourself Q2: Which crosses a 4 KB line?: 4 beats of 4 bytes from 0x2FF8 | S2 | Article on AXI addressing: bursts never cross 4 kB; AXI A3.4.1. | holds |
| 11 | Check yourself Q3: May a long burst run over the line if the memory is big enough?: No | S1 | AXI A3.4.1: a burst must not cross a 4KB boundary. | holds |
| 12 | Check yourself Q4: From the address map lesson: what picks the subordinate?: The address | S1 | AXI A3.4.1 note on boundaries between subordinates. | holds |

Runs: none; the pictures are drawn to explain.
Check pass: independent checker (agent check), 2026-12-28. The writing session applied the findings; the changed text had no second independent pass.
Domain pass: not needed.
Browser check: see the course's entry in site/README.md.
Review by: none, textbook only.
