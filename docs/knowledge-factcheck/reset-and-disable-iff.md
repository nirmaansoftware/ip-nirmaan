# Fact check: Resets and disable iff (/knowledge/reset-and-disable-iff/)

Date: 2026-12-28. Written by the builder (agent).

Misconception: Assertions know about reset on their own.
Figures and code: original. Drawn from the concept; nothing traced or copied.

## Sources

- S1: Stuart Sutherland, Who Put Assertions In My RTL Code? And Why? (SNUG Silicon Valley), Sutherland HDL, 2015, https://sutherland-hdl.com/papers/2015-SNUG-SV_SVA-for-RTL-Designers_paper.pdf. Access: free, no login, read on 2026-12-28. Licence: not stated. Copyright notice: author and Sutherland HDL; used as: cited, not quoted.
- S2: lowRISC contributors, prim_assert_standard_macros.svh, assertion macros, OpenTitan on GitHub, undated, https://github.com/lowRISC/opentitan/blob/master/hw/ip/prim/rtl/prim_assert_standard_macros.svh. Access: free, no login, read on 2026-12-28. Licence: Apache-2.0. Copyright notice: Copyright lowRISC contributors; used as: cited, not quoted.
- S3: Dan Gisselquist, Getting started with formal methods, ZipCPU, 2017, https://zipcpu.com/blog/2017/10/19/formal-intro.html. Access: free, no login, read on 2026-12-28. Licence: not stated. Copyright notice: none shown; used as: cited, not quoted.
- S4: Doug Smith, Asynchronous behaviors meet their match with SystemVerilog assertions, DVCon proceedings, 2010, https://dvcon-proceedings.org/wp-content/uploads/asynchronous-behaviors-meet-their-match-with-systemverilog-assertions.pdf. Access: free, no login, read on 2026-12-28. Licence: not stated. Copyright notice: author and Doulos; used as: cited, not quoted.

Quoted words belong to their authors and stay under the licence named for their source; this repository's LICENSE does not cover them.

## Claims

| # | Claim as on the page | Source | Where in the source | Verdict |
|---|---|---|---|---|
| 1 | disable iff turns off a concurrent assertion under a condition such as reset | S1 | Section 2.5. | holds |
| 2 | It cannot be used with immediate assertions | S1 | Section 2.5. | holds |
| 3 | default disable iff applies to a whole module | S1 | Section 2.5. | holds |
| 4 | OpenTitan ASSERT macro adds clock and disable iff | S2 | ASSERT macro. | holds |
| 5 | $assertoff and $asserton control both kinds of assertion | S1 | Section 2.5. | holds |
| 6 | disable iff is level sensitive: it stops new evaluations and ends active ones, asynchronously | S4 | Section 2.1.1 Disable iff. | holds |
| 7 | Verilator 5.053 did not drop a waiting check for a reset pulse between edges | S4 | Own run, 2026-12-28: disable iff (rst) a |-> ##2 b with rst pulsed between edges still reported the failure. | holds |
| 8 | Run output shown | S1 | Own run of reset_tb.sv. | holds |
| 9 | Check yourself Q1: disable iff is for: concurrent assertions | S1 | Section 2.5. | holds |
| 10 | Check yourself Q2: An inverted disable condition causes: silence during normal working | S1 | Section 2.5: turns off under the condition. | holds |
| 11 | Check yourself Q3: Better place for 'only when enabled': the antecedent | S1 | disable iff turns off the whole assertion. | holds |
| 12 | Check yourself Q4: From Sampled values: a rule uses $past just after reset. Risk?: It reads a value from reset time | S3 | $past reads the previous clock. | holds |

Runs: knowledge-src/reset-and-disable-iff/reset_tb.sv, 2026-12-28, Verilator 5.053 devel: lint with --lint-only -Wall --timing clean; verilator --binary --assert --timing -j 1 and the built program printed the output shown on the page, without Verilator's report lines.
Check pass: independent checker (agent check), 2026-12-28. The writing session applied the findings; the changed text had no second independent pass.
Domain pass: not needed.
Browser check: see the course's entry in site/README.md.
Review by: none, textbook only.
