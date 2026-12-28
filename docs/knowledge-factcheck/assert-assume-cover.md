# Fact check: Assert, assume, cover (/knowledge/assert-assume-cover/)

Date: 2026-12-28. Written by the builder (agent).

Misconception: assume is just a softer assert.
Figures and code: original. Drawn from the concept; nothing traced or copied.

## Sources

- S1: Stuart Sutherland, Who Put Assertions In My RTL Code? And Why? (SNUG Silicon Valley), Sutherland HDL, 2015, https://sutherland-hdl.com/papers/2015-SNUG-SV_SVA-for-RTL-Designers_paper.pdf. Access: free, no login, read on 2026-12-28. Licence: not stated. Copyright notice: author and Sutherland HDL; used as: cited, not quoted.
- S2: Dan Gisselquist, Getting started with formal methods, ZipCPU, 2017, https://zipcpu.com/blog/2017/10/19/formal-intro.html. Access: free, no login, read on 2026-12-28. Licence: not stated. Copyright notice: none shown; used as: cited, not quoted.
- S3: Verilator authors, Verilator user's guide: Simulating, coverage analysis, Verilator, undated, https://verilator.org/guide/latest/simulating.html. Access: free, no login, read on 2026-12-28. Licence: LGPL-3.0 or Artistic-2.0, as the page footer states. Copyright notice: Copyright 2026 by Wilson Snyder; used as: cited, not quoted.
- S4: YosysHQ, SBY reference, Read the Docs, undated, https://yosyshq.readthedocs.io/projects/sby/en/latest/reference.html. Access: free, no login, read on 2026-12-28. Licence: not stated on the page. Copyright notice: Copyright YosysHQ; used as: cited, not quoted.
- S5: lowRISC contributors, prim_assert_standard_macros.svh, assertion macros, OpenTitan on GitHub, undated, https://github.com/lowRISC/opentitan/blob/master/hw/ip/prim/rtl/prim_assert_standard_macros.svh. Access: free, no login, read on 2026-12-28. Licence: Apache-2.0. Copyright notice: Copyright lowRISC contributors; used as: cited, not quoted.

Quoted words belong to their authors and stay under the licence named for their source; this repository's LICENSE does not cover them.

## Claims

| # | Claim as on the page | Source | Where in the source | Verdict |
|---|---|---|---|---|
| 1 | A formal tool forces assumes to hold and does not prove them | S2 | Section on assume. | holds |
| 2 | In simulation a failed assume halts or reports like a failed assert | S2 | Section on assume. | holds |
| 3 | SBY has separate bmc, prove and cover modes | S4 | Mode option. | holds |
| 4 | cover property is a coverage point in Verilator | S3 | Property coverage. | holds |
| 5 | OpenTitan has ASSERT, ASSUME and COVER macros | S5 | Macro definitions. | holds |
| 6 | Run output shown | S3 | Own run of kinds_tb.sv. | holds |
| 7 | Check yourself Q1: Which does a formal tool take as given?: assume | S2 | assume forces the condition to hold. | holds |
| 8 | Check yourself Q2: A broken assume in simulation points first at: the stimulus | S2 | Simulator reports a failed assume like a failed assert. | holds |
| 9 | Check yourself Q3: An over-strong assume makes proofs: pass without meaning | S2 | Paths breaking an assume are not considered. | holds |
| 10 | Check yourself Q4: From Resets and disable iff: a disable condition that is always true: hides every failure | S1 | Section 2.5. | holds |

Runs: knowledge-src/assert-assume-cover/kinds_tb.sv, 2026-12-28, Verilator 5.053 devel: lint with --lint-only -Wall --timing clean; verilator --binary --assert --timing -j 1 --coverage-user and the built program printed the output shown on the page, without Verilator's report lines.
Check pass: independent checker (agent check), 2026-12-28. The writing session applied the findings; the changed text had no second independent pass.
Domain pass: not needed.
Browser check: see the course's entry in site/README.md.
Review by: none, textbook only.
