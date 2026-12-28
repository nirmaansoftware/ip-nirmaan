# Fact check: Code coverage: line, branch, toggle, state (/knowledge/code-coverage/)

Date: 2026-12-28. Written by the builder (agent).

Misconception: 100 percent code coverage means the design is verified.
Figures and code: original. Drawn from the concept; nothing traced or copied.

## Sources

- S1: lowRISC contributors, Verification methodology, OpenTitan, undated, https://opentitan.org/book/doc/contributing/dv/methodology/index.html. Access: free, no login, read on 2026-12-28. Licence: Apache-2.0 (project documentation). Copyright notice: Copyright lowRISC contributors; used as: cited, not quoted.
- S2: Verilator authors, Verilator user's guide: Simulating, coverage analysis, Verilator, undated, https://verilator.org/guide/latest/simulating.html. Access: free, no login, read on 2026-12-28. Licence: not stated on the page. Copyright notice: none shown; used as: cited, not quoted.
- S3: Wikipedia contributors, Code coverage, Wikipedia, undated, https://en.wikipedia.org/wiki/Code_coverage. Access: free, no login, read on 2026-12-28. Licence: CC BY-SA 4.0. Copyright notice: none shown; used as: cited, not quoted.

Quoted words belong to their authors and stay under the licence named for their source; this repository's LICENSE does not cover them.

## Claims

| # | Claim as on the page | Source | Where in the source | Verdict |
|---|---|---|---|---|
| 1 | Tools extract lines, branches, FSMs, conditions and toggles without extra effort | S1 | Code Coverage. | holds |
| 2 | Definitions of line, toggle, FSM state, FSM transition and branch coverage | S1 | Code Coverage. | holds |
| 3 | Toggle closed on IO ports | S1 | Toggle Coverage. | holds |
| 4 | Full statement coverage can miss a branch outcome | S3 | Basic coverage criteria. | holds |
| 5 | Verilator FSM coverage is experimental | S2 | FSM Coverage. | holds |
| 6 | Run output shown | S2 | Own run of fsm_tb.sv. | holds |
| 7 | Check yourself Q1: Code coverage is collected: automatically from the design code | S1 | Code Coverage. | holds |
| 8 | Check yourself Q2: A bit that is always 0 fails which measure?: Toggle | S1 | Toggle Coverage. | holds |
| 9 | Check yourself Q3: 100 percent code coverage shows: that the code ran | S1 | Do we need both types. | holds |
| 10 | Check yourself Q4: From The verification plan: what lists the features to test?: The plan | S1 | Testplan covers features in the specification. | holds |

Runs: knowledge-src/code-coverage/fsm_tb.sv, 2026-12-28, Verilator 5.053 devel: lint with --lint-only -Wall --timing clean; --binary --coverage --coverage-fsm, then verilator_coverage; summary lines for expr are left out. The page shows the output without Verilator's report lines.
Check pass: no independent pass. The writing session checked the claims against the source text as it wrote them.
Domain pass: not needed.
Browser check: see the course's entry in site/README.md.
Review by: none, textbook only.
