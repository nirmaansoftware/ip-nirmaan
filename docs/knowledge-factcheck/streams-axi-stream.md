# Fact check: Streams (AXI-Stream as the example) (/knowledge/streams-axi-stream/)

Date: 2026-12-28. Written by the builder (agent).

Misconception: A stream cannot be made to wait.
Figures and code: original. Drawn from the concept; nothing traced or copied.

## Sources

- S1: Arm, AMBA 4 AXI4-Stream Protocol Specification (ARM IHI 0051A), Arm, 2010, https://documentation-service.arm.com/static/642583d7314e245d086bc8c9. Access: free, no login, read on 2026-12-28. Licence: all rights reserved. Copyright notice: Copyright Arm; all rights reserved; used as: cited, not quoted.
- S2: Dan Gisselquist, Building a skid buffer for AXI processing, ZipCPU, 2019, https://zipcpu.com/blog/2019/05/22/skidbuffer.html. Access: free, no login, read on 2026-12-28. Licence: not stated. Copyright notice: none shown; used as: cited, not quoted.

Quoted words belong to their authors and stay under the licence named for their source; this repository's LICENSE does not cover them.

## Claims

| # | Claim as on the page | Source | Where in the source | Verdict |
|---|---|---|---|---|
| 1 | Transfer needs TVALID and TREADY; sender must not wait for TREADY | S1 | AXI4-Stream 2.2.1. | holds |
| 2 | TLAST marks a packet boundary; TKEEP marks null bytes; TDEST routes | S1 | AXI4-Stream 2.1 signal list. | holds |
| 3 | TSTRB separates data and position bytes | S1 | AXI4-Stream 2.4. | holds |
| 4 | A stall must not lose data, which a skid buffer ensures | S2 | Article on skid buffers. | holds |
| 5 | Check yourself Q1: When does a beat move?: When TVALID and TREADY are both high | S1 | AXI4-Stream 2.2.1. | holds |
| 6 | Check yourself Q2: TREADY is low while TVALID is high. The data must:: Stay the same | S1 | AXI4-Stream 2.2.1. | holds |
| 7 | Check yourself Q3: Can a receiver make a stream wait?: Yes, by holding TREADY low | S2 | Article on skid buffers and stalls. | holds |
| 8 | Check yourself Q4: From the IDs lesson: AXI reads with different IDs may return:: In any order | this site | Recall of an earlier lesson; see the fact-check file of ids-and-ordering. | holds |

Runs: none; the pictures are drawn to explain.
Check pass: independent checker (agent check), 2026-12-28. The writing session applied the findings; the changed text had no second independent pass.
Domain pass: not needed.
Browser check: see the course's entry in site/README.md.
Review by: none, textbook only.
