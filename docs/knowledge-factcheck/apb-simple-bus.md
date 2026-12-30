# Fact check: A simple bus (APB as the example) (/knowledge/apb-simple-bus/)

Date: 2026-12-28. Written by the builder (agent).

Misconception: An APB transfer finishes in one clock cycle.
Figures and code: original. Drawn from the concept; nothing traced or copied.

## Sources

- S1: Arm, AMBA APB Protocol Specification (ARM IHI 0024D), Arm, 2021, https://documentation-service.arm.com/static/60d5b505677cf7536a55c245. Access: free, no login, read on 2026-12-28. Licence: all rights reserved. Copyright notice: Copyright Arm; all rights reserved; used as: cited, not quoted.
- S2: Wikipedia contributors, Advanced Microcontroller Bus Architecture, Wikipedia, undated, https://en.wikipedia.org/wiki/Advanced_Microcontroller_Bus_Architecture. Access: free, no login, read on 2026-12-28. Licence: CC BY-SA 4.0 https://creativecommons.org/licenses/by-sa/4.0/. Copyright notice: none shown; used as: cited, not quoted.

Quoted words belong to their authors and stay under the licence named for their source; this repository's LICENSE does not cover them.

## Claims

| # | Claim as on the page | Source | Where in the source | Verdict |
|---|---|---|---|---|
| 1 | APB is low-cost, not pipelined, for control registers | S1 | APB 1.1. | holds |
| 2 | A bridge initiates APB transfers | S1 | APB 1.1. | holds |
| 3 | Signals stay unchanged while PREADY is low | S1 | APB 3.1.2 and 3.3. | holds |
| 4 | PSLVERR is valid only in the last cycle; an errored write may or may not update | S1 | APB 3.4. | holds |
| 5 | APB is meant for low-bandwidth control accesses | S2 | Section on APB. | holds |
| 6 | Check yourself Q1: What is high in the setup phase?: PSEL but not PENABLE | S1 | APB 3.1.1, write with no wait states. | holds |
| 7 | Check yourself Q2: A transfer has 2 wait states. How long is it?: 4 cycles | S1 | APB 1.1 and 3.1.2: at least two cycles; PREADY extends. | holds |
| 8 | Check yourself Q3: Can a transfer finish in one cycle?: No, it takes at least two | S1 | APB 1.1: every transfer takes at least two cycles. | holds |
| 9 | Check yourself Q4: From the address map lesson: which block turns the address into PSEL?: A decoder | S1 | APB 2.1, the PSELx signal; recall of the address map lesson. | holds |

Runs: none; the pictures are drawn to explain.
Check pass: independent checker (agent check), 2026-12-28. The writing session applied the findings; the changed text had no second independent pass.
Domain pass: not needed.
Browser check: see the course's entry in site/README.md.
Review by: none, textbook only.
