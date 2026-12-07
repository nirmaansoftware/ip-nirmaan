# Blueprint: Writing hardware in Verilog and SystemVerilog

Course slug: `verilog-and-systemverilog`. Track: Chip design (heading
Designing). Level: For students. Planned lessons: 10. Release: Wave 2 (council
record 2026-12-07, C23). Owner seat for gate G3: design-architect.
Written 2026-12-07 by the blueprint writer (agent) from the council record's
curriculum map and the design, course, teaching, verification and tooling
seats' positions. Read by the owner seat (design-architect, agent check) on
2026-12-07; its required changes are applied.

Code on these pages is the synthesizable SystemVerilog subset (`logic`,
`assign`, `always_comb`, `always_ff`); the Verilog-2001 form appears only where
a lesson needs it (rtl-08). Every snippet is a committed file in
`knowledge-src/<slug>/`, byte-identical to the page, one module per file named
after the module, linted with `verilator --lint-only -Wall` and simulated with
`iverilog -g2012` at CI's versions (C17). Builder rules:

- Benches use `initial clk = 1'b0;` (`logic clk = 0;` gives PROCASSINIT), are
  linted with `--timing`, and every file in a run carries
  `` `timescale 1ns/1ns `` (the `wave` drawer labels times in the VCD's unit).
- Every snippet shown as correct, benches included, lints clean.
- A snippet that only warns is labelled "Wrong on purpose: lint reports
  <NAME>" and linted with `-Wall -Wno-fatal -j 1` (exit 0); its expected
  warning names go in the fact-check "Runs" row, and a test reads them from
  the run's log. A snippet that is an error is the folder's last step, at most
  one per lesson.

"Scratch check" marks a value the writer ran (Icarus 13.0, Verilator 5.052,
Yosys 0.69); it is not a record: page values come from each lesson's own run.

## Course outcomes

Catalog `outcomes` string (follows "You will be able to "): "trace the
hardware that a few lines of RTL describe, trace how module instances connect
into a design, predict when code makes a latch or loses bits, choose blocking or
nonblocking assignments and a reset style, and trace a first testbench's
waveform and explain a lint report."

## Who it is for, and before this

For students who have finished Digital logic and Clocks, flip-flops and
timing, or know the same ground. No programming language is needed.

Before this: dl-02, dl-06, dl-07, cft-02, cft-04 and cft-08 (not live yet;
links appear as they go live).

## Suggested order and prerequisite graph

The suggested order is rtl-01 to rtl-10. Every edge points to an earlier
lesson; the cross-course edges point to Digital logic and Clocks, flip-flops
and timing, which come earlier in the suggested route:

```
rtl-01 RTL is hardware, not a program           <- dl-06, cft-08
rtl-02 Modules, ports and hierarchy             <- rtl-01, dl-07
rtl-03 Combinational logic and the accidental latch <- rtl-02, dl-06, cft-02
rtl-04 Sequential logic: blocking and nonblocking   <- rtl-03, cft-08
rtl-05 Resets                                   <- rtl-04, cft-08
rtl-06 Widths, signedness and X                 <- dl-02, dl-07, rtl-03, rtl-05
rtl-07 Parameters and generate                  <- rtl-02, rtl-06
rtl-08 What synthesis ignores                   <- rtl-03, rtl-05
rtl-09 Seeing your design: a first testbench and waveform <- cft-04, rtl-05, rtl-08
rtl-10 Lint and coding style                    <- rtl-02, rtl-03, rtl-04, rtl-06, rtl-08
```

rtl-01 to rtl-05 are the spine, rtl-06 to rtl-08 the traps, rtl-09 and rtl-10
the tools used next. Warm-ups retrieve from a prerequisite. "Two lessons back"
is counted on the suggested route restricted to this course and the courses its
"Before this" line names (Digital logic, then Clocks, flip-flops and timing). So
rtl-01 retrieves cft-08 and rtl-02 retrieves cft-09, even though tracks.toml
puts the Chip IP courses in between.

## Total time

About 13 minutes per lesson (130 in all) plus 15 for the whole-course check;
pages show the computed "About N minutes".

## Whole-course check (course page, 10 questions)

Numbers are new; none repeats a lesson's example or question.

1. (rtl-01) `assign p = q & r;` before `assign q = s | t;`: what is built, and
   p for s = 0, t = 1, r = 1? Answer: an OR feeding an AND, in any order;
   p = 1.
2. (rtl-02) Three `add4` and one `add8` (two `add4`), four `full_adder` per
   `add4`: how many full adders? Answer: 12 + 8 = 20.
3. (rtl-03) `case (k)` in `always_comb` has only `2'b00: m = x;` and
   `2'b01: m = y;`. Latch? Answer: yes, m holds for k = 10 and 11; fix with
   `m = 1'b0;` first.
4. (rtl-04) `a <= c; b <= a; c <= b;` with a, b, c = 1, 2, 3: after one edge,
   and with `=`? Answer: 3, 1, 2 (a rotation); with `=`, 3, 3, 3.
5. (rtl-05) Edges at 5, 15, 25, 35 ns; rst_n low from 31 to 34 ns. Asynchronous
   counter at 33 ns? Does a synchronous one clear? Answer: 0 from 31 ns; no,
   rst_n is never low at an edge.
6. (rtl-06) 6-bit 50 + 30? Signed 4-bit 1100 widened to 8 bits? Answer:
   80 - 64 = 16; 1111 1100, still -4.
7. (rtl-10) A module lints clean under `-Wall`. What has lint shown about its
   function? Answer: nothing; lint never checks function.
8. (rtl-07) `$clog2(33)`? Full adders in `addn` with N = 10? Answer: 6
   (32 < 33 <= 64); 10.
9. (rtl-08) Which become hardware in an ASIC flow: `#4`, `$display`,
   `initial q = 1'b1;`, `always_ff @(posedge clk) q <= d;`? Answer: only the
   flip-flop.
10. (rtl-09) 1 ns steps, clk from 0, `always #10 clk = ~clk;`: period,
    frequency and first rising edge? Answer: 20 ns, 50 MHz; 10 ns.

## Coverage check against the GATE syllabus (planning only, never on pages)

GATE 2026 EC Section 5 and EE Section 9 (G1, G2), read 2026-12-07. Neither
names an HDL; rows are topics restated in RTL (C29).

| Syllabus topic | Covered by |
|---|---|
| EC: number representations: binary, integer | rtl-06 |
| EC: arithmetic circuits | rtl-02, rtl-07 |
| EC: multiplexers, decoders | rtl-01, rtl-03 |
| EC: latches and flip-flops | rtl-03, rtl-04 |
| EC: counters, shift registers | rtl-04, rtl-05, rtl-09 |
| EC: finite state machines | next course, State machines in RTL |
| EE: combinatorial and sequential logic circuits | rtl-01 to rtl-05 |
| Hardware description languages | not in either syllabus |

