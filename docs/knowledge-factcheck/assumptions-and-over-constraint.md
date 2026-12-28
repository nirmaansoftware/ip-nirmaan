# Fact check: Assumptions and over-constraint (/knowledge/assumptions-and-over-constraint/)

Date: 2026-12-28. Written by the builder (agent).

Misconception: More assumptions make a proof stronger.
Figures and code: original. Drawn from the concept; nothing traced or copied.

## Sources

- S1: YosysHQ, SBY formal extensions to Verilog, Read the Docs, undated, https://yosyshq.readthedocs.io/projects/sby/en/latest/verilog.html. Access: free, no login, read on 2026-12-28. Licence: not stated on the page. Copyright notice: Copyright YosysHQ; used as: cited, not quoted.
- S2: Dan Gisselquist, Getting started with formal methods, ZipCPU, 2017, https://zipcpu.com/blog/2017/10/19/formal-intro.html. Access: free, no login, read on 2026-12-28. Licence: not stated. Copyright notice: none shown; used as: cited, not quoted.

Quoted words belong to their authors and stay under the licence named for their source; this repository's LICENSE does not cover them.

## Claims

| # | Claim as on the page | Source | Where in the source | Verdict |
|---|---|---|---|---|
| 1 | An assumption restricts what the tool examines | S1 | assume. | holds |
| 2 | Too strong assumptions hide behaviour from the proof | S2 | Section on assume. | holds |
| 3 | cover asks for a trace that reaches a condition, and an unreached one fails the run | S1 | cover. | holds |
| 4 | Contradictory assumptions make assertions hold emptily | this lesson | Follows from the definition of assume. | holds |
| 5 | Run output shown | S1 | Own runs of over.sv. | holds |
| 6 | Check yourself Q1: An assumption: removes runs from the search | S1 | assume. | holds |
| 7 | Check yourself Q2: After adding an assumption a failing proof passes. First: ask whether the real surroundings promise it | S2 | Assumptions. | holds |
| 8 | Check yourself Q3: An unreached cover suggests: the search never gets to that case | S1 | cover. | holds |
| 9 | Check yourself Q4: From Vacuous passes: a rule whose left side never happens: cannot fail | this site | Recall of an earlier lesson. | holds |

Runs: knowledge-src/assumptions-and-over-constraint/over.sv, 2026-12-28, SBY with smtbmc and z3 from the OSS CAD Suite: mode bmc depth 6 failed; with -DTOO_STRONG it passed; mode cover depth 6 with -DTOO_STRONG left the cover unreached. The page shows selected lines of the report.
Check pass: no independent pass. The writing session checked the claims against the source text as it wrote them.
Domain pass: not needed.
Browser check: see the course's entry in site/README.md.
Review by: none, textbook only.
