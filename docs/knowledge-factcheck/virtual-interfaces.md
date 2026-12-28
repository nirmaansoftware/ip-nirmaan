# Fact check: Interfaces and virtual interfaces (/knowledge/virtual-interfaces/)

Date: 2026-12-28. Written by the builder (agent).

Misconception: A virtual interface is a second, simulated copy of the wires.
Figures and code: original. Drawn from the concept; nothing traced or copied.

## Sources

- S1: Doulos, SystemVerilog interfaces tutorial, Doulos, undated, https://www.doulos.com/knowhow/systemverilog/systemverilog-tutorials/systemverilog-interfaces-tutorial/. Access: free, no login, read on 2026-12-28. Licence: not stated on the page. Copyright notice: none taken as a licence; company page; used as: cited, not quoted.
- S2: Accellera Systems Initiative, Universal Verification Methodology (UVM) 1.2 user's guide, Accellera, October 2015, https://www.accellera.org/images/downloads/standards/uvm/uvm_users_guide_1.2.pdf. Access: free, no login, read on 2026-12-28. Licence: Apache-2.0 (http://www.apache.org/licenses/). Copyright notice: Copyright 2011 to 2015 Accellera; used as: cited, not quoted.

Quoted words belong to their authors and stay under the licence named for their source; this repository's LICENSE does not cover them.

## Claims

| # | Claim as on the page | Source | Where in the source | Verdict |
|---|---|---|---|---|
| 1 | An interface is a named bundle that can be passed through a port and can hold tasks, processes and assertions | S1 | Opening section. | holds |
| 2 | UVM drivers declare a virtual interface to connect to the DUT | S2 | Creating the driver, step d. | holds |
| 3 | A UVM monitor collects bus information through a virtual interface | S2 | Monitor section. | holds |
| 4 | A virtual interface variable refers to the SystemVerilog interface instance, not to a copy | S2 | Section 7.3, UBus Top Module. | holds |
| 5 | The interface is passed to class components through the resource database | S2 | Section 7.3, UBus Top Module. | holds |
| 6 | A UVM driver gets its virtual interface from a shared resource | S2 | Creating the driver example, line 13. | holds |
| 7 | Run output shown | S1 | Own run of vif_tb.sv. | holds |
| 8 | Check yourself Q1: An interface is mainly: a named bundle of signals | S1 | Opening section. | holds |
| 9 | Check yourself Q2: A virtual interface is: a handle to a real interface | S2 | Driver: declare a virtual interface to connect to the DUT. | holds |
| 10 | Check yourself Q3: Which testbench part often holds one?: the driver | S2 | Creating the driver. | holds |
| 11 | Check yourself Q4: From Self-checking tests and reference models: what decides a pass?: a comparison with expected values | S2 | Section 4.9. | holds |

Runs: knowledge-src/virtual-interfaces/vif_tb.sv, 2026-12-28, Verilator 5.053 devel: lint with --lint-only -Wall --timing -Wno-DECLFILENAME -Wno-UNDRIVEN -Wno-UNUSEDSIGNAL clean (the last two because the tool does not see the accesses made through the class); verilator --binary --timing -j 1, run, output shown on the page without Verilator's report lines.
Check pass: independent checker (agent check), 2026-12-28. The writing session applied the findings; the changed text had no second independent pass.
Domain pass: not needed.
Browser check: see the course's entry in site/README.md.
Review by: none, textbook only.