## Sources

All opened on 2026-12-07 with WebFetch or curl, free, no login (the Access
column says how); PDFs read with `pdftotext`. Licences as stated on the page or repository. Cited, never
copied: no text, figure, code, example or question is reused, and no worked
example uses a source's numbers or circuits.

| Id | Source | Access | Licence |
|---|---|---|---|
| T3 | MIT OpenCourseWare 6.111 (Spring 2006), L3 "Introduction to Verilog: combinational logic", https://ocw.mit.edu/courses/6-111-introductory-digital-systems-laboratory-spring-2006/c980dc163d6d7e9739a76e002c6ce861_l3_combi_veri.pdf | pdftotext | CC BY-NC-SA 4.0 |
| T5 | Same course, L5 "Simple sequential circuits and Verilog", https://ocw.mit.edu/courses/6-111-introductory-digital-systems-laboratory-spring-2006/09793dcc124f0226e93eb01591762630_l5_seql_verilog.pdf | pdftotext | CC BY-NC-SA 4.0 |
| C3 | Cornell ECE 4750, "Tutorial 3: Verilog Hardware Description Language", rev. 2022-09-05, https://www.csl.cornell.edu/courses/ece5745/handouts/ece4750-tut3-verilog.pdf | pdftotext | not stated |
| CR | Cornell ECE 5745, "Verilog Usage Rules", rev. 2021-03-04, https://www.csl.cornell.edu/courses/ece5745/handouts/ece5745-verilog-rules.pdf | pdftotext | not stated |
| LR | lowRISC, "Verilog Coding Style Guide", https://github.com/lowRISC/style-guides/blob/master/VerilogCodingStyle.md | raw markdown | CC BY 4.0 |
| RU | Ryan Robucci, UMBC, L02 "Verilog Events, Timing, and Testbenches" (2024-09-10), https://eclipse.umbc.edu/robucci/cmpeRSD/Lectures/Lecture02__Events_Timing_and_Testbenches/L02__Events_Timing_and_Testbenches.html | web page | not stated |
| VW | Verilator manual, "Warnings", https://verilator.org/guide/latest/warnings.html | web page; the fact-check file names CI's version | LGPL-3.0 or Artistic-2.0; code in the manual CC0 |
| VA | Verilator manual, "verilator Arguments" (`--lint-only`, `-Wall`), https://verilator.org/guide/latest/exe_verilator.html | web page | as VW |
| SM | Sutherland and Mills, "Synthesizing SystemVerilog", SNUG Silicon Valley 2013, 9.6 (`$clog2`), https://sutherland-hdl.com/papers/2013-SNUG-SV_Synthesizable-SystemVerilog_paper.pdf | curl, pdftotext; language semantics only | not stated |
| IG | Icarus Verilog documentation, "Getting Started", https://steveicarus.github.io/iverilog/usage/getting_started.html | web page | not stated on the page; Icarus is GPL-2.0 |
| IW | Same, "Viewing Waveforms" (`$dumpfile`, `$dumpvars`, VCD), https://steveicarus.github.io/iverilog/usage/waveform_viewer.html | web page | as IG |
| YV | Yosys documentation, "Notes on Verilog support in Yosys", https://yosyshq.readthedocs.io/projects/yosys/en/latest/using_yosys/verilog.html | web page | not stated on the page; Yosys is ISC |
| WB-L | Wikibooks, Digital Circuits, "Latches" (power-up state), https://en.wikibooks.org/wiki/Digital_Circuits/Latches | web page | CC BY-SA 4.0 |
| G1 | GATE 2026 EC syllabus, https://gate2026.iitg.ac.in/doc/GATE2026_Syllabus/EC_2026_Syllabus.pdf | pdftotext | coverage check only |
| G2 | GATE 2026 EE syllabus, https://gate2026.iitg.ac.in/doc/GATE2026_Syllabus/EE_2026_Syllabus.pdf | pdftotext | coverage check only |

Not cited: NPTEL "Hardware Modeling Using Verilog",
https://nptel.ac.in/courses/106105165 (loads by script, unreadable); IEEE 1800
via IEEE GET (not tried, C18); the Cummings papers (C18; LR's third-party
copies not opened); Wikipedia "Verilog" (background only).

## Lesson rows

### rtl-01: RTL is hardware, not a program

- **Slug:** `rtl-is-hardware`
- **Tagline:** Every line describes a piece of circuit, and all the pieces work at once.
- **Level:** S. **Prerequisites:** dl-06, cft-08.
- **Objectives:**
  - O1 Trace two `assign` lines and one `always_ff` to the gate, multiplexer and flip-flop they describe.
  - O2 Predict that reordering continuous assignments changes neither the circuit nor its outputs.
  - O3 Explain the difference between simulation (running a model of the description) and synthesis (turning it into a netlist).
- **Misconception:** "RTL runs line by line, like a C program." Fix: each
  `assign` and each `always` block is its own piece of hardware, working all
  the time and in parallel; the order of `assign` lines does not matter (T3).
- **Warm-up:** none (lesson 1).
- **Central picture:** `assign s = a ^ b;`, `assign y = sel ? s : c;` and
  `always_ff @(posedge clk) q <= y;` beside an XOR, a 2-to-1 multiplexer and a
  flip-flop; the stepper lights each line with its part. Predict: "swap the
  first two lines: does the circuit change?" (no).
- **Drawn by:** needs drawer: circuit, plus symbols `mux2` and `dff`.
- **Kit:** `stepper`, `quiz`.
- **Stops:**
  1. A hardware description language describes a circuit, not steps.
  2. Register-transfer level: registers and the logic between them
     (`always_ff @(posedge clk)` describes flip-flops; rtl-04 explains `<=`).
  3. One `assign`, one piece of logic.
  4. Order does not matter: everything works at once.
  5. One description, two uses: simulation and synthesis.
- **Worked example:** a = 1, b = 1, c = 0, sel = 1: s = 0, y = 0, and q
  becomes 0 at the next rising edge. a falls to 0: s = 1 and y = 1 at once; q
  becomes 1 only at the next edge. Reordered lines give the same values.
- **Try it:** step the three stored orders of the lines; circuit and q values
  stay the same.
- **Check yourself:**
  1. (O1) What does `assign z = a & b;` build? Answer: one AND gate; z follows a and b at all times.
  2. (O2, misconception) `assign y = x | c;` comes before `assign x = a & b;`. Is x used too early? Answer: no; both work at once, y = (a & b) | c.
  3. (O1) In `always_ff @(posedge clk) q <= d;`, when does q change? Answer: only at a rising edge: a D flip-flop.
  4. (O3) Which step turns RTL into a netlist? Answer: synthesis.
  5. (two lessons back: cft-08) A 3-bit counter at 101 sees four edges. Value? Answer: 110, 111, 000, then 001.
