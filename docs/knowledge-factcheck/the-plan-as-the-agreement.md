# Fact check: The plan as the agreement (/knowledge/the-plan-as-the-agreement/)

Date: 2026-12-28. Written by the builder (agent).

Misconception: If every test passes, the design has been verified.
Figures and code: original. Drawn from the concept; nothing traced or copied.

## Sources

- S1: lowRISC contributors, Verification methodology, OpenTitan, undated, https://opentitan.org/book/doc/contributing/dv/methodology/index.html. Access: free, no login, read on 2026-12-28. Licence: not stated on the page. Copyright notice: none shown; used as: cited, not quoted.
- S2: Wikipedia contributors, Test plan, Wikipedia, undated, https://en.wikipedia.org/wiki/Test_plan. Access: free, no login, read on 2026-12-28. Licence: CC BY-SA 4.0 https://creativecommons.org/licenses/by-sa/4.0/. Copyright notice: none shown; used as: cited, not quoted.
- S3: Wikipedia contributors, Functional verification, Wikipedia, undated, https://en.wikipedia.org/wiki/Functional_verification. Access: free, no login, read on 2026-12-28. Licence: CC BY-SA 4.0 https://creativecommons.org/licenses/by-sa/4.0/. Copyright notice: none shown; used as: cited, not quoted.
- S4: lowRISC contributors, Signoff checklist, OpenTitan, undated, https://opentitan.org/book/doc/project_governance/checklist/index.html. Access: free, no login, read on 2026-12-28. Licence: not stated on the page. Copyright notice: none shown; used as: cited, not quoted.
- S5: Boobalan Anantharaman and Arunkumar Narayanamurthy, Power aware verification strategy for SoCs, DVCon 2013 proceedings, 2013, https://dvcon-proceedings.org/wp-content/uploads/power-aware-verification-strategy-for-socs.pdf. Access: free, no login, read on 2026-12-28. Licence: not stated. Copyright notice: none shown; used as: cited, not quoted.

Quoted words belong to their authors and stay under the licence named for their source; this repository's LICENSE does not cover them.

## Claims

| # | Claim as on the page | Source | Where in the source | Verdict |
|---|---|---|---|---|
| 1 | A testplan lists planned tests for the features in the specification, with a functional coverage plan | S1 | Testplan. | holds |
| 2 | Nightly results are annotated onto the testplan | S1 | Testplan. | holds |
| 3 | A test plan documents how a product is verified to meet its specification; coverage is derived from it | S2 | Test plans and Test coverage. | holds |
| 4 | A verification plan is a living document that defines scope and success criteria | S3 | The verification plan. | holds |
| 5 | Users of a block can drive the testing requirements in review | S1 | Passage on testplan review. | holds |
| 6 | The testplan is reviewed with key stakeholders | S4 | TESTPLAN_REVIEWED. | holds |
| 7 | Design changes after review are captured in the testplan | S4 | DESIGN_DELTAS_CAPTURED. | holds |
| 8 | Planning starts with a measurable plan with goals and priorities, and closure is when goals are met | S5 | Introduction. | holds |
| 9 | Test plan templates list features not to be tested | S2 | IEEE 829 test plan structure. | holds |
| 10 | Check yourself Q1: A verification plan is derived from: the specification | S2 | Test coverage. | holds |
| 11 | Check yourself Q2: A coverage point that was hit shows: the case actually happened | S1 | Testplan. | holds |
| 12 | Check yourself Q3: Items left out of testing should be: recorded | S2 | IEEE 829 structure, features not to be tested. | holds |
| 13 | Check yourself Q4: From Where formal fits: a formal result needs beside it: its mode, assumptions and any depth limit | this site | Recall of an earlier lesson. | holds |

Runs: none; the pictures are drawn to explain.
Check pass: independent agent, 2026-12-28. Every source reopened; its findings were applied afterwards, and the applied text had no second pass.
Domain pass: not needed.
Browser check: see the course's entry in site/README.md.
Review by: none, textbook only.
