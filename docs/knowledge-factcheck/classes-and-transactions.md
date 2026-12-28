# Fact check: Classes and transaction objects (/knowledge/classes-and-transactions/)

Date: 2026-12-28. Written by the builder (agent).

Misconception: Assigning one object variable to another copies the object.
Figures and code: original. Drawn from the concept; nothing traced or copied.

## Sources

- S1: Doulos, SystemVerilog classes tutorial, Doulos, undated, https://www.doulos.com/knowhow/systemverilog/systemverilog-tutorials/systemverilog-classes-tutorial/. Access: free, no login, read on 2026-12-28. Licence: not stated on the page. Copyright notice: none taken as a licence; company page; used as: cited, not quoted.
- S2: Doulos, Testbench automation and constraints tutorial, Doulos, undated, https://www.doulos.com/knowhow/systemverilog/systemverilog-tutorials/testbench-automation-and-constraints-tutorial/. Access: free, no login, read on 2026-12-28. Licence: not stated on the page. Copyright notice: none taken as a licence; company page; used as: cited, not quoted.
- S3: Doulos, SystemVerilog data types, Doulos, undated, https://www.doulos.com/knowhow/systemverilog/systemverilog-tutorials/systemverilog-data-types/. Access: free, no login, read on 2026-12-28. Licence: not stated on the page. Copyright notice: none taken as a licence; company page; used as: cited, not quoted.

Quoted words belong to their authors and stay under the licence named for their source; this repository's LICENSE does not cover them.

## Claims

| # | Claim as on the page | Source | Where in the source | Verdict |
|---|---|---|---|---|
| 1 | A class is a user-defined type with properties and methods | S1 | Opening section. | holds |
| 2 | new creates an object and a variable holds its handle | S1 | Class Declaration. | holds |
| 3 | Members are public by default; local and protected | S1 | Data Hiding; Extending Classes. | holds |
| 4 | Classes represent transactions moving through the testbench and design | S2 | Using classes to represent data structures. | holds |
| 5 | Run output shown | S1 | Own run of txn_tb.sv. | holds |
| 6 | Check yourself Q1: After b = a, where a and b are class variables, there are: one object and two handles | S1 | Class Declaration. | holds |
| 7 | Check yourself Q2: A transaction object usually describes: one operation and its fields | S2 | Using classes to represent data structures. | holds |
| 8 | Check yourself Q3: A local member can be used: only inside its class | S1 | Data Hiding; Extending Classes. | holds |
| 9 | Check yourself Q4: From 2-state and 4-state types: which type keeps X?: logic | S3 | Integer and Real Types. | holds |

Runs: knowledge-src/classes-and-transactions/txn_tb.sv, 2026-12-28, Verilator 5.053 devel: lint with --lint-only -Wall --timing clean; verilator --binary --timing -j 1, run, output shown on the page without Verilator's report lines.
Check pass: no independent pass. The writing session checked the claims against the source text as it wrote them.
Domain pass: not needed.
Browser check: see the course's entry in site/README.md.
Review by: none, textbook only.
