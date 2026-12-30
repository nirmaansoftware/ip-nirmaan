# Fact check: Vacuous passes (/knowledge/vacuous-passes/)

Date: 2026-12-28. Written by the builder (agent).

Misconception: No assertion failures means the behaviour was checked and is right.
Figures and code: original. Drawn from the concept; nothing traced or copied.

## Sources

- S1: Stuart Sutherland, Who Put Assertions In My RTL Code? And Why? (SNUG Silicon Valley), Sutherland HDL, 2015, https://sutherland-hdl.com/papers/2015-SNUG-SV_SVA-for-RTL-Designers_paper.pdf. Access: free, no login, read on 2026-12-28. Licence: not stated. Copyright notice: author and Sutherland HDL; used as: cited, not quoted.
- S2: Verilator authors, Verilator user's guide: Simulating, coverage analysis, Verilator, undated, https://verilator.org/guide/latest/simulating.html. Access: free, no login, read on 2026-12-28. Licence: LGPL-3.0 or Artistic-2.0, as the page footer states. Copyright notice: Copyright 2026 by Wilson Snyder; used as: cited, not quoted.

Quoted words belong to their authors and stay under the licence named for their source; this repository's LICENSE does not cover them.

## Claims

| # | Claim as on the page | Source | Where in the source | Verdict |
|---|---|---|---|---|
| 1 | A false antecedent gives a vacuous success | S1 | Section 2.2. | holds |
| 2 | cover property tracks whether a condition was observed | S2 | Property coverage. | holds |
| 3 | Verilator needs --coverage or --coverage-user for hand-written cover points | S2 | Coverage analysis. | holds |
| 4 | Cover action printed nothing without the option | S2 | Own run of kinds_tb.sv with and without the option. | holds |
| 5 | Run output shown | S2 | Own run of vacuous_tb.sv. | holds |
| 6 | Check yourself Q1: A vacuous pass happens when: the antecedent is false | S1 | Section 2.2: aborted threads are vacuous successes. | holds |
| 7 | Check yourself Q2: What shows that a rule was exercised?: A cover hit on its antecedent | S2 | Cover property records that a point was observed. | holds |
| 8 | Check yourself Q3: A cover statement fails the test when not hit: False | S2 | Coverage points are counted, not checked. | holds |
| 9 | Check yourself Q4: From Sequences: how many checks can be in flight?: One may start at every edge | S1 | Section 2.2. | holds |

Runs: knowledge-src/vacuous-passes/vacuous_tb.sv, 2026-12-28, Verilator 5.053 devel: lint with --lint-only -Wall --timing clean; verilator --binary --assert --timing -j 1 --coverage-user and the built program printed the output shown on the page, without Verilator's report lines.
Check pass: independent checker (agent check), 2026-12-28. The writing session applied the findings; the changed text had no second independent pass.
Domain pass: not needed.
Browser check: see the course's entry in site/README.md.
Review by: none, textbook only.