- **Terms:** hardware description language, register-transfer level (RTL), continuous assignment, simulation, synthesis, netlist.
- **Recorded run:** no waveform. A bench runs the worked example in both line orders (Icarus); the stepper's stored values come from it.
- **Simplified model:** "Simplified model: the circuit drawn is what the lines describe, before synthesis optimises it; no delays."
- **Go deeper:** synthesis may restructure logic and keep its behaviour (T3).
- **Sources:** T3 (netlist; parallel statements; `assign`), C3 (RTL modelling), CR (a language first built for simulators).
- **Passes:** check pass with the design trap list. No domain pass.

### rtl-02: Modules, ports and hierarchy

- **Slug:** `modules-and-ports`
- **Tagline:** Describe a block once, then wire copies of it together.
- **Level:** S. **Prerequisites:** rtl-01, dl-07.
- **Objectives:**
  - O1 Trace a 4-bit adder built from four `full_adder` instances connected by name, bit by bit.
  - O2 Predict what a misspelled net name does with and without `` `default_nettype none ``.
  - O3 Compute how many instances of each module a hierarchy holds.
- **Misconception:** "Placing a module is like calling a function: one full
  adder is used four times, one after another." Fix: each instance is its own
  copy of the hardware; four instances are four full adders, all present at
  once (T3, C3).
- **Warm-up:** none (lesson 2).
- **Central picture:** `add4` as a box holding `fa0` to `fa3`, instances of
  `full_adder`, carries drawn between them, a hierarchy tree beside it.
  Predict: "how many full adder circuits does this hardware hold?" (4).
- **Drawn by:** needs drawer: circuit, plus symbol `block` (a labelled box
  with named pins); the hierarchy tree is an HTML list, no drawer; `bits` for
  operands and sum.
- **Kit:** `stepper`, `bits`, `quiz`.
- **Stops:**
  1. A module: a box with ports.
  2. Port directions and widths.
  3. Instances: placing copies.
  4. Connecting by name.
  5. Hierarchy and the top-level module.
  6. The silent typo: implicit nets and `` `default_nettype none ``. The sum
     shows x, the simulator's mark for a value it cannot know: here, a net that
     nothing drives.
- **Worked example:** `full_adder` is written as the gate equations of dl-07
  (`s = a ^ b ^ cin`, `cout = (a & b) | (cin & (a ^ b))`). a = 0110 (6),
  b = 0111 (7). fa0: 0 + 1 = 1, carry 0.
  fa1: 1 + 1 = 0, carry 1. fa2: 1 + 1 + 1 = 1, carry 1. fa3: 0 + 0 + 1 = 1.
  Sum 1101 (13). With fa2's carry input mistyped `cc2`, a new undriven 1-bit
  net appears and the sum reads 1x01 (scratch check). With
  `` `default_nettype none `` the typo is an error naming `cc2`.
- **Try it:** step a = 0011, b = 0101 through the stages, wired correctly
  (1000) and with the typo (xx00, carry 0).
- **Check yourself:**
  1. (O1) a = 0011, b = 0101: sum and carry out? Answer: 1000, 0.
  2. (O3, misconception) `add4` holds four `full_adder` instances. How many full adders, and do they take turns? Answer: four, all present at once.
  3. (O3) A top module holds two `add8`, each of two `add4`. How many `full_adder` instances? Answer: 16.
  4. (O2) A connection names `carry1` but the wire is `carry_1`. What happens? Answer: a new unconnected net `carry1`, no error; with `` `default_nettype none ``, an error.
  5. (two lessons back: cft-09) How many flip-flops does a 6-state machine need in binary encoding? Answer: 3.
- **Terms:** module, port, instance, hierarchy, top-level module, net, implicit net, X (unknown value).
- **Recorded run:** values only: `add4` correct and with the typo (Icarus); Verilator `-Wall -Wno-fatal` on the typo (scratch check: IMPLICIT, UNDRIVEN, UNUSEDSIGNAL); last, the `` `default_nettype none `` error.
- **Simplified model:** "Simplified model: no delays; the carry is shown settled."
- **Go deeper:** `wire` against `logic` (CR); hierarchical references avoided (LR).
- **Sources:** T3 (modules, ports), C3 (composition; named ports), LR (declare all signals), VW (IMPLICIT).
- **Passes:** check pass. No domain pass.

### rtl-03: Combinational logic and the accidental latch

- **Slug:** `accidental-latch`
- **Tagline:** Forget one branch, and the tool builds memory you never asked for.
- **Level:** S. **Prerequisites:** rtl-02, dl-06, cft-02.
- **Objectives:**
  - O1 Trace an `always_comb` block with `case` to its output for each input.
  - O2 Predict whether a combinational block infers a latch: a signal not assigned on every path keeps its old value.
  - O3 Explain two fixes: a default assignment first, or an assignment on every path.
- **Misconception:** "A missing `else` or `case` item means 'do nothing',
  which is harmless." Fix: keeping the old value is memory: the code describes a
  latch (cft-02), level-sensitive and almost never wanted. A simulator holds the
  old value, lint reports LATCH, and synthesis either builds a latch or, because
  the block says `always_comb`, may stop with an error (T3, VW).
- **Warm-up:** from cft-02: "While a D latch's enable is low, D changes. What
  does Q do?" (holds).
- **Central picture:** a waveform (`wave`) of op, a, b and y for a tiny logic
  unit: `case (op)` with `2'b00: y = a & b;`, `2'b01: y = a | b;`,
  `2'b10: y = a ^ b;` and no item for 11, beside the fixed version's y.
  Predict: "op becomes 11 at 30 ns, a falls at 40 ns (b is already 0): predict y at 45 ns"
  (still 1).
- **Drawn by:** `wave`. A latch drawing can follow the `circuit` drawer; the
  lesson does not wait for it.
- **Kit:** `wave`, `quiz`.
- **Stops:**
  1. `assign` and `always_comb`.
  2. `if` and `case` inside `always_comb`.
  3. Every path must assign every output.
  4. What a missing path describes: a latch.
  5. Fix one: a default assignment first.
  6. Fix two: an `else` and a `default` everywhere.
- **Worked example (the recorded stimulus):** 0 ns op = 00, a = b = 1: y = 1.
  10 ns op = 01, a = b = 0: y = 0. 20 ns op = 10, a = 1, b = 0: y = 1. 30 ns
  op = 11: y holds 1. 40 ns a = b = 0: still 1. 50 ns op = 00, a = 0, b = 1:
  y = 0. The fixed version (`y = 1'b0;` first and a `default: ;` item, lint
  clean) gives 0 from 30 to 50 ns.
