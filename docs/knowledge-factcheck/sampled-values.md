# Fact check: Sampled values: $rose, $fell, $stable, $past (/knowledge/sampled-values/)

Date: 2026-12-28. Written by the builder (agent).

Misconception: $rose(x) fires the instant x goes from 0 to 1.
Figures and code: original. Drawn from the concept; nothing traced or copied.

## Sources

- S1: Stuart Sutherland, Who Put Assertions In My RTL Code? And Why? (SNUG Silicon Valley), Sutherland HDL, 2015, https://sutherland-hdl.com/papers/2015-SNUG-SV_SVA-for-RTL-Designers_paper.pdf. Access: free, no login, read on 2026-12-28. Licence: not stated. Copyright notice: author and Sutherland HDL; used as: cited, not quoted.
- S2: Dan Gisselquist, Getting started with formal methods, ZipCPU, 2017, https://zipcpu.com/blog/2017/10/19/formal-intro.html. Access: free, no login, read on 2026-12-28. Licence: not stated. Copyright notice: none shown; used as: cited, not quoted.
- S3: lowRISC contributors, prim_assert_standard_macros.svh, assertion macros, OpenTitan on GitHub, undated, https://github.com/lowRISC/opentitan/blob/master/hw/ip/prim/rtl/prim_assert_standard_macros.svh. Access: free, no login, read on 2026-12-28. Licence: Apache-2.0. Copyright notice: Copyright lowRISC contributors; used as: cited, not quoted.

Quoted words belong to their authors and stay under the licence named for their source; this repository's LICENSE does not cover them.

## Claims

| # | Claim as on the page | Source | Where in the source | Verdict |
|---|---|---|---|---|
| 1 | Values inside a property are sampled just before the clock event | S3 | Comment on sampling in the macros file. | holds |
| 2 | $rose, $fell, $changed compare previous and current sample points; not triggers | S1 | Section 2.2. | holds |
| 3 | $past(expr, N) is the value N clocks ago | S2 | Section on $past. | holds |
| 4 | $past has no meaningful value before the first edge | S2 | f_past_valid. | holds |
| 5 | $stable is used to require that a signal did not change | S2 | Use of $stable in the formal properties. | holds |
| 6 | Run output shown | S1 | Own run of sampled_tb.sv. | holds |
| 7 | Check yourself Q1: $rose(x) compares: this edge with the previous edge | S1 | Section 2.2: previous sample point against current. | holds |
| 8 | Check yourself Q2: x pulses 0, 1, 0 between two edges. $rose sees: nothing | S1 | Section 2.2: values only on clock edges. | holds |
| 9 | Check yourself Q3: $past(x) gives: x at the previous edge | S2 | $past of an expression N clocks ago. | holds |
| 10 | Check yourself Q4: From Vacuous passes: $rose(req) |-> ack with req always 1 from the start: may never start after the first edge | S1 | $rose needs a 0 to 1 change between samples. | holds |

Runs: knowledge-src/sampled-values/sampled_tb.sv, 2026-12-28, Verilator 5.053 devel: lint with --lint-only -Wall --timing clean; verilator --binary --assert --timing -j 1 and the built program printed the output shown on the page, without Verilator's report lines.
Check pass: independent checker (agent check), 2026-12-28. The writing session applied the findings; the changed text had no second independent pass.
Domain pass: not needed.
Browser check: see the course's entry in site/README.md.
Review by: none, textbook only.
