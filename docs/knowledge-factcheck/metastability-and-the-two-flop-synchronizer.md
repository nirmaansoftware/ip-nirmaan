# Fact check: Metastability and the two-flop synchronizer (/knowledge/metastability-and-the-two-flop-synchronizer/)

Date: 2026-12-28. Written by the builder (agent).

Misconception: A two-flop synchronizer removes metastability.
Figures and code: original. Drawn from the concept; nothing traced or copied.

## Sources

- S1: Wikipedia contributors, Metastability (electronics), Wikipedia, undated, https://en.wikipedia.org/wiki/Metastability_(electronics). Access: free, no login, read on 2026-12-28. Licence: CC BY-SA 4.0 https://creativecommons.org/licenses/by-sa/4.0/. Copyright notice: none shown; used as: cited, not quoted.
- S2: ELEX 7660 course notes, Lecture 11: Clock domain crossing, people.ece.ubc.ca/edc, 2018, https://people.ece.ubc.ca/edc/7660.jan2018/lec11.pdf. Access: free, no login, read on 2026-12-28. Licence: not stated. Copyright notice: none shown; used as: cited, not quoted.
- S3: Wikipedia contributors, Clock domain crossing, Wikipedia, undated, https://en.wikipedia.org/wiki/Clock_domain_crossing. Access: free, no login, read on 2026-12-28. Licence: CC BY-SA 4.0 https://creativecommons.org/licenses/by-sa/4.0/. Copyright notice: none shown; used as: cited, not quoted.

Quoted words belong to their authors and stay under the licence named for their source; this repository's LICENSE does not cover them.

## Claims

| # | Claim as on the page | Source | Where in the source | Verdict |
|---|---|---|---|---|
| 1 | A change appears on the second destination edge after it, or the third; tools must be told which flip-flops form a synchronizer | this lesson | Domain pass reasoning. | holds |
| 2 | Metastability can persist for an unbounded time | S1 | Opening section. | holds |
| 3 | Synchronizer chains reduce its likelihood at the cost of latency | S1 | Synchronizer circuits. | holds |
| 4 | MTBF rises exponentially with settling time and falls with clock and data rates | S2 | MTBF Calculations. | holds |
| 5 | A two flip-flop synchronizer, and a third stage when MTBF is too low | S3 | 2-FF and 3-FF synchronizer. | holds |
| 6 | Run output shown | this lesson | Own run of sync_tb.sv. | holds |
| 7 | Check yourself Q1: A synchronizer's job is to: make failure very unlikely | S1 | Synchronizer circuits. | holds |
| 8 | Check yourself Q2: MTBF grows when: the settling time grows | S2 | Increasing MTBF. | holds |
| 9 | Check yourself Q3: After a change at the input, the output follows: on the second destination edge, or the third | S3 | 2-FF synchronizer. | holds |
| 10 | Check yourself Q4: From Flip-flops: a flip-flop takes its input: at a clock edge | this site | Recall of an earlier lesson; see the fact-check file of flip-flops. | holds |

Runs: knowledge-src/metastability-and-the-two-flop-synchronizer/sync_tb.sv, 2026-12-28, Verilator 5.053 devel: lint with --lint-only -Wall --timing clean; built with --binary --timing and run. The page shows the output without Verilator's report lines.
Check pass: independent checker (agent check), 2026-12-28, sources reopened and examples rerun. The writing session applied the findings; the changed text had no second independent pass.
Domain pass: clock domain crossing reviewer (agent check), 2026-12-28, separate from the check pass. Findings applied by the writing session.
Browser check: see the course's entry in site/README.md.
Review by: none, textbook only.