- **Try it:** switch between the two runs and move the cursor from 30 to 50 ns.
- **Check yourself:**
  1. (O2, misconception) In the unfixed unit, op = 11 and a, b change. What does y do? Answer: holds its last value: a latch.
  2. (O1) op = 01, a = 1, b = 0: y? Answer: 1.
  3. (O2) What does `always_comb if (en) q = d;` describe? Answer: a D latch enabled by en; lint warns, and some tools refuse it inside `always_comb`.
  4. (O3) Give a one-line fix for the tiny unit. Answer: `y = 1'b0;` as the block's first line; it removes the latch. Lint still asks for a `default` item (stop 6).
  5. (two lessons back: rtl-01) Does swapping two `assign` lines change the circuit? Answer: no.
- **Terms:** procedural block, `always_comb` block, inferred latch, default assignment.
- **Recorded run:** both versions (Icarus); Verilator `-Wall -Wno-fatal` on the unfixed one (LATCH, CASEINCOMPLETE), the fixed one clean.
- **Simplified model:** "Simplified model: zero delay; the latch is shown by what it holds, not by its timing."
- **Go deeper:** `always_latch` for a latch on purpose (VW, YV); X as a default (T3 uses it; LR forbids it for simulation-synthesis mismatches; the main body uses 0); priority from `else if` chains (T3).
- **Sources:** T3 (incomplete specification infers latches; defaults), VW (LATCH, CASEINCOMPLETE), CR (`always_comb`), LR (latches discouraged).
- **Passes:** check pass with the design trap list. No domain pass.

### rtl-04: Sequential logic: blocking and nonblocking

- **Slug:** `blocking-and-nonblocking`
- **Tagline:** Why every register in an `always_ff` block uses `<=`.
- **Level:** S. **Prerequisites:** rtl-03, cft-08.
- **Objectives:**
  - O1 Trace a shift register written with nonblocking assignments through several edges.
  - O2 Predict what the same lines do with blocking assignments (a stage disappears; a swap fails).
  - O3 Explain the rule (`<=` in `always_ff`, `=` in `always_comb`, never mixed) and why `<=` matches flip-flops that all copy at one edge.
- **Misconception:** "Inside `always_ff` the lines happen one after another, so
  `q2 <= q1` gets the q1 just written." Fix: with `<=`, every right-hand side is
  read with the values from before the edge, then all update together, as
  flip-flops do (cft-08); with `=`, a later line reads the new value. The page
  never says "blocking happens immediately in hardware".
- **Warm-up:** from cft-08: "A 3-stage shift register at 000 gets a 1 at one
  edge. Which stages hold the 1 after it?" (only the first).
- **Central picture:** a waveform (`wave`) of clk, d, q1 and q2
  (`q1 <= d; q2 <= q1;`) and q1b, q2b (the same with `=`). Predict: "d rises at
  12 ns. After the edge at 15 ns, what are q2 and q2b?" (0 and 1).
- **Drawn by:** `wave`.
- **Kit:** `wave`, `stepper`, `quiz`.
- **Stops:**
  1. `always_ff` and its sensitivity list.
  2. Nonblocking: read everything, then update together.
  3. A two-stage shift register, edge by edge.
  4. The same lines with `=`: a stage vanishes.
  5. Swapping two registers.
  6. The rule, never mixed.
- **Worked example (the recorded stimulus):** rising edges at 5, 15, 25, 35 ns;
  d = 1 from 12 to 22 ns. Nonblocking: 15 ns q1 = 1, q2 = 0; 25 ns q1 = 0,
  q2 = 1; 35 ns both 0. Blocking: q1b and q2b both 1 at 15 ns, both 0 at
  25 ns. Swap a = 3, b = 5: `<=` gives 5 and 3; `=` gives 5 and 5.
- **Try it:** the stepper splits each edge into "read" and "update" for both
  versions.
- **Check yourself:**
  1. (O1) A 3-stage `<=` chain at 000 gets d = 1 for one edge, then 0. Values (q1 q2 q3) after three edges? Answer: 100, 010, 001.
  2. (O2, misconception) The same chain with `=`: value after the first edge? Answer: 111.
  3. (O1) `a <= b; b <= a;` with a = 2, b = 9: after one edge? Answer: a = 9, b = 2.
  4. (O3) Which assignment belongs in `always_comb` and which in `always_ff`? Answer: `=` and `<=`.
  5. (two lessons back: rtl-02) An `add8` of two `add4` (four full adders each) holds how many full adders? Answer: 8.
- **Terms:** `always_ff` block, sensitivity list, blocking assignment, nonblocking assignment.
- **Recorded run:** shift and swap, both versions (Icarus); Verilator `-Wall -Wno-fatal` on the blocking one (BLKSEQ); Yosys `stat` of both (scratch check: 1 flip-flop for `=`, 2 for `<=`).
- **Simplified model:** "Simplified model: values change exactly at the edge; a real flip-flop changes a clock-to-q delay later (cft-03)."
- **Go deeper:** how a simulator orders the two kinds of assignment in one time step, and what goes wrong when two blocks race: Testbenches from zero (tb-01, tb-04); COMBDLY (VW).
- **Sources:** T5 (blocking and nonblocking; the guideline), CR (where each is allowed), LR (never mix), VW (BLKSEQ).
- **Passes:** check pass with the design trap list (no "immediately in hardware"). No domain pass.

### rtl-05: Resets

- **Slug:** `resets`
- **Tagline:** Giving every register a known first value, with or without the clock.
- **Level:** S. **Prerequisites:** rtl-04, cft-08.
- **Objectives:**
  - O1 Trace a synchronous-reset and an asynchronous-reset counter through one waveform and predict when each clears.
  - O2 Explain why an asynchronous reset is in the sensitivity list and a synchronous one is not.
  - O3 Predict what a register without a reset holds before it is first loaded (unknown, not 0).
- **Misconception:** "Registers start at 0 at power-up, so a reset only
  restarts the chip." Fix: a storage element powers up in a state nobody can
  predict (WB-L), a four-state simulator such as Icarus shows it as X; a
  simulator that keeps only 0 and 1 picks a value (Testbenches from zero, tb-07);
  only a reset gives a known value (CR).
- **Warm-up:** from rtl-04: "Which assignment does a register use in
  `always_ff`?" (`<=`).
- **Central picture:** a waveform (`wave`) of clk, rst_n and three 4-bit
  counters: synchronous reset, asynchronous reset, none (unknown throughout).
  Predict: "rst_n falls at 48 ns, between edges at 45 and 55 ns: when does each
  clear?" (synchronous at 55 ns, asynchronous at 48 ns, no reset never).
