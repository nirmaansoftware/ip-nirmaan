# Fact check: Equivalence checking (/knowledge/equivalence-checking/)

Date: 2026-12-28. Written by the builder (agent).

Misconception: If two designs are equivalent, they are correct.
Figures and code: original. Drawn from the concept; nothing traced or copied.

## Sources

- S1: Wikipedia contributors, Formal equivalence checking, Wikipedia, undated, https://en.wikipedia.org/wiki/Formal_equivalence_checking. Access: free, no login, read on 2026-12-28. Licence: CC BY-SA 4.0 https://creativecommons.org/licenses/by-sa/4.0/. Copyright notice: none shown; used as: cited, not quoted.
- S2: YosysHQ, Yosys command reference: passes for equivalence checking, Read the Docs, undated, https://yosyshq.readthedocs.io/projects/yosys/en/latest/cmd/index_passes_equiv.html. Access: free, no login, read on 2026-12-28. Licence: not stated on the page. Copyright notice: © 2026 YosysHQ GmbH; used as: cited, not quoted.

Quoted words belong to their authors and stay under the licence named for their source; this repository's LICENSE does not cover them.

## Claims

| # | Claim as on the page | Source | Where in the source | Verdict |
|---|---|---|---|---|
| 1 | Equivalence checking formally proves two representations behave the same | S1 | Opening section. | holds |
| 2 | Machine equivalence: the same outputs clock by clock for any valid inputs | S1 | Levels of abstraction. | holds |
| 3 | Retiming and recoded state need more general methods | S1 | Generalizations. | holds |
| 4 | miter -equiv creates a circuit with a trigger output | S2 | Note on miter. | holds |
| 5 | Run output shown | S2 | Own runs of equiv.ys. | holds |
| 6 | Check yourself Q1: Equivalence checking compares: two versions of a design | S1 | Opening section. | holds |
| 7 | Check yourself Q2: It needs: no test vectors | S1 | Synchronous machine equivalence. | holds |
| 8 | Check yourself Q3: A miter's output is raised when: the two differ | S2 | miter -equiv, trigger output. | holds |
| 9 | Check yourself Q4: From What synthesis ignores: synthesis output is: a netlist of gates | this site | Recall of an earlier lesson. | holds |

Runs: knowledge-src/equivalence-checking/equiv.ys with gold.sv, good.sv and bad.sv, 2026-12-28, Yosys from the OSS CAD Suite: good.sv passed, bad.sv failed with the values shown.
Check pass: independent agent, 2026-12-28. Every source reopened and every run repeated; its findings were applied afterwards, and the applied text had no second pass.
Domain pass: not needed.
Browser check: see the course's entry in site/README.md.
Review by: none, textbook only.
