# Fact check: Full proofs: induction and helper invariants (/knowledge/induction-and-helper-invariants/)

Date: 2026-12-28. Written by the builder (agent).

Misconception: If induction fails, the property is false.
Figures and code: original. Drawn from the concept; nothing traced or copied.

## Sources

- S1: YosysHQ, SBY reference, Read the Docs, undated, https://yosyshq.readthedocs.io/projects/sby/en/latest/reference.html. Access: free, no login, read on 2026-12-28. Licence: not stated on the page. Copyright notice: © 2023 YosysHQ GmbH; used as: cited, not quoted.
- S2: Dan Gisselquist, Getting started with formal methods, ZipCPU, 2017, https://zipcpu.com/blog/2017/10/19/formal-intro.html. Access: free, no login, read on 2026-12-28. Licence: not stated. Copyright notice: none shown; used as: cited, not quoted.
- S3: YosysHQ, SBY formal extensions to Verilog, Read the Docs, undated, https://yosyshq.readthedocs.io/projects/sby/en/latest/verilog.html. Access: free, no login, read on 2026-12-28. Licence: not stated on the page. Copyright notice: © 2023 YosysHQ GmbH; used as: cited, not quoted.

Quoted words belong to their authors and stay under the licence named for their source; this repository's LICENSE does not cover them.

## Claims

| # | Claim as on the page | Source | Where in the source | Verdict |
|---|---|---|---|---|
| 1 | prove is an unbounded check using k-induction; depth sets k | S1 | mode and depth. | holds |
| 2 | The induction step can start from states that are not reachable | S2 | State Sets. | holds |
| 3 | The base case checks the first steps from the start | S2 | State Sets. | holds |
| 4 | prove may give UNKNOWN when an assertion can be made to fail in the induction step | S3 | assert. | holds |
| 5 | Run output shown | S1 | Own runs of ind.sv. | holds |
| 6 | Check yourself Q1: The base case checks: the first steps from the start | S2 | State Sets. | holds |
| 7 | Check yourself Q2: The induction step may start in: any state satisfying the property | S2 | State Sets. | holds |
| 8 | Check yourself Q3: UNKNOWN from prove means: neither a proof nor a real failure | S3 | prove may yield UNKNOWN. | holds |
| 9 | Check yourself Q4: From Sequences, delays and implication: |=> checks: the next edge | this site | Recall of an earlier lesson. | holds |

Runs: knowledge-src/induction-and-helper-invariants/ind.sv, 2026-12-28, SBY with smtbmc and z3 from the OSS CAD Suite: mode prove depth 3: without HELPER the base case passed and induction failed (UNKNOWN); with -DHELPER both passed. Without HELPER, depth 4 passed. The page shows selected lines of the report.
Check pass: independent agent, 2026-12-28. Every source reopened and every run repeated; its findings were applied afterwards, and the applied text had no second pass.
Domain pass: not needed.
Browser check: see the course's entry in site/README.md.
Review by: none, textbook only.
