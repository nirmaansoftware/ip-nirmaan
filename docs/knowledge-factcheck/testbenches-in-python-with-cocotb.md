# Fact check: Testbenches in Python with cocotb (/knowledge/testbenches-in-python-with-cocotb/)

Date: 2026-12-28. Written by the builder (agent).

Misconception: cocotb is a simulator written in Python.
Figures and code: original. Drawn from the concept; nothing traced or copied.

## Sources

- S1: cocotb contributors, cocotb documentation: Writing testbenches, cocotb, undated, https://docs.cocotb.org/en/stable/writing_testbenches.html. Access: free, no login, read on 2026-12-28. Licence: not stated on the page. Copyright notice: cocotb contributors; used as: cited, not quoted.
- S2: cocotb contributors, cocotb documentation: First steps, cocotb, undated, https://docs.cocotb.org/en/stable/first_steps.html. Access: free, no login, read on 2026-12-28. Licence: not stated on the page. Copyright notice: cocotb contributors; used as: cited, not quoted.

Quoted words belong to their authors and stay under the licence named for their source; this repository's LICENSE does not cover them.

## Claims

| # | Claim as on the page | Source | Where in the source | Verdict |
|---|---|---|---|---|
| 1 | Tests are coroutines marked with @cocotb.test | S1 | Identifying tests. | holds |
| 2 | start_soon runs a coroutine concurrently; await blocks until it completes | S1 | Concurrent and sequential execution. | holds |
| 3 | Values are read through .value | S1 | Reading values from signals. | holds |
| 4 | The logger is preferred over print | S1 | Logging. | holds |
| 5 | Tests run against a simulator such as Icarus, with others supported | S2 | Prerequisites. | holds |
| 6 | Run output shown | S2 | Own run. | holds |
| 7 | Check yourself Q1: In cocotb, the Verilog is run by: a Verilog simulator | S2 | Prerequisites; Building your design. | holds |
| 8 | Check yourself Q2: await on a clock edge: pauses the test until that edge | S1 | Concurrent and sequential execution. | holds |
| 9 | Check yourself Q3: To read a signal you use: .value | S1 | Reading values from signals. | holds |
| 10 | Check yourself Q4: From Processes: fork, join and mailboxes: which cocotb call is closest to join_none?: start_soon | S1 | Concurrent and sequential execution. | holds |

Runs: knowledge-src/testbenches-in-python-with-cocotb/test_counter.py with counter.sv and run.py, 2026-12-28: cocotb 2.1.0 on Icarus Verilog 14.0 devel, python run.py; the page shows the test name, its message and the totals taken from the log, without times. counter.sv lint with verilator --lint-only -Wall clean.
Check pass: independent checker (agent check), 2026-12-28. The writing session applied the findings; the changed text had no second independent pass.
Domain pass: not needed.
Browser check: see the course's entry in site/README.md.
Review by: none, textbook only.
