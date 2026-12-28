# Fact check: Crossing many bits (/knowledge/crossing-many-bits/)

Date: 2026-12-28. Written by the builder (agent).

Misconception: If every bit has its own synchronizer, the word is safe.
Figures and code: original. Drawn from the concept; nothing traced or copied.

## Sources

- S1: Wikipedia contributors, Clock domain crossing, Wikipedia, undated, https://en.wikipedia.org/wiki/Clock_domain_crossing. Access: free, no login, read on 2026-12-28. Licence: CC BY-SA 4.0 https://creativecommons.org/licenses/by-sa/4.0/. Copyright notice: none shown; used as: cited, not quoted.
- S2: ELEX 7660 course notes, Lecture 11: Clock domain crossing, people.ece.ubc.ca/edc, 2018, https://people.ece.ubc.ca/edc/7660.jan2018/lec11.pdf. Access: free, no login, read on 2026-12-28. Licence: not stated. Copyright notice: none shown; used as: cited, not quoted.

Quoted words belong to their authors and stay under the licence named for their source; this repository's LICENSE does not cover them.

## Claims

| # | Claim as on the page | Source | Where in the source | Verdict |
|---|---|---|---|---|
| 1 | Gray values are registered before crossing, their wire delay is limited, the wrap must also step one bit, and related control signals are not synchronized separately | this lesson | Domain pass reasoning, tested: a late Gray bit with a shorter sending period gave bad values. | holds |
| 2 | Separate synchronizers on a binary value can give incoherent data | S1 | Gray code encoding. | holds |
| 3 | Gray code makes the received value the current or previous count | S1 | Gray code encoding. | holds |
| 4 | A held data bus with one synchronized control bit | S1 | Multi-cycle path. | holds |
| 5 | Multi-bit signals need their own crossing method | S2 | Data Coherency. | holds |
| 6 | Run output shown | this lesson | Own run of gray_tb.sv. | holds |
| 7 | Check yourself Q1: Synchronizing each bit of a binary counter can give: a value that never existed | S1 | Gray code encoding. | holds |
| 8 | Check yourself Q2: Gray code works for: counting up or down by one | S1 | Gray code encoding. | holds |
| 9 | Check yourself Q3: With a held bus, what is synchronized?: one control bit | S1 | Multi-cycle path. | holds |
| 10 | Check yourself Q4: From Metastability and the two-flop synchronizer: the change may appear: at this edge or the next | S2 | Data Coherency. | holds |

Runs: knowledge-src/crossing-many-bits/gray_tb.sv, 2026-12-28, Verilator 5.053 devel: lint with --lint-only -Wall --timing clean; built with --binary --timing and run. The page shows the output without Verilator's report lines.
Check pass: independent checker (agent check), 2026-12-28, sources reopened and examples rerun. The writing session applied the findings; the changed text had no second independent pass.
Domain pass: clock domain crossing reviewer (agent check), 2026-12-28, separate from the check pass. Findings applied by the writing session.
Browser check: see the course's entry in site/README.md.
Review by: none, textbook only.
