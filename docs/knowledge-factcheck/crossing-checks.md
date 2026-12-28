# Fact check: Clock domain crossing checks (/knowledge/crossing-checks/)

Date: 2026-12-28. Written by the builder (agent).

Misconception: If timing analysis passes, the crossings are safe.
Figures and code: original. Drawn from the concept; nothing traced or copied.

## Sources

- S1: Aman Kumar, Muhammad Ul Haque Khan and Bijitendra Mittra, Pragmatic formal verification methodology for clock domain crossing (CDC), arXiv, 2024, https://arxiv.org/pdf/2406.06533. Access: free, no login, read on 2026-12-28. Licence: arXiv.org perpetual non-exclusive license 1.0. Copyright notice: authors' paper; used as: cited, not quoted.
- S2: Wikipedia contributors, Clock domain crossing, Wikipedia, undated, https://en.wikipedia.org/wiki/Clock_domain_crossing. Access: free, no login, read on 2026-12-28. Licence: CC BY-SA 4.0 https://creativecommons.org/licenses/by-sa/4.0/. Copyright notice: none shown; used as: cited, not quoted.

Quoted words belong to their authors and stay under the licence named for their source; this repository's LICENSE does not cover them.

## Claims

| # | Claim as on the page | Source | Where in the source | Verdict |
|---|---|---|---|---|
| 1 | Conventional RTL simulation and static timing analysis are not enough for crossing problems | S1 | Abstract. | holds |
| 2 | Structural analysis looks for missing or incorrectly placed synchronizers, glitches and convergence | S1 | Structural analysis. | holds |
| 3 | An incorrect black box or assumption can hide crossing bugs | S1 | Structural analysis. | holds |
| 4 | Assertions check the synchronization protocols | S1 | Functional analysis. | holds |
| 5 | Signals crossing between clock domains need care | S2 | Opening section. | holds |
| 6 | Check yourself Q1: A structural check finds: a missing synchronizer | S1 | Structural analysis. | holds |
| 7 | Check yourself Q2: A wrong static declaration: can hide a real bug | S1 | Structural analysis. | holds |
| 8 | Check yourself Q3: Data held while it crosses is checked by: an assertion on behaviour | S1 | Functional analysis. | holds |
| 9 | Check yourself Q4: From Why simulation misses crossing bugs: a plain simulation: does not model metastability | this site | Recall of an earlier lesson. | holds |

Runs: none; the pictures are drawn to explain.
Check pass: no independent pass. The writing session checked the claims against the source text as it wrote them.
Domain pass: not needed.
Browser check: see the course's entry in site/README.md.
Review by: none, textbook only.