- **Drawn by:** `wave`.
- **Kit:** `wave`, `quiz`.
- **Stops:**
  1. Power-up: a flip-flop's first value is unknown.
  2. Reset, and active-low names (`rst_n`).
  3. Synchronous reset: seen only at the clock edge.
  4. Asynchronous reset: acts at once, so it is in the sensitivity list.
  5. No reset: unknown until loaded.
  6. A project picks a style (CR synchronous only; LR asynchronous active-low). This course's snippets use asynchronous active-low `rst_n` from here on: its choice, not a rule.
- **Worked example (the recorded stimulus):** edges at 5, 15, 25 ns and on;
  rst_n falls at 2 ns, rises at 12 ns. Asynchronous: 0 from 2 ns. Synchronous:
  unknown until 5 ns, then 0. Both count 1 to 4 at 15 to 45 ns. rst_n low from
  48 to 62 ns: asynchronous 0 at 48 ns, synchronous 0 at 55 ns, both 1 at 65 ns.
  The third counter stays unknown: unknown plus 1 is unknown.
- **Try it:** move the cursor around 48 and 55 ns and compare the counters.
- **Check yourself:**
  1. (O1) A synchronous-reset counter at 7; rst_n falls 2 ns after an edge and stays low past the next. When does it clear? Answer: at the next rising edge.
  2. (O1) With an asynchronous reset? Answer: at once, when rst_n falls.
  3. (O2) Why must `negedge rst_n` be in the asynchronous block's list? Answer: the block wakes only on listed edges; without it reset acts only at clock edges: a synchronous reset (T5).
  4. (O3, misconception) A 4-bit counter has no reset. What does an Icarus run show after three edges? Answer: X (unknown); a chip holds some value nobody can predict.
  5. (two lessons back: rtl-03) `always_comb` assigns z only inside `if (go)`. One fix? Answer: `z = 1'b0;` first, or an `else` that assigns z.
- **Terms:** reset, synchronous reset, asynchronous reset, active-low, reset value.
- **Recorded run:** two benches, same stimulus, Icarus: A synchronous and no-reset, B asynchronous (one net driving both kinds gives SYNCASYNCNET under `-Wall`, scratch check).
- **Simplified model:** "Simplified model: zero delay; the reset acts the instant it changes."
- **Go deeper:** releasing a reset safely: Clock domain crossing, "Reset crossings and the reset synchronizer". A reset made by logic can glitch (cft-05).
- **Sources:** T5 (synchronous and asynchronous clear), CR (initial state by reset), LR (`rst_n`), WB-L (power-up state). The X claim rests on the recorded Icarus run.
- **Passes:** check pass with the design trap list. No domain pass.

### rtl-06: Widths, signedness and X

- **Slug:** `widths-signedness-and-x`
- **Tagline:** Bits that fall off the top, numbers that lose their sign, and values nobody knows.
- **Level:** S. **Prerequisites:** dl-02, dl-07, rtl-03, rtl-05.
- **Objectives:**
  - O1 Compute the value stored when a result is wider than its destination (truncation) or a narrow value is widened (zero or sign extension).
  - O2 Predict when an expression is unsigned: one unsigned operand makes it all unsigned.
  - O3 Trace how an unknown spreads through AND, OR and +, and explain how `if` hides it (X-optimism).
- **Misconception:** "If a result does not fit, the tool stops with an error."
  Fix: the top bits are dropped without a word: 200 + 100 in 8 bits stores 44
  (C3, LR). Lint warns only when the widths differ (a 9-bit value into 8 bits,
  WIDTHTRUNC, VW). An 8-bit sum of two 8-bit values overflows with no warning
  at all.
- **Warm-up:** from dl-02: "What range does 4-bit two's complement cover?" (-8
  to 7).
- **Central picture:** `bits` rows: a = 200, b = 100, the 9-bit sum
  1 0010 1100 (300), the 8-bit result 0010 1100 (44) with the top bit struck.
  Predict: "the sum is 8 bits: predict its value" (44). A second picture: a
  waveform of an unknown r through `r & 1'b0`, `r & 1'b1`, `r | 1'b1` and
  `if (r)`.
- **Drawn by:** `bits` and `wave`.
- **Kit:** `bits`, `wave`, `quiz`.
- **Stops:**
  1. Every signal has a width; sized literals (`8'd200`).
  2. Too wide: truncation keeps the low bits.
  3. Too narrow: zero extension, or sign extension for signed values.
  4. One unsigned operand makes the expression unsigned.
  5. Four values: 0, 1, X and Z.
  6. X in logic, and X-optimism in `if`.
- **Worked example:** 300 = 256 + 44, so 8 bits hold 44. Signed a = -3
  (1111 1101) plus a 1-bit unsigned inc = 1, into 16 bits: a is read unsigned,
  253 + 1 = 254 (0x00FE), not -2; with inc made signed (a 0 in front) the sum
  is 0xFFFE = -2. With r unknown: `r & 0` = 0, `r & 1` = X, `r | 1` = 1,
  r + 1 = X, and `if (r) y = 1; else y = 0;` gives y = 0.
- **Try it:** step b through 20, 56 and 100: the 8-bit sum shows 220, 0 and 44.
- **Check yourself:**
  1. (O1, misconception) The 8-bit sum of 180 + 90? Answer: 14, with no error.
  2. (O1) Widen the signed 4-bit 1010 to 8 bits, then the unsigned 4-bit 1010. Answer: 1111 1010 (-6); 0000 1010 (10).
  3. (O2) In `a + b`, a is signed and b unsigned. How is a read? Answer: as unsigned.
  4. (O3) r is X. `r & 1'b0` and `r | 1'b0`? Answer: 0 and X.
  5. (O3) With r = X, `if (r) y = 1; else y = 0;` gives what, and why is it a risk? Answer: y = 0; the unknown is hidden, while the hardware could hold r = 1.
  6. (two lessons back: rtl-04) `a <= b; b <= a;` with a = 4, b = 1: after one edge? Answer: a = 1, b = 4.
- **Terms:** bit width, sized literal, truncation, zero extension, sign extension, four-state value, Z (high impedance), X propagation, X-optimism.
- **Recorded run:** one bench prints every value above and records the X waveform (Icarus). Scratch check: a signed source is sign-extended even into an unsigned destination (question 2).
- **Simplified model:** "Simplified model: X means the simulator does not know the value; in the real circuit the wire has some voltage that the simulator does not track."
- **Go deeper:** the page declares `signed`; CR limits `$signed` to compares and shifts, LR uses signed types; why lint prefers `casez` to `casex` (VW, LR); `===` (CR).
- **Sources:** C3 (four values; wraparound; X in `if`), LR (widths; overflow; implicit unsigned casting), VW (WIDTHTRUNC), CR (`$signed` limits).
- **Passes:** check pass; every value compared with the recorded run. No domain pass.

### rtl-07: Parameters and generate

