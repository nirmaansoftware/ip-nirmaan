# Fact check: Crossing one bit (/knowledge/crossing-one-bit/)

Date: 2026-12-28. Written by the builder (agent).

Misconception: Two flip-flops are enough for any one-bit signal.
Figures and code: original. Drawn from the concept; nothing traced or copied.

## Sources

- S1: Wikipedia contributors, Clock domain crossing, Wikipedia, undated, https://en.wikipedia.org/wiki/Clock_domain_crossing. Access: free, no login, read on 2026-12-28. Licence: CC BY-SA 4.0 https://creativecommons.org/licenses/by-sa/4.0/. Copyright notice: none shown; used as: cited, not quoted.
- S2: lowRISC contributors, prim_pulse_sync.sv, pulse synchronizer, OpenTitan on GitHub, undated, https://github.com/lowRISC/opentitan/blob/master/hw/ip/prim/rtl/prim_pulse_sync.sv. Access: free, no login, read on 2026-12-28. Licence: Apache-2.0. Copyright notice: Copyright lowRISC contributors; used as: cited, not quoted.
- S3: Aman Kumar, Muhammad Ul Haque Khan and Bijitendra Mittra, Pragmatic formal verification methodology for clock domain crossing (CDC), arXiv, 2024, https://arxiv.org/pdf/2406.06533. Access: free, no login, read on 2026-12-28. Licence: arXiv.org perpetual non-exclusive license 1.0. Copyright notice: authors' paper; used as: cited, not quoted.

Quoted words belong to their authors and stay under the licence named for their source; this repository's LICENSE does not cover them.

## Claims

| # | Claim as on the page | Source | Where in the source | Verdict |
|---|---|---|---|---|
| 1 | A level must be held longer than one receiving period, with margin | this lesson | Domain pass reasoning; one and a half periods is a common rule. | holds |
| 2 | A two flip-flop synchronizer cannot reliably pass a one-cycle pulse to a slower clock; a toggle synchronizer can | S1 | Synchronizing to slower domains, toggle synchronizer. | holds |
| 3 | Pulses must be spaced apart according to the clock ratio | S2 | Header comment of the module. | holds |
| 4 | Feedback from the destination may be needed | S1 | Synchronizing to slower domains. | holds |
| 5 | Combinational logic on a synchronizer path can glitch, which structural analysis looks for | S3 | Section III, conventional CDC verification. | holds |
| 6 | Run output shown | this lesson | Own run of pulse_tb.sv. | holds |
| 7 | Check yourself Q1: A short pulse into a slow domain: may be missed | S1 | Toggle synchronizer. | holds |
| 8 | Check yourself Q2: A toggle synchronizer sends: a change of level | S2 | The level conversion in the module. | holds |
| 9 | Check yourself Q3: Before a synchronizer the signal should come from: a flip-flop | S3 | Section III, glitches on synchronizer paths. | holds |
| 10 | Check yourself Q4: From Delay and glitches: a glitch is: a short unwanted change | this site | Recall of an earlier lesson; see the fact-check file of delay-and-glitches. | holds |

Runs: knowledge-src/crossing-one-bit/pulse_tb.sv, 2026-12-28, Verilator 5.053 devel: lint with --lint-only -Wall --timing clean; built with --binary --timing and run. The page shows the output without Verilator's report lines.
Check pass: independent checker (agent check), 2026-12-28, sources reopened and examples rerun. The writing session applied the findings; the changed text had no second independent pass.
Domain pass: clock domain crossing reviewer (agent check), 2026-12-28, separate from the check pass. Findings applied by the writing session.
Browser check: see the course's entry in site/README.md.
Review by: none, textbook only.
