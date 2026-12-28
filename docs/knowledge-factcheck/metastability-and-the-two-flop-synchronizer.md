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
| 1 | Metastability can persist for an unbounded time | S1 | Opening section. | holds |
| 2 | Synchronizer chains reduce its likelihood at the cost of latency | S1 | Synchronizer circuits. | holds |
| 3 | MTBF rises exponentially with settling time and falls with clock and data rates | S2 | MTBF Calculations. | holds |
| 4 | A two flip-flop synchronizer, and a third stage when MTBF is too low | S3 | 2-FF and 3-FF synchronizer. | holds |
| 5 | Run output shown | S3 | Own run of sync_tb.sv. | holds |
| 6 | Check yourself Q1: A synchronizer's job is to: make failure very unlikely | S1 | Synchronizer circuits. | holds |
| 7 | Check yourself Q2: MTBF grows when: the settling time grows | S2 | Increasing MTBF. | holds |
| 8 | Check yourself Q3: After a change at the input, the output follows: after one or two destination edges | S3 | 2-FF synchronizer. | holds |
| 9 | Check yourself Q4: From Flip-flops: a flip-flop takes its input: at a clock edge | this site | Recall of an earlier lesson; see the fact-check file of flip-flops. | holds |

Runs: knowledge-src/metastability-and-the-two-flop-synchronizer/sync_tb.sv, 2026-12-28, Verilator 5.053 devel: lint with --lint-only -Wall --timing clean; built with --binary --timing and run. The page shows the output without Verilator's report lines.
Check pass: no independent pass. The writing session checked the claims against the source text as it wrote them.
Domain pass: not needed.
Browser check: see the course's entry in site/README.md.
Review by: none, textbook only.