- **Slug:** `parameters-and-generate`
- **Tagline:** One description, any width: the tool makes the copies.
- **Level:** S. **Prerequisites:** rtl-02, rtl-06.
- **Objectives:**
  - O1 Compute the port widths and instance counts a parameterised module produces for a parameter value.
  - O2 Trace a generate `for` loop to the copies it creates at elaboration.
  - O3 Compute the address width `$clog2(N)` for N entries, including N = 1 and powers of two.
- **Misconception:** "A generate loop runs while the design simulates, like a
  software loop." Fix: it is unrolled once, at elaboration, before simulation
  or synthesis, into copies that all exist at once (C3).
- **Warm-up:** from rtl-06: "An 8-bit signal is given 1 0000 0101. What does
  it hold?" (0000 0101).
- **Central picture:** `addn #(.N(N))`, a generate loop of rtl-02's
  `full_adder`, as a stepper over stored elaborations for N = 2, 4, 6, 8:
  instance names (`gen_fa[0]` on), port widths, a `bits` row for the operands.
  Predict: "N = 8: how many instances, and how wide is sum?" (8; 8 bits).
- **Drawn by:** no drawer for the instance table (stored values from the
  recorded run); `bits` for the operands.
- **Kit:** `stepper`, `bits`, `quiz`.
- **Stops:**
  1. A parameter: a number fixed when the module is placed.
  2. Overriding it: `#(.N(8))`.
  3. `localparam` and `$clog2`. `$clog2(N)` bits count 0 to N-1, not up to N: a counter that must reach 64 needs `$clog2(65)` = 7 bits.
  4. Generate `for`: named copies made at elaboration.
  5. Generate `if`: choosing hardware by a parameter.
  6. Only the parameter values you simulate are tested (C3).
- **Worked example:** N = 6, a = 45 (101101), b = 30 (011110): 75 = 64 + 11,
  so sum = 001011 and carry out 1, from six instances. Depth 48 needs
  `$clog2(48)` = 6 address bits (32 < 48 <= 64); 64 needs 6; 65 needs 7; 1
  gives 0.
- **Try it:** step N through 2, 4, 6 and 8 and read the count and widths.
- **Check yourself:**
  1. (O1) `addn` with N = 12: instances and width of sum? Answer: 12; 12 bits.
  2. (O2, misconception) When does a generate `for` loop run: every edge, every simulation step, or once at elaboration? Answer: once, at elaboration.
  3. (O3) A counter must reach 128. How many bits? Answer: `$clog2(129)` = 8, not `$clog2(128)` = 7.
  4. (O3) `$clog2(1)`? Answer: 0: a one-entry memory needs no address bits, a case the code must handle.
  5. (two lessons back: rtl-05) A synchronous-reset counter sees rst_n fall between edges. When does it clear? Answer: at the next rising edge.
- **Terms:** parameter, local parameter, elaboration, generate block.
- **Recorded run:** no waveform: Icarus checks the sums for each N; Yosys `stat` counts instances; a bench prints `$clog2(N)` for N = 0 to 256 in Icarus and Verilator, and a test compares each with the smallest k with 2^k >= N.
- **Simplified model:** "Simplified model: the table lists the instances the description asks for, before synthesis optimises them."
- **Go deeper:** `[AW-1:0]` with AW = 0 is `[-1:0]`, two bits; Verilator reports ASCRANGE (recorded before kept); `defparam` avoided (LR, CR).
- **Sources:** C3 (elaboration; parameterized testing), CR (`$clog2` at elaboration), LR (parameters; generate), SM (9.6, ceiling of log2 only: its "bits needed to represent the value" fails for powers of two).
- **Passes:** check pass. No domain pass.

### rtl-08: What synthesis ignores

- **Slug:** `what-synthesis-ignores`
- **Tagline:** Delays, start values and sensitivity lists: things that simulate but never become hardware.
- **Level:** S. **Prerequisites:** rtl-03, rtl-05.
- **Objectives:**
  - O1 Predict which lines become hardware in an ASIC chip and which do not (`#` delays, `$display`, `initial`).
  - O2 Trace an incomplete sensitivity list in an RTL simulation and in a simulation of the synthesized netlist, and explain why they differ.
  - O3 Explain why a start value comes from a reset, not an `initial` block, in an ASIC flow.
- **Misconception:** "If the simulation is right, the chip is right:
  synthesis builds exactly what the simulator ran." Fix: the simulator runs the
  whole language; synthesis keeps the hardware subset, so a design can simulate
  one way and be built another.
- **Warm-up:** from rtl-05: "Which kind of reset is in the sensitivity list of
  `always_ff`?" (asynchronous).
- **Central picture:** a two-column stepper, "the simulator runs" against
  "what an ASIC chip gets", over a small module with `#3`, `$display`, an `initial`
  and `always @(a) y2 = a & b;` (b left out); below it, waveforms of y2 from
  the RTL run and the netlist run (the netlist made from a module holding only
  the `always @(a)` block). Predict: "b rises at 10 ns while a = 1:
  predict y2 in each" (RTL 0, netlist 1).
- **Drawn by:** `wave`.
- **Kit:** `wave`, `stepper`, `quiz`.
- **Stops:**
  1. One language, two jobs.
  2. `#` delays: the real delay comes from the gates.
  3. `$display`: a message for the simulator. It never becomes gates, even
     where a tool keeps it in a netlist for simulation.
  4. `initial`: an ASIC flip-flop has no way to load a start value. Depending
     on the tool, the value is dropped with a warning or the flow stops (the
     recorded Yosys run stopped). Either way the chip does not start there: use
     a reset.
  5. Sensitivity lists: the simulator obeys them, synthesis builds from the code; `always_comb` avoids the mismatch.
- **Worked example (the recorded stimulus):** 0 ns a = 1, b = 0: y2 = 0 in
  both. 10 ns b = 1: RTL y2 stays 0 (the block wakes only on a); netlist
  y2 = 1. 20 ns a = 0: both 0. 30 ns a = 1: both 1. The `always_comb` version
  matches the netlist.
- **Try it:** switch among the RTL, netlist and `always_comb` runs.
- **Check yourself:**
  1. (O1) Which become hardware: `assign #2 z = x | w;`, `$display(...)`, `always_ff @(posedge clk) q <= d;`? Answer: the OR (without the 2) and the flip-flop.
  2. (O2, misconception) `always @(a) y = a | b;` passes every simulation. Will the chip behave the same? Answer: no; synthesis builds y = a | b, which also responds to b.
  3. (O3) An ASIC design has `initial count = 0;` and no reset. Where does the chip's counter start? Answer: unknown; an ASIC flip-flop cannot load the `initial` value.
  4. (O2) What removes the mismatch? Answer: `always_comb` (or `@*`).
  5. (two lessons back: rtl-06) The 8-bit sum of 255 + 2? Answer: 1.
