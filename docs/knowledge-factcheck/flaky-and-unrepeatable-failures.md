# Fact check: Flaky and unrepeatable failures (/knowledge/flaky-and-unrepeatable-failures/)

Date: 2026-12-28. Written by the builder (agent).

Misconception: If it passes on the rerun, it was not a real problem.
Figures and code: original. Drawn from the concept; nothing traced or copied.

## Sources

- S1: Qingzhou Luo, Farah Hariri, Lamyaa Eloussi and Darko Marinov, An empirical analysis of flaky tests, FSE 2014, author copy at the University of Illinois, 2014, https://mir.cs.illinois.edu/~marinov/publications/LuoETAL14FlakyTestsAnalysis.pdf. Access: free, no login, read on 2026-12-28. Licence: not stated; author copy free to read. Copyright notice: Copyright 2014 ACM; used as: cited, not quoted.
- S2: Verilator authors, Verilator user's guide: simulation runtime arguments, Verilator, undated, https://verilator.org/guide/latest/exe_sim.html. Access: free, no login, read on 2026-12-28. Licence: LGPL-3.0 or Artistic-2.0. Copyright notice: Copyright 2026 by Wilson Snyder; used as: cited, not quoted.

Quoted words belong to their authors and stay under the licence named for their source; this repository's LICENSE does not cover them.

## Claims

| # | Claim as on the page | Source | Where in the source | Verdict |
|---|---|---|---|---|
| 1 | A flaky test has a non-deterministic outcome for a given version and can hide real bugs | S1 | Introduction. | holds |
| 2 | The top causes among 201 studied commits are async wait, concurrency and test order dependency | S1 | Finding F.1. | holds |
| 3 | Failing tests are rerun to find out whether they are flaky | S1 | Introduction. | holds |
| 4 | Verilator sets starting values at run time when built with --x-initial unique | S2 | +verilator+rand+reset. | holds |
| 5 | The list of hardware testbench causes | this lesson | Reasoning by analogy with the study; no source gives this list. | holds |
| 6 | Run output shown | S2 | Own runs of flaky_tb.sv. | holds |
| 7 | Check yourself Q1: A flaky test: can pass or fail with the same code | S1 | Introduction. | holds |
| 8 | Check yourself Q2: Among the commonest causes in the study of software projects: concurrency and test order | S1 | Finding F.1. | holds |
| 9 | Check yourself Q3: A failing run that passes on rerun should be: kept, with its seed and version, and investigated | S1 | Introduction. | holds |
| 10 | Check yourself Q4: From X and Z in simulation: what can an unreset register hold in real hardware?: either 0 or 1 | this site | Recall of an earlier lesson; see the fact-check file of x-and-z. | holds |

Runs: knowledge-src/flaky-and-unrepeatable-failures/flaky_tb.sv, 2026-12-28, Verilator 5.053 devel: lint with --lint-only -Wall --timing clean; built with --binary --timing --x-initial unique; run with +verilator+rand+reset+0 and with +verilator+rand+reset+2 and seeds 1 to 5 (the seed labels were added when listing). The page shows the output without Verilator's report lines.
Check pass: independent checker (agent check), 2026-12-28, sources reopened and examples rerun. The writing session applied the findings; the changed text had no second independent pass.
Domain pass: not needed.
Browser check: see the course's entry in site/README.md.
Review by: none, textbook only.
