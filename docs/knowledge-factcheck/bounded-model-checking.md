# Fact check: Bounded model checking and counterexamples (/knowledge/bounded-model-checking/)

Date: 2026-12-28. Written by the builder (agent).

Misconception: A bounded check that passes has proved the design.
Figures and code: original. Drawn from the concept; nothing traced or copied.

## Sources

- S1: YosysHQ, SBY reference, Read the Docs, undated, https://yosyshq.readthedocs.io/projects/sby/en/latest/reference.html. Access: free, no login, read on 2026-12-28. Licence: not stated on the page. Copyright notice: © 2023 YosysHQ GmbH; used as: cited, not quoted.
- S2: Wikipedia contributors, Model checking, Wikipedia, undated, https://en.wikipedia.org/wiki/Model_checking. Access: free, no login, read on 2026-12-28. Licence: CC BY-SA 4.0 https://creativecommons.org/licenses/by-sa/4.0/. Copyright notice: none shown; used as: cited, not quoted.

Quoted words belong to their authors and stay under the licence named for their source; this repository's LICENSE does not cover them.

## Claims

| # | Claim as on the page | Source | Where in the source | Verdict |
|---|---|---|---|---|
| 1 | bmc is a bounded check of safety properties; depth sets the number of cycles, default 20 | S1 | mode and depth. | holds |
| 2 | Bounded model checking unrolls the machine for k steps | S2 | Techniques section, bounded model checking. | holds |
| 3 | A violation comes with a counterexample trace | S2 | Techniques section, counterexample-guided abstraction refinement. | holds |
| 4 | Run output shown | S1 | Own runs of bug.sv. | holds |
| 5 | Check yourself Q1: A bounded check with depth 20 passes. You know: no failure within 20 steps | S1 | bmc and prove modes. | holds |
| 6 | Check yourself Q2: A counterexample is: inputs that break a property | S2 | Techniques section, counterexample-guided abstraction refinement. | holds |
| 7 | Check yourself Q3: In SBY the number of steps searched is set by: depth | S1 | depth option. | holds |
| 8 | Check yourself Q4: From Debug to the first cause: a short counterexample helps because: there is little to walk back through | this site | Recall of an earlier lesson. | holds |

Runs: knowledge-src/bounded-model-checking/bug.sv, 2026-12-28, SBY with smtbmc and z3 from the OSS CAD Suite: mode bmc depth 4 and depth 5 passed; depth 6 and depth 10 failed in step 5. The page shows selected lines of the report.
Check pass: independent agent, 2026-12-28. Every source reopened and every run repeated; its findings were applied afterwards, and the applied text had no second pass.
Domain pass: not needed.
Browser check: see the course's entry in site/README.md.
Review by: none, textbook only.
