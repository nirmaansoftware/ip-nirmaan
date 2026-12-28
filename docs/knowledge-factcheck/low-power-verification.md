# Fact check: Low-power verification (/knowledge/low-power-verification/)

Date: 2026-12-28. Written by the builder (agent).

Misconception: A block that is switched off simply outputs zero.
Figures and code: original. Drawn from the concept; nothing traced or copied.

## Sources

- S1: Wikipedia contributors, Power gating, Wikipedia, undated, https://en.wikipedia.org/wiki/Power_gating. Access: free, no login, read on 2026-12-28. Licence: CC BY-SA 4.0 https://creativecommons.org/licenses/by-sa/4.0/. Copyright notice: none shown; used as: cited, not quoted.
- S2: Wikipedia contributors, Unified Power Format, Wikipedia, undated, https://en.wikipedia.org/wiki/Unified_Power_Format. Access: free, no login, read on 2026-12-28. Licence: CC BY-SA 4.0 https://creativecommons.org/licenses/by-sa/4.0/. Copyright notice: none shown; used as: cited, not quoted.

Quoted words belong to their authors and stay under the licence named for their source; this repository's LICENSE does not cover them.

## Claims

| # | Claim as on the page | Source | Where in the source | Verdict |
|---|---|---|---|---|
| 1 | Power gating shuts off current to blocks not in use, reducing leakage | S1 | Opening section. | holds |
| 2 | Isolation cells isolate the gated block from the powered one | S1 | Isolation cells. | holds |
| 3 | Retention registers hold data while the block is off | S1 | Retention registers. | holds |
| 4 | UPF is an IEEE standard for power intent, covering switches, isolation and retention | S2 | Opening and list of elements. | holds |
| 5 | Run output shown | this lesson | Own run of iso_tb.sv. | holds |
| 6 | The checks to make around power off and on | this lesson | Reasoned from S1 and S2; not given as a list by them. | holds |
| 7 | Check yourself Q1: An isolation cell: holds a block's output at a known value | S1 | Isolation cells. | holds |
| 8 | Check yourself Q2: A retention register: keeps chosen state while the block is off | S1 | Retention registers. | holds |
| 9 | Check yourself Q3: UPF describes: power intent | S2 | Opening section. | holds |
| 10 | Check yourself Q4: From Gate-level simulation: unknowns can be hidden by: RTL code such as if and else | this site | Recall of an earlier lesson. | holds |

Runs: knowledge-src/low-power-verification/iso_tb.sv, 2026-12-28, Icarus Verilog 14.0 devel: the output shown on the page.
Check pass: no independent pass. The writing session checked the claims against the source text as it wrote them.
Domain pass: not needed.
Browser check: see the course's entry in site/README.md.
Review by: none, textbook only.
