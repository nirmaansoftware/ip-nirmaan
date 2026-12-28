# Fact check: Two clocks, two worlds (/knowledge/two-clocks-two-worlds/)

Date: 2026-12-28. Written by the builder (agent).

Misconception: If both clocks are fast enough, signals pass between them without trouble.
Figures and code: original. Drawn from the concept; nothing traced or copied.

## Sources

- S1: Wikipedia contributors, Clock domain crossing, Wikipedia, undated, https://en.wikipedia.org/wiki/Clock_domain_crossing. Access: free, no login, read on 2026-12-28. Licence: CC BY-SA 4.0 https://creativecommons.org/licenses/by-sa/4.0/. Copyright notice: none shown; used as: cited, not quoted.
- S2: ELEX 7660 course notes, Lecture 11: Clock domain crossing, people.ece.ubc.ca/edc, 2018, https://people.ece.ubc.ca/edc/7660.jan2018/lec11.pdf. Access: free, no login, read on 2026-12-28. Licence: not stated. Copyright notice: none shown; used as: cited, not quoted.

Quoted words belong to their authors and stay under the licence named for their source; this repository's LICENSE does not cover them.

## Claims

| # | Claim as on the page | Source | Where in the source | Verdict |
|---|---|---|---|---|
| 1 | A clock domain and a crossing, and that asynchronous domains cause reliability problems | S1 | Opening section and Clock domains. | holds |
| 2 | Signals between unrelated clocks will sometimes violate setup and hold | S2 | Opening section, Clock Domain Crossing. | holds |
| 3 | The thread comparison | this lesson | Analogy of our own. | holds |
| 4 | Run output shown | this lesson | Own run of drift_tb.sv. | holds |
| 5 | Check yourself Q1: A clock domain is: the flip-flops on one clock and their logic | S1 | Clock domains. | holds |
| 6 | Check yourself Q2: A crossing is: a signal used in a domain other than the one that drives it | S1 | Opening section. | holds |
| 7 | Check yourself Q3: With unrelated clocks, a change can arrive: at any point of the other clock's period | S2 | Opening section, Clock Domain Crossing. | holds |
| 8 | Check yourself Q4: From Setup and hold time: data must be stable: around the clock edge | this site | Recall of an earlier lesson; see the fact-check file of setup-and-hold. | holds |

Runs: knowledge-src/two-clocks-two-worlds/drift_tb.sv, 2026-12-28, Verilator 5.053 devel: lint with --lint-only -Wall --timing clean; built with --binary --timing and run. The page shows the output without Verilator's report lines.
Check pass: independent checker (agent check), 2026-12-28, sources reopened and examples rerun. The writing session applied the findings; the changed text had no second independent pass.
Domain pass: clock domain crossing reviewer (agent check), 2026-12-28, separate from the check pass. Findings applied by the writing session.
Browser check: see the course's entry in site/README.md.
Review by: none, textbook only.