- **Terms:** synthesizable subset, simulation-synthesis mismatch, delay control, initial block, system task.
- **Recorded run:** RTL run (Icarus); Yosys `synth`, `write_verilog` and the netlist run (Icarus); the `always_comb` run; last, Yosys `dfflegalize -cell $_DFF_P_ x` on the `initial` module (exits non-zero). Scratch check: as above; Verilator `-Wall` was silent; Yosys printed a note (not a warning) that it assumed a purely combinational block and recommended `@*`.
- **Simplified model:** "Simplified model: the netlist is simulated with zero gate delay; a real chip adds its gates' delays."
- **Go deeper:** FPGA flows may load initial values (YV `init`); `` `ifndef SYNTHESIS `` (CR); `full_case` and `parallel_case` (YV; LR avoids them).
- **Sources:** RU (delays only for simulation), CR (`#N`, `initial` not allowed; reset for state), T5 (lists decide synthesis only in sequential blocks), YV (`init`; `$display`).
- **Passes:** check pass with the design trap list. No domain pass.

### rtl-09: Seeing your design: a first testbench and waveform

- **Slug:** `seeing-your-design`
- **Tagline:** A module with no ports that makes a clock, drives your design and records every change.
- **Level:** S. **Prerequisites:** cft-04, rtl-05, rtl-08.
- **Objectives:**
  - O1 Trace a small testbench (clock, reset, stimulus, `$finish`) and predict the design's outputs edge by edge.
  - O2 Compute edge times and frequency from a clock line such as `always #5 clk = ~clk;`.
  - O3 Explain what `$dumpfile` and `$dumpvars` record and how the VCD file becomes the waveform.
- **Misconception:** "If the waveform looks right, the design works." Fix: a
  waveform shows only the inputs this testbench applied, for the time it ran;
  everything else is untested.
- **Warm-up:** from rtl-08: "Is `#10` in a testbench a problem?" (no; a
  testbench is never synthesized).
- **Central picture:** the waveform (`wave`) of clk, rst_n, en and a 4-bit
  count. Predict: "en falls at 42 ns: count after the edge at 45 ns?" (holds
  at 3).
- **Drawn by:** `wave`.
- **Kit:** `wave`, `stepper`, `quiz`.
- **Stops:**
  1. A testbench: a top module with no ports, never built.
  2. Making a clock.
  3. Reset, then stimulus, with `#` and `@(posedge clk)`.
  4. Recording: `$dumpfile`, `$dumpvars`, VCD.
  5. Reading the waveform.
  6. What a waveform cannot tell you.
- **Worked example (the recorded stimulus):** `` `timescale 1ns/1ns `` (each
  `#1` waits 1 ns here); `initial clk = 1'b0;` and the clock line
  `always #5 clk = ~clk;` give a 10 ns period (100 MHz), rising
  at 5, 15, 25 ns. rst_n and en rise at 12 ns: count 1, 2, 3 at 15, 25, 35 ns;
  en low from 42 to 62 ns: 3 at 45 and 55 ns; 4 at 65 ns, 5 at 75 ns;
  `$finish` at 80 ns (the scratch check matched).
- **Try it:** move the cursor; then switch to a stored run where en stays high
  to 200 ns and count wraps from 15 to 0, which the first run never reached.
- **Check yourself:**
  1. (O2) clk starts at 0, `always #4 clk = ~clk;`, 1 ns units: period and first two rising edges? Answer: 8 ns; 4 and 12 ns.
  2. (O1) In the worked example, count after the edge at 35 ns? Answer: 3.
  3. (O3) What does `$dumpvars(0, tb)` record? Answer: every signal in `tb` and below, each change with its time, into the dump file.
  4. (O1, misconception) The 80 ns run never shows count above 5. Does it show the wrap from 15 to 0 works? Answer: no; only what this stimulus reached.
  5. (two lessons back: rtl-07) `$clog2(20)`? Answer: 5.
- **Terms:** testbench, design under test (DUT), stimulus, value change dump (VCD), waveform viewer.
- **Recorded run:** both runs, Icarus, VCD drawn by `knowledge_draw.py wave`; bench and counter lint clean (Verilator `-Wall --timing`).
- **Simplified model:** "Simplified model: zero delay; outputs change exactly at the clock edge."
- **Go deeper:** changing inputs away from the active edge (RU); FST and viewers (IW); checking automatically instead of by eye (Testbenches from zero).
- **Sources:** IG (`iverilog`, `vvp`), IW (`$dumpfile`, `$dumpvars`, VCD), C3 (a first testbench; initial values only in test harnesses), RU (testbench structure).
- **Passes:** check pass. No domain pass.

### rtl-10: Lint and coding style

- **Slug:** `lint-and-coding-style`
- **Tagline:** A tool that reads your code for the mistakes a simulator lets through.
- **Level:** S. **Prerequisites:** rtl-02, rtl-03, rtl-04, rtl-06, rtl-08.
- **Objectives:**
  - O1 Predict which kind of lint warning a short piece of code triggers (latch, width, implicit net, `=` in a flip-flop block) and explain the bug behind it.
  - O2 Explain what lint checks and what it does not: it reads code without running it and says nothing about function.
  - O3 Explain three style rules and the mistake each prevents.
- **Misconception:** "Code that compiles and simulates without errors is
  clean." Fix: the simulator accepts latches, width mismatches and `=` in
  flip-flop blocks without a word; lint reports them. A clean lint run still
  says nothing about function.
- **Warm-up:** from rtl-06: "A 9-bit result goes into an 8-bit signal. What
  happens to bit 8?" (dropped).
- **Central picture:** a short module with four planted problems (a mistyped
  `assign` target, a latch, a width mismatch, `=` in `always_ff`) beside the
  recorded `verilator --lint-only -Wall` output, each warning tied to its line;
  the stepper fixes one problem per step, with a stored run each time. Predict:
  "which line will be reported as a latch?"
- **Drawn by:** no drawer needed: code and recorded output, a stepper over
  stored runs.
- **Kit:** `stepper`, `quiz`.
- **Stops:**
  1. Lint: reading code for suspicious patterns, without running it.
  2. Warnings about bugs: latch, width, implicit and undriven nets.
  3. Warnings about style, and `-Wall`.
  4. A style guide: rules that prevent bugs.
  5. Turning one warning off, with a written reason.
  6. Lint clean is not correct.
- **Worked example:** in the scratch check the planted module gave eight
  warnings (IMPLICIT, WIDTHEXPAND, WIDTHTRUNC, two BLKSEQ, UNDRIVEN,
  UNUSEDSIGNAL, LATCH) while Icarus `-Wall` reported only the implicit wire.
  The page shows the recorded output at CI's version, not these counts.
- **Try it:** step the four fixes until no warning is left; the last step
  runs the clean module, which still has a planted counting bug lint cannot see.
