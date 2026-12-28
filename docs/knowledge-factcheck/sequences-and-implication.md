# Fact check: Sequences, delays and implication (/knowledge/sequences-and-implication/)

Date: 2026-12-28. Written by the builder (agent).

Misconception: ##2 means two nanoseconds, or two changes of the signal.
Figures and code: original. Drawn from the concept; nothing traced or copied.

## Sources

- S1: Stuart Sutherland, Who Put Assertions In My RTL Code? And Why? (SNUG Silicon Valley), Sutherland HDL, 2015, https://sutherland-hdl.com/papers/2015-SNUG-SV_SVA-for-RTL-Designers_paper.pdf. Access: free, no login, read on 2026-12-28. Licence: not stated. Copyright notice: author and Sutherland HDL; used as: cited, not quoted.
- S2: Dan Gisselquist, Getting started with formal methods, ZipCPU, 2017, https://zipcpu.com/blog/2017/10/19/formal-intro.html. Access: free, no login, read on 2026-12-28. Licence: not stated. Copyright notice: none shown; used as: cited, not quoted.
- S3: lowRISC contributors, prim_assert_standard_macros.svh, assertion macros, OpenTitan on GitHub, undated, https://github.com/lowRISC/opentitan/blob/master/hw/ip/prim/rtl/prim_assert_standard_macros.svh. Access: free, no login, read on 2026-12-28. Licence: Apache-2.0. Copyright notice: Copyright lowRISC contributors; used as: cited, not quoted.

Quoted words belong to their authors and stay under the licence named for their source; this repository's LICENSE does not cover them.

## Claims

| # | Claim as on the page | Source | Where in the source | Verdict |
|---|---|---|---|---|
| 1 | ## is a cycle delay | S1 | Section 2.2. | holds |
| 2 | A new evaluation starts every clock cycle | S1 | Section 2.2. | holds |
| 3 | Without implication idle cycles give false failures | S1 | Section 2.2. | holds |
| 4 | Antecedent and consequent; overlapped and non-overlapped forms | S1 | Section 2.2. | holds |
| 5 | [*n] is consecutive repetition | S1 | Section 3.1. | holds |
| 6 | ##[min:max] gives a range | S1 | Section 2.2, property example. | holds |
| 7 | Production assertion macros write rules as assert property with a clock | S3 | ASSERT macro. | holds |
| 8 | Check yourself Q1: In ##2, the 2 counts: clock edges | S1 | Section 2.2: ## is a cycle delay. | holds |
| 9 | Check yourself Q2: a |=> b checks b: one edge after a | S1 | Section 2.2. | holds |
| 10 | Check yourself Q3: The left side of an implication is the: antecedent | S1 | Section 2.2. | holds |
| 11 | Check yourself Q4: What does req ##2 ack with no implication demand?: req at every edge and ack two later | S1 | Section 2.2, false failures. | holds |

Runs: none; the pictures are drawn to explain.
Check pass: independent checker (agent check), 2026-12-28. The writing session applied the findings; the changed text had no second independent pass.
Domain pass: not needed.
Browser check: see the course's entry in site/README.md.
Review by: none, textbook only.
