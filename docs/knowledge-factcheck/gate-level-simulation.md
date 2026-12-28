# Fact check: Gate-level simulation (/knowledge/gate-level-simulation/)

Date: 2026-12-28. Written by the builder (agent).

Misconception: Equivalence checking passed, so there is nothing left to learn from the gates.
Figures and code: original. Drawn from the concept; nothing traced or copied.

## Sources

- S1: Wikipedia contributors, Formal equivalence checking, Wikipedia, undated, https://en.wikipedia.org/wiki/Formal_equivalence_checking. Access: free, no login, read on 2026-12-28. Licence: CC BY-SA 4.0 https://creativecommons.org/licenses/by-sa/4.0/. Copyright notice: none shown; used as: cited, not quoted.
- S2: lowRISC contributors, Verification methodology, OpenTitan, undated, https://opentitan.org/book/doc/contributing/dv/methodology/index.html. Access: free, no login, read on 2026-12-28. Licence: not stated on the page. Copyright notice: none shown; used as: cited, not quoted.
- S3: Wikipedia contributors, Standard Delay Format, Wikipedia, undated, https://en.wikipedia.org/wiki/Standard_Delay_Format. Access: free, no login, read on 2026-12-28. Licence: CC BY-SA 4.0 https://creativecommons.org/licenses/by-sa/4.0/. Copyright notice: none shown; used as: cited, not quoted.
- S4: Wikipedia contributors, Logic simulation, Wikipedia, undated, https://en.wikipedia.org/wiki/Logic_simulation. Access: free, no login, read on 2026-12-28. Licence: CC BY-SA 4.0 https://creativecommons.org/licenses/by-sa/4.0/. Copyright notice: none shown; used as: cited, not quoted.
- S5: Icarus Verilog project, VVP command line flags, Icarus Verilog documentation, undated, https://steveicarus.github.io/iverilog/usage/vvp_flags.html. Access: free, no login, read on 2026-12-28. Licence: not stated on the page. Copyright notice: none shown; used as: cited, not quoted.

Quoted words belong to their authors and stay under the licence named for their source; this repository's LICENSE does not cover them.

## Claims

| # | Claim as on the page | Source | Where in the source | Verdict |
|---|---|---|---|---|
| 1 | Re-simulating the netlist is called gate level logic simulation; it is slow and only as good as its tests | S1 | Passage on gate level logic simulation. | holds |
| 2 | RTL simulation can hide unknowns that gate simulation shows | S2 | X-Propagation section. | holds |
| 3 | X propagation modes exist in RTL simulators | S2 | X-Propagation section. | holds |
| 4 | SDF holds delays and is used for back-annotation | S3 | Opening section. | holds |
| 5 | Event simulation does not replace static timing analysis | S4 | Event simulation versus cycle simulation. | holds |
| 6 | A simulator can read SDF for back-annotation | S5 | SDF Support. | holds |
| 7 | Run output shown | this lesson | Own runs. | holds |
| 8 | Check yourself Q1: With sel unknown, the RTL above gives y the value of: b | this lesson | Own run of pick.sv. | holds |
| 9 | Check yourself Q2: Gate-level simulation is: slower than RTL simulation | S1 | Gate level logic simulation. | holds |
| 10 | Check yourself Q3: SDF files carry: delays | S3 | Opening section. | holds |
| 11 | Check yourself Q4: From Equivalence checking: a miter looks for: inputs where two versions differ | this site | Recall of an earlier lesson. | holds |

Runs: knowledge-src/gate-level-simulation/pick.sv with pick_tb.sv, 2026-12-28, Icarus Verilog 14.0 devel on the RTL (y=1); netlist made by Yosys 0.69 (synth -flatten; abc -g NAND; write_verilog -noattr -noexpr) and simulated with Yosys simcells.v (y=x).
Check pass: no independent pass. The writing session checked the claims against the source text as it wrote them.
Domain pass: not needed.
Browser check: see the course's entry in site/README.md.
Review by: none, textbook only.
