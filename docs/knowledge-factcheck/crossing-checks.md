# Fact check: Clock domain crossing checks (/knowledge/crossing-checks/)

Date: 2026-12-28. Written by the builder (agent).

Misconception: If timing analysis passes, the crossings are safe.
Figures and code: original. Drawn from the concept; nothing traced or copied.

## Sources

- S1: Aman Kumar, Muhammad Ul Haque Khan and Bijitendra Mittra, Pragmatic formal verification methodology for clock domain crossing (CDC), arXiv, 2024, https://arxiv.org/pdf/2406.06533. Access: free, no login, read on 2026-12-28. Licence: arXiv.org perpetual non-exclusive license 1.0. Copyright notice: authors' paper; used as: cited, not quoted.
- S2: Wikipedia contributors, Clock domain crossing, Wikipedia, undated, https://en.wikipedia.org/wiki/Clock_domain_crossing. Access: free, no login, read on 2026-12-28. Licence: CC BY-SA 4.0 https://creativecommons.org/licenses/by-sa/4.0/. Copyright notice: none shown; used as: cited, not quoted.
- S3: lowRISC contributors, Signoff checklist, OpenTitan, undated, https://opentitan.org/book/doc/project_governance/checklist/index.html. Access: free, no login, read on 2026-12-28. Licence: not stated on the page. Copyright notice: none shown; used as: cited, not quoted.
- S4: ELEX 7660 course notes, Lecture 11: Clock domain crossing, people.ece.ubc.ca/edc, 2018, https://people.ece.ubc.ca/edc/7660.jan2018/lec11.pdf. Access: free, no login, read on 2026-12-28. Licence: not stated. Copyright notice: none shown; used as: cited, not quoted.

Quoted words belong to their authors and stay under the licence named for their source; this repository's LICENSE does not cover them.

## Claims

| # | Claim as on the page | Source | Where in the source | Verdict |
|---|---|---|---|---|
| 1 | Conventional RTL simulation and static timing analysis are not enough for crossing problems | S1 | Abstract. | holds |
| 2 | Structural analysis looks for missing or incorrectly placed synchronizers, glitches and convergence | S1 | Sections III and IV.A. | holds |
| 3 | It depends on declared clocks and constraints; a wrong one or a black box can hide crossing bugs | S1 | Sections III and IV.A. | holds |
| 4 | Assertions check the synchronization protocols, in simulation or formal analysis | S1 | Sections IV.A and IV.B. | holds |
| 5 | Signals crossing between clock domains need care | S2 | Opening section. | holds |
| 6 | A project can require crossing checks, with waivers reviewed, and separate reset domain crossing checks | S3 | CDC and RDC checklist items. | holds |
| 7 | Flows can inject metastability effects, a change arriving early or late | S1 | Sections II.B and IV.B. | holds |
| 8 | Static timing analysis can meet timing requirements between synchronous clocks; asynchronous clocks drift | S4 | Synchronous and asynchronous clocks, opening pages. | holds |
| 9 | Check yourself Q1: A structural check finds: a missing synchronizer | S1 | Section III. | holds |
| 10 | Check yourself Q2: A wrong static declaration: can hide a real bug | S1 | Section III. | holds |
| 11 | Check yourself Q3: Data held while it crosses is checked by: an assertion on behaviour | S1 | Section IV.A. | holds |
| 12 | Check yourself Q4: From Why simulation misses crossing bugs: a plain simulation: does not model metastability | this site | Recall of an earlier lesson. | holds |

Runs: none; the pictures are drawn to explain.
Check pass: independent agent, 2026-12-28. Every source reopened and every run repeated; its findings were applied afterwards, and the applied text had no second pass.
Domain pass: clock domain crossing reviewer (agent check), 2026-12-28, separate from the check pass: 1 critical, 9 should-fix and 5 nits, applied by the writing session; the applied text had no second pass. Timing wording narrowed to what S4 supports.
Browser check: see the course's entry in site/README.md.
Review by: none, textbook only.
