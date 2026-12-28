# Fact check: Triage: signatures and buckets (/knowledge/triage-signatures-and-buckets/)

Date: 2026-12-28. Written by the builder (agent).

Misconception: Each failing test is a separate bug.
Figures and code: original. Drawn from the concept; nothing traced or copied.

## Sources

- S1: Kirk Glerum and others, Debugging in the (very) large: ten years of implementation and experience, Microsoft Research (SOSP 2009), 2009, https://www.microsoft.com/en-us/research/wp-content/uploads/2016/02/sosp153-glerum-web.pdf. Access: free, no login, read on 2026-12-28. Licence: not stated; publisher copy free to read. Copyright notice: authors' paper; used as: cited, not quoted.
- S2: lowRISC contributors, Verification methodology, OpenTitan, undated, https://opentitan.org/book/doc/contributing/dv/methodology/index.html. Access: free, no login, read on 2026-12-28. Licence: Apache-2.0 (project documentation). Copyright notice: Copyright lowRISC contributors; used as: cited, not quoted.

Quoted words belong to their authors and stay under the licence named for their source; this repository's LICENSE does not cover them.

## Claims

| # | Claim as on the page | Source | Where in the source | Verdict |
|---|---|---|---|---|
| 1 | The ideal is one bug per bucket and one bucket per bug | S1 | Section 2.1. | holds |
| 2 | No algorithm achieving the ideal is known; heuristics that expand and condense buckets are used | S1 | Sections 2.1 and 3. | holds |
| 3 | Nightly results are analysed and triaged the next morning | S2 | Nightly. | holds |
| 4 | The first error is the one to take | this lesson | Reasoning: later errors can be effects of the first. | holds |
| 5 | Run output shown | S1 | Own run of triage.py. | holds |
| 6 | Check yourself Q1: A signature should leave out: the time and the random data | S1 | Section 3, bucketing heuristics. | holds |
| 7 | Check yourself Q2: A bucket holds: failures that probably share a cause | S1 | Section 2.1. | holds |
| 8 | Check yourself Q3: A heuristic that splits buckets guards against: two bugs in one bucket | S1 | Section 3. | holds |
| 9 | Check yourself Q4: From Reading a UVM log: where do you start reading a failing log?: At the first error | S2 | Regressions: results analysed and triaged. | holds |

Runs: knowledge-src/triage-signatures-and-buckets/triage.py, 2026-12-28, Python 3: python3 triage.py printed the output shown.
Check pass: no independent pass. The writing session checked the claims against the source text as it wrote them.
Domain pass: not needed.
Browser check: see the course's entry in site/README.md.
Review by: none, textbook only.