- **Check yourself:**
  1. (O1) `always_comb if (load) r = d;` gives which warning? Answer: a latch warning.
  2. (O1) `logic [3:0] s; assign s = a + b;` with 8-bit a and b? Answer: a width warning (truncation).
  3. (O2, misconception) A module lints clean under `-Wall`. Does it count correctly? Answer: not shown; lint never checks function.
  4. (O3) What does `` `default_nettype none `` prevent? Answer: a typo becoming a new implicit net.
  5. (two lessons back: rtl-08) An ASIC design has `initial q = 0;`. Does the chip start with q = 0? Answer: no; an ASIC flip-flop cannot load an `initial` value.
- **Terms:** lint, lint warning, waiver, style guide.
- **Recorded run:** `verilator --lint-only -Wall` on each stored version, Icarus on the clean one; warning names as recorded.
- **Simplified model:** not needed (recorded tool output).
- **Go deeper:** lint and style warning groups (VA); waivers (LR, VW); lint is silent on rtl-08's left-out signal.
- **Sources:** VW (warnings), VA (`--lint-only`, `-Wall`), LR (style rules; exceptions with a reason), CR (constructs allowed and not).
- **Passes:** check pass. No domain pass.

## Words defined in this course

Each term is defined once, in the Terms line of its row (C14); terms of
earlier courses are used, not redefined. Boundaries: "waveform" is cft-02's;
X (unknown value) is rtl-02's; tb-01 and tb-04 own regions and races, tb-02 time
unit, time precision and clock generator. Later courses (Testbenches from zero,
Logic synthesis) link to these.

## Settled at G3 (design-architect, 2026-12-07)

1. Two lessons back: on the route restricted to this course and its "Before this" courses.
2. Wrong-on-purpose snippets: the builder rules at the top.
3. `$clog2`: SM 9.6 plus the recorded run for N = 0 to 256.
4. Regions and races: tb-01 and tb-04 own them; rtl-04 links there.
5. Reset synchronizer, unreset data registers, unsized literal width, the 2009 merge: left out; rtl-05 points to Clock domain crossing; no timing domain pass.
6. Style is a project's choice; this course's snippets use asynchronous active-low `rst_n` and 0 defaults.

## Gaps and planned drawers

**Drawers.** Every picture is drawn at build time by `scripts/knowledge_draw.py`
(C10). The `circuit` drawer (not merged) has only `and`, `nand`, `or`, `nor`,
`xor`, `xnor` and `not`:

| Drawer | What it draws | Lessons that need it |
|---|---|---|
| `circuit` plus an extension | one pull request after `circuit` merges adds `mux2`, `dff` and `block` (a labelled box with named pins); values come from the recorded run's stored rows; dl-07 uses the same `block` | rtl-01 (`mux2`, `dff`), rtl-02 (`block`) |

rtl-10 can start once this blueprint merges; rtl-03 to rtl-09 wait for the
`wave` and `bits` kit components (W0-8), which are not on main on 2026-12-07.
The code-to-hardware linker (C11) would suit rtl-01, rtl-03 and rtl-07; no
lesson waits for it. Syllabus gaps: none. The map's lab (a counter with a
self-checking bench and a planted width bug found by lint) waits for gate G8
and is not part of this release.

## Proposed catalog file

To be applied to `scripts/knowledge_catalog/verilog-and-systemverilog.toml`.
No committed check has run on this block yet; it is checked when applied. The
cross-course prerequisites come earlier in the route.

```toml
title = "Writing hardware in Verilog and SystemVerilog"
level = "S"
tagline = "Describing circuits in code: what each line builds, and how to see and check it."
outcomes = "trace the hardware that a few lines of RTL describe, trace how module instances connect into a design, predict when code makes a latch or loses bits, choose blocking or nonblocking assignments and a reset style, and trace a first testbench's waveform and explain a lint report."

lessons = [
  {id = "rtl-01", slug = "rtl-is-hardware", title = "RTL is hardware, not a program", level = "S", status = "planned", tagline = "Every line describes a piece of circuit, and all the pieces work at once.", prerequisites = ["dl-06", "cft-08"], kit = ["stepper", "quiz"]},
  {id = "rtl-02", slug = "modules-and-ports", title = "Modules, ports and hierarchy", level = "S", status = "planned", tagline = "Describe a block once, then wire copies of it together.", prerequisites = ["rtl-01", "dl-07"], kit = ["stepper", "bits", "quiz"]},
  {id = "rtl-03", slug = "accidental-latch", title = "Combinational logic and the accidental latch", level = "S", status = "planned", tagline = "Forget one branch, and the tool builds memory you never asked for.", prerequisites = ["rtl-02", "dl-06", "cft-02"], kit = ["wave", "quiz"]},
  {id = "rtl-04", slug = "blocking-and-nonblocking", title = "Sequential logic: blocking and nonblocking", level = "S", status = "planned", tagline = "Why every register in an always_ff block uses <=.", prerequisites = ["rtl-03", "cft-08"], kit = ["wave", "stepper", "quiz"]},
  {id = "rtl-05", slug = "resets", title = "Resets", level = "S", status = "planned", tagline = "Giving every register a known first value, with or without the clock.", prerequisites = ["rtl-04", "cft-08"], kit = ["wave", "quiz"]},
  {id = "rtl-06", slug = "widths-signedness-and-x", title = "Widths, signedness and X", level = "S", status = "planned", tagline = "Bits that fall off the top, numbers that lose their sign, and values nobody knows.", prerequisites = ["dl-02", "dl-07", "rtl-03", "rtl-05"], kit = ["bits", "wave", "quiz"]},
  {id = "rtl-07", slug = "parameters-and-generate", title = "Parameters and generate", level = "S", status = "planned", tagline = "One description, any width: the tool makes the copies.", prerequisites = ["rtl-02", "rtl-06"], kit = ["stepper", "bits", "quiz"]},
  {id = "rtl-08", slug = "what-synthesis-ignores", title = "What synthesis ignores", level = "S", status = "planned", tagline = "Delays, start values and sensitivity lists: things that simulate but never become hardware.", prerequisites = ["rtl-03", "rtl-05"], kit = ["wave", "stepper", "quiz"]},
  {id = "rtl-09", slug = "seeing-your-design", title = "Seeing your design: a first testbench and waveform", level = "S", status = "planned", tagline = "A module with no ports that makes a clock, drives your design and records every change.", prerequisites = ["cft-04", "rtl-05", "rtl-08"], kit = ["wave", "stepper", "quiz"]},
  {id = "rtl-10", slug = "lint-and-coding-style", title = "Lint and coding style", level = "S", status = "planned", tagline = "A tool that reads your code for the mistakes a simulator lets through.", prerequisites = ["rtl-02", "rtl-03", "rtl-04", "rtl-06", "rtl-08"], kit = ["stepper", "quiz"]},
]
```
