# Fact check: Immediate and concurrent assertions (/knowledge/immediate-and-concurrent-assertions/)

Date: 2026-12-28. Written by the builder (agent).

Misconception: An assertion fixes or prevents the bug it describes.
Figures and code: original. Drawn from the concept; nothing traced or copied.

## Sources

- S1: Stuart Sutherland, Who Put Assertions In My RTL Code? And Why? (SNUG Silicon Valley), Sutherland HDL, 2015, https://sutherland-hdl.com/papers/2015-SNUG-SV_SVA-for-RTL-Designers_paper.pdf. Access: free, no login, read on 2026-12-28. Licence: not stated. Copyright notice: author and Sutherland HDL; used as: cited, not quoted.
- S2: lowRISC contributors, prim_assert_standard_macros.svh, assertion macros, OpenTitan on GitHub, undated, https://github.com/lowRISC/opentitan/blob/master/hw/ip/prim/rtl/prim_assert_standard_macros.svh. Access: free, no login, read on 2026-12-28. Licence: Apache-2.0. Copyright notice: Copyright lowRISC contributors; used as: cited, not quoted.

Quoted words belong to their authors and stay under the licence named for their source; this repository's LICENSE does not cover them.

## Claims

| # | Claim as on the page | Source | Where in the source | Verdict |
|---|---|---|---|---|
| 1 | An assertion reports where and when a rule broke; output checking may only show it much later | S1 | Section 3. | holds |
| 2 | Immediate assertions execute as procedural statements | S1 | Section 2.1. | holds |
| 3 | Synthesis ignores immediate assertions | S1 | Section 2.1. | holds |
| 4 | Concurrent assertions run throughout simulation and sample on their clock | S1 | Section 2.2. | holds |
| 5 | assert final defers reporting until values are stable | S1 | Section 3.2. | holds |
| 6 | Run output shown | S2 | Own run; S2 shows the same assert property form in production macros. | holds |
| 7 | Check yourself Q1: A passing assertion normally prints: nothing | S1 | Section 2.2: no action is taken on pass unless specified. | holds |
| 8 | Check yourself Q2: Which needs a clock?: Concurrent | S1 | Section 2.2. | holds |
| 9 | Check yourself Q3: Where may an immediate assertion be written?: Inside procedural code | S1 | Section 2.3. | holds |
| 10 | Check yourself Q4: From Self-checking tests: what must a test do without a person reading it?: Decide pass or fail | S1 | Section 3: assertions pinpoint failures. | holds |

Runs: knowledge-src/immediate-and-concurrent-assertions/concurrent_tb.sv, 2026-12-28, Verilator 5.053 devel: lint with --lint-only -Wall --timing clean; verilator --binary --assert --timing -j 1 and the built program printed the output shown on the page, without Verilator's report lines.
Check pass: independent checker (agent check), 2026-12-28. The writing session applied the findings; the changed text had no second independent pass.
Domain pass: not needed.
Browser check: see the course's entry in site/README.md.
Review by: none, textbook only.
