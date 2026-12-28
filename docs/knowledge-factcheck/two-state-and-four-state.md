# Fact check: 2-state and 4-state types (/knowledge/two-state-and-four-state/)

Date: 2026-12-28. Written by the builder (agent).

Misconception: bit is a shorter, faster way to write logic.
Figures and code: original. Drawn from the concept; nothing traced or copied.

## Sources

- S1: Doulos, SystemVerilog data types, Doulos, undated, https://www.doulos.com/knowhow/systemverilog/systemverilog-tutorials/systemverilog-data-types/. Access: free, no login, read on 2026-12-28. Licence: not stated on the page. Copyright notice: none taken as a licence; company page; used as: cited, not quoted.
- S2: Stuart Sutherland and Don Mills, Standard gotchas in Verilog and SystemVerilog, SNUG Boston, hosted by Sutherland HDL, 2006, https://sutherland-hdl.com/papers/2006-SNUG-Boston_standard_gotchas_paper.pdf. Access: free, no login, read on 2026-12-28. Licence: not stated in the paper. Copyright notice: authors' paper; used as: cited, not quoted.
- S3: Verilator authors, Verilator user's guide: Input languages, Verilator, undated, https://verilator.org/guide/latest/languages.html. Access: free, no login, read on 2026-12-28. Licence: LGPL-3.0 or Artistic-2.0, as the page footer states. Copyright notice: Copyright 2026 by Wilson Snyder; used as: cited, not quoted.

Quoted words belong to their authors and stay under the licence named for their source; this repository's LICENSE does not cover them.

## Claims

| # | Claim as on the page | Source | Where in the source | Verdict |
|---|---|---|---|---|
| 1 | Verilog variable types are four-state and SystemVerilog added two-state types bit, byte, shortint, int, longint | S1 | Integer and Real Types. | holds |
| 2 | 2-state variables start at 0, 4-state at X | S2 | Section 3.1. | holds |
| 3 | A 2-state reset can be missed at time zero | S2 | Section 3.1. | holds |
| 4 | 2-state types can stop design errors showing | S2 | Section 3.2 and following. | holds |
| 5 | Verilator is mostly a two-state simulator | S3 | Unknown States. | holds |
| 6 | Run output shown | S1 | Own run of types_tb.sv. | holds |
| 7 | Check yourself Q1: Which of these can hold X?: logic | S1 | Integer and Real Types. | holds |
| 8 | Check yourself Q2: An uninitialised bit variable starts at: 0 | S2 | Section 3.1. | holds |
| 9 | Check yourself Q3: X stored into a 2-state variable: becomes 0 | S2 | Section 3.3; own run of types_tb.sv. | holds |
| 10 | Check yourself Q4: From X and Z in simulation: what does Z mean?: nothing is driving | S2 | Section 3.3, a floating input is high-impedance. | holds |

Runs: knowledge-src/two-state-and-four-state/types_tb.sv, 2026-12-28: lint with verilator --lint-only -Wall --timing clean; run on Icarus Verilog 14.0 devel with iverilog -g2012 and vvp; output shown on the page without the finish line.
Check pass: independent checker (agent check), 2026-12-28. The writing session applied the findings; the changed text had no second independent pass.
Domain pass: not needed.
Browser check: see the course's entry in site/README.md.
Review by: none, textbook only.
