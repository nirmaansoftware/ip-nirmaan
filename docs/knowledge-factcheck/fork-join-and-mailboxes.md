# Fact check: Processes: fork, join and mailboxes (/knowledge/fork-join-and-mailboxes/)

Date: 2026-12-28. Written by the builder (agent).

Misconception: fork works like starting operating system threads that run truly at the same time.
Figures and code: original. Drawn from the concept; nothing traced or copied.

## Sources

- S1: Stuart Sutherland and Don Mills, Standard gotchas in Verilog and SystemVerilog, SNUG Boston, hosted by Sutherland HDL, 2006, https://sutherland-hdl.com/papers/2006-SNUG-Boston_standard_gotchas_paper.pdf. Access: free, no login, read on 2026-12-28. Licence: not stated in the paper. Copyright notice: authors' paper; used as: cited, not quoted.
- S2: lowRISC contributors, Verification coding style guide, lowRISC, undated, https://github.com/lowRISC/style-guides/blob/master/DVCodingStyle.md. Access: free, no login, read on 2026-12-28. Licence: CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/). Copyright notice: lowRISC contributors; used as: cited, not quoted.
- S3: Wikipedia contributors, SystemVerilog, Wikipedia, undated, https://en.wikipedia.org/wiki/SystemVerilog. Access: free, no login, read on 2026-12-28. Licence: CC BY-SA 4.0. Copyright notice: none shown; used as: cited, not quoted.

Quoted words belong to their authors and stay under the licence named for their source; this repository's LICENSE does not cover them.

## Claims

| # | Claim as on the page | Source | Where in the source | Verdict |
|---|---|---|---|---|
| 1 | join_any with disable fork inside an isolation fork waits for the first process and kills the rest without harming siblings | S2 | Wait and Fork. | holds |
| 2 | join_none and join_any extend fork/join | S3 | General improvements. | holds |
| 3 | Mailbox is a FIFO, optionally typed | S3 | Synchronization. | holds |
| 4 | Untyped mailbox type mismatch is a run-time error | S1 | Section 7.4. | holds |
| 5 | Run output shown, including blocking put | S1 | Own run of proc_tb.sv. | holds |
| 6 | Check yourself Q1: join_any continues when: the first branch ends | S2 | Wait and Fork. | holds |
| 7 | Check yourself Q2: get on an empty mailbox: waits | S3 | Synchronization; own run of mbx_get.sv, 2026-12-28: get returned only after the later put. | holds |
| 8 | Check yourself Q3: disable fork: kills the remaining child processes | S2 | Wait and Fork. | holds |
| 9 | Check yourself Q4: From 2-state and 4-state types: an int that was never written holds: 0 | S1 | Section 3.1. | holds |

Runs: knowledge-src/fork-join-and-mailboxes/proc_tb.sv, 2026-12-28, Verilator 5.053 devel: lint with --lint-only -Wall --timing clean; verilator --binary --timing -j 1, run, output shown on the page without Verilator's report lines.
Check pass: independent checker (agent check), 2026-12-28. The writing session applied the findings; the changed text had no second independent pass.
Domain pass: not needed.
Browser check: see the course's entry in site/README.md.
Review by: none, textbook only.
