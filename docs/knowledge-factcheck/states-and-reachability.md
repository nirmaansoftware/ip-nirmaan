# Fact check: All inputs at once: states and reachability (/knowledge/states-and-reachability/)

Date: 2026-12-28. Written by the builder (agent).

Misconception: Formal verification is a simulator that runs very many random tests.
Figures and code: original. Drawn from the concept; nothing traced or copied.

## Sources

- S1: YosysHQ, SBY formal extensions to Verilog, Read the Docs, undated, https://yosyshq.readthedocs.io/projects/sby/en/latest/verilog.html. Access: free, no login, read on 2026-12-28. Licence: not stated on the page. Copyright notice: © 2023 YosysHQ GmbH; used as: cited, not quoted.
- S2: Wikipedia contributors, Model checking, Wikipedia, undated, https://en.wikipedia.org/wiki/Model_checking. Access: free, no login, read on 2026-12-28. Licence: CC BY-SA 4.0 https://creativecommons.org/licenses/by-sa/4.0/. Copyright notice: none shown; used as: cited, not quoted.

Quoted words belong to their authors and stay under the licence named for their source; this repository's LICENSE does not cover them.

## Claims

| # | Claim as on the page | Source | Where in the source | Verdict |
|---|---|---|---|---|
| 1 | Model checking searches a finite state system against a specification | S2 | Opening section. | holds |
| 2 | State space growth is the main difficulty | S2 | Techniques section, state explosion. | holds |
| 3 | An assertion is something the solver tries to make false | S1 | Immediate assertions. | holds |
| 4 | Run output shown | S1 | Own runs of reach.sv. | holds |
| 5 | Check yourself Q1: A 4 bit counter that wraps after 9 reaches: 10 states | this lesson | Counting the values of reach.sv; own run. | holds |
| 6 | Check yourself Q2: In formal checking the inputs are: every value allowed | S1 | Expressions asserted are searched over sets of inputs. | holds |
| 7 | Check yourself Q3: State explosion means: states grow very fast with size | S2 | Techniques section. | holds |
| 8 | Check yourself Q4: From Assert, assume, cover: cover asks: for a way to make something happen | this site | Recall of an earlier lesson. | holds |

Runs: knowledge-src/states-and-reachability/reach.sv, 2026-12-28, SBY with smtbmc and z3 from the OSS CAD Suite: mode cover depth 20 reached the cover in step 9; mode prove with the same settings passed. The page shows selected lines of the report.
Check pass: independent agent, 2026-12-28. Every source reopened and every run repeated; its findings were applied afterwards, and the applied text had no second pass.
Domain pass: not needed.
Browser check: see the course's entry in site/README.md.
Review by: none, textbook only.
