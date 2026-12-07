# Blueprint: Testbenches from zero

Course slug: `testbenches-from-zero`. Track: Chip design, under the heading
Checking (C2). Level: For students. Planned lessons: 7. Start with:
`checking-a-chip` (C4). Owner seat for gate G3: verification-lead.
Written 2026-12-07 by the blueprint writer (agent), from the curriculum map in
the council record and five seat positions. Read by the
owner seat (verification-lead, agent check) on 2026-12-07; its required changes
are applied.

Every waveform and event order on these pages comes from a recorded run (C17),
never drawn from a rule. Numbers here come from scratch runs on 2026-12-07
(Icarus Verilog 13.0, Verilator 5.052, local); builders re-record with CI's
versions and pages show what the recorded run shows. Every bench drawn by
`wave` uses `timescale 1ns/1ns`, so its time labels read in ns.

## Course outcomes

Catalog `outcomes` string (follows "You will be able to "): "explain how a
simulator orders the events of one time step, write a testbench that drives a
clock, reset and inputs and checks the outputs against a reference model, drive
inputs without races, plan what to check from a specification, find in a
waveform the value a flip-flop captured, and catch X and Z in checks."

## Who it is for, and before this

For students who have written small Verilog modules and one testbench.

Before this: rtl-04, rtl-05, rtl-06 and rtl-09 of "Writing hardware in Verilog
and SystemVerilog"; dl-01, dl-06, cft-03, cft-04 and cft-08. `checking-a-chip`
(live) is linked first on the course page but is no lesson's prerequisite.

**Overlap.** Defined there and used here: rtl-02 X (unknown value); rtl-04
blocking and nonblocking assignment; rtl-05 reset, synchronous reset; rtl-06
four-state value, Z (high impedance), X-optimism, X propagation; rtl-08 delay
control, initial block, system task; rtl-09 testbench, design under test,
stimulus, value change dump (VCD), waveform viewer, and clock period from a `#`
delay; cft-02 waveform. tb-02 adds time unit and precision rounding, several
blocks in parallel and an end; tb-06 adds reading at the right instant and
working back; tb-07 adds `?:` with an X select, X in checks and two-state
simulators.

## Suggested order and prerequisite graph

The order is tb-01 to tb-07. On the suggested route (tracks.toml) four
Designing courses come between rtl-10 and tb-01; no edge points to them. Each
edge points to an earlier lesson only:

```
tb-01 What a simulator does         <- rtl-04, rtl-09
tb-02 Your first testbench          <- tb-01, cft-04, cft-08, rtl-05, rtl-09
tb-03 Self-checking tests           <- tb-02
tb-04 Races and clocking blocks     <- tb-01, tb-02, rtl-04
tb-05 The verification plan         <- tb-03
tb-06 Reading waveforms             <- tb-01, tb-03, dl-01, cft-03
tb-07 X and Z in simulation         <- tb-03, rtl-05, rtl-06, dl-06
```

One design runs through the course: a 4-bit counter from 0 to 9 with a
synchronous reset and an enable. tb-02 drives it, tb-03 finds a planted wrap
bug (it wraps at 10), tb-05 plans it, tb-06 reads the failing run, tb-07 runs
it with no reset. tb-01 and tb-04 use one flip-flop.

Warm-ups retrieve from a prerequisite; "two lessons back" follows the route
(C8). For tb-01 and tb-02 the route gives Clock domain crossing lessons, an
engineer-level course no lesson here needs. Both retrieve from an RTL lesson
that is a prerequisite (rtl-09 for tb-01, rtl-05 for tb-02), and stay so: a
documented exception to C8, read by the owner seat on 2026-12-07.

## Total time

About 13 minutes per lesson, 90 for the course, plus 15 for the whole-course
check. Pages show the computed "About N minutes".

## Whole-course check (course page, 10 questions)

New numbers, not a lesson's own; answers shown as a reveal.

1. (tb-01) At 30 ns a block runs `x <= 5;` then `$display(x)` and `$strobe(x)`; x was 2. What does each print?
   Worked answer: `$display` prints 2; `$strobe` prints 5 at the end of the same step.
2. (tb-01) `assign b = ~a; assign c = ~b; assign d = ~c;` and a changes at 40 ns. At what time does d change?
   Worked answer: at 40 ns; the chain settles over several delta cycles, and time does not move.
3. (tb-02) `timescale 1ns/1ns`, clk starts at 0, `always #1.6 clk = ~clk;`. First rising edge, period, frequency?
   Worked answer: #1.6 rounds to 2: first rising edge at 2 ns, period 4 ns, 250 MHz.
4. (tb-02) Under `timescale 1us/1ns`, how long does `#4` wait?
   Worked answer: 4 us.
5. (tb-03) A reference model for an 8-bit adder with a carry out gets 170 + 140. What does it expect?
   Worked answer: 310 = 1 0011 0110 in 9 bits: sum 0x36 (54), carry 1.
6. (tb-03) A run ends with "checks=0 errors=0". Pass or fail?
   Worked answer: fail; nothing was compared.
7. (tb-04) A clocking block declares output skew 4 ns; the clock rises every 10 ns. After `@(cb)` at 20 ns the bench writes `cb.d <= 1`. When does d change, and at which edge does the flop take it?
   Worked answer: d changes at 24 ns; the flop takes it at the 30 ns edge.
8. (tb-05) Name three corner cases for the plan of an 8-bit up counter with a load input.
   Worked answer: for example 255 wrapping to 0, loading 255, loading while counting, reset mid-count.
9. (tb-06) An 8-bit signal shows 1110 1001. Write it in hex and unsigned decimal. With the cursor exactly on a rising edge, which value did a flip-flop capture from an input driven by a flip-flop on the same clock (or a bench using `<=`)?
   Worked answer: 0xE9, 233; the input just before the edge.
10. (tb-07) out = 4'b1x00, expected = 4'b1000. What are `out != expected` and `out !== expected`, and which check reports the error?
    Worked answer: `!=` gives x, which `if` treats as false; `!==` gives 1 and reports it.

## Coverage check (planning only, never on pages)

GATE 2026 EC (G1), Section 5, read on 2026-12-07, names no hardware language,
simulation or verification topic; its only touch point is "counters" (cft-08).
Checked instead:

| Reference | Covered by |
|---|---|
| B4's goals: initial values, clocks, display values, end on a condition | tb-02, tb-01, tb-07 |
| B4: test vectors from a file | Go deeper only: recorded gap |
| B4: test vectors with expected outputs; typical, extreme, invalid inputs | tb-03, tb-05 |
| UT: plan from the spec, IDs, tests and coverage per item | tb-05 |
| UT, TD: reference model, scoreboard | tb-03 |
| verification-lead topics V1.1 to V1.7 and traps | tb-01 to tb-07 ("`if (x)` takes the else branch" stays in rtl-06) |

## Sources

Opened 2026-12-07 with WebFetch, free, no login; "pdf" ones read with
`pdftotext`. Licences as stated. Cited, never copied; no worked example uses a
source's numbers.

| Id | Source | Licence |
|---|---|---|
| U1 | UMBC, R. Robucci, "Lecture 06: Events Timing and Basic Testbenches" (2025), https://eclipse.umbc.edu/robucci/cmpe316/lectures/L06__Events_Timing_and_Testbenches | not stated |
| U2 | UMBC, R. Robucci, "L02: Verilog Events, Timing, and Testbenches" (2024), https://eclipse.umbc.edu/robucci/cmpeRSD/Lectures/Lecture02__Events_Timing_and_Testbenches/L02__Events_Timing_and_Testbenches.html | not stated; same author as U1, not independent of it |
| L1 | LSU EE 4755, "Verilog Scheduling and Event Queue" (2019), https://www.ece.lsu.edu/v/2019/lsli-event-q.pdf (pdf) | not stated |
| L2 | LSU EE 4702-1, "Operators" (2001), https://www.ece.lsu.edu/v/2001/l030-operators.html; states the equality rule in an over-broad form (tb-07 fact-check row) | not stated |
| LO | A. Loow, "The Simulation Semantics of Synthesisable Verilog", arXiv 2502.19348 v2 (2025-04-06), https://arxiv.org/abs/2502.19348 (pdf): time slots; active, inactive, NBA and observed regions; a region's events run in nondeterministic order | CC BY 4.0 |
| CG | cocotb docs, Glossary, https://docs.cocotb.org/en/stable/glossary.html: defines "time step" and "evaluation cycle"; "delta cycle" named, not defined | not stated on the page; cocotb is BSD-3-Clause (repository) |
| VL | Verilator manual, "Input Languages", https://verilator.org/guide/latest/languages.html | not stated on the page |
| VS | Verilator manual, "Simulating", https://verilator.org/guide/latest/simulating.html | not stated on the page |
| IG | Icarus Verilog docs, "Getting Started", https://steveicarus.github.io/iverilog/usage/getting_started.html | not stated (copyright Stephen Williams) |
| IS | Icarus Verilog docs, "Simulation", https://steveicarus.github.io/iverilog/usage/simulation.html | as IG |
| IW | Icarus Verilog docs, "Waveform viewer", https://steveicarus.github.io/iverilog/usage/waveform_viewer.html | as IG |
| B4 | UBC ELEX 2117, E. Casas, lecture 4 "Simulation" (2023), https://people.ece.ubc.ca/~edc/2117.jan2023/lec4.pdf (pdf) | copyright E. Casas; none stated |
| B3 | UBC ELEX 2117, E. Casas, lecture 3 "System Verilog" (2021), https://people.ece.ubc.ca/edc/2117.jan2021/lec3.pdf (pdf); equality rule over-broad, as L2 | as B4; same author |
| TD | TU Dresden, S. Hoeppner, "Verilog Verifikation" (2020, German), https://tu-dresden.de/ing/elektrotechnik/iee/hpsn/ressourcen/dateien/vorlesungen/sse_2020/SSE_Vorlesung_5e_Verilog_Verifikation.pdf (pdf); reports a run with no checks as "result unknown", not a pass | copyright S. Hoeppner; none stated |
| UT | UT Austin ECE 382M (Fall 2026), V. Kumar, guest lecture "Hardware Verification in Practice" (2026-11-19), https://users.ece.utexas.edu/~gerstl/ece382m_f26/lectures/Hardware_Verification_-_Guest_Lecture_By_Vikash_Kumar.pdf (pdf) | not stated. Its "up to 70%" effort figure is never used (truth line) |
| OT | OpenTitan, "Design Verification Methodology", https://opentitan.org/book/doc/contributing/dv/methodology/index.html | not stated on the page |
| GW | GTKWave docs, "Main Window", https://gtkwave.github.io/gtkwave/ui/mainwindow.html; its single-bit description reads reversed (high for zero), not used for levels | copyright GTKWave Authors; none stated |
| DO | Doulos, "SystemVerilog Clocking Tutorial" (vendor explainer, cite only), https://doulos.com/knowhow/systemverilog/systemverilog-tutorials/systemverilog-clocking-tutorial/; states skew directions and `#1step`, not the language's defaults | copyright Doulos, all rights reserved |
| W-FV | Wikipedia, https://en.wikipedia.org/w/index.php?title=Functional_verification&oldid=1374145528 (background only) | CC BY-SA 4.0 |
| W-VCD | Wikipedia, https://en.wikipedia.org/w/index.php?title=Value_change_dump&oldid=1305282092 (background only) | CC BY-SA 4.0 |
| W-3S | Wikipedia, https://en.wikipedia.org/w/index.php?title=Three-state_logic&oldid=1310657962 (background only) | CC BY-SA 4.0 |
| W-DD | Wikipedia, "Delta delay" (VHDL only), https://en.wikipedia.org/w/index.php?title=Delta_delay&oldid=1015871424 (background only) | CC BY-SA 4.0 |
| G1 | GATE 2026 EC syllabus, https://gate2026.iitg.ac.in/doc/GATE2026_Syllabus/EC_2026_Syllabus.pdf (pdf) | coverage check only |

IEEE 1800 was not opened; nothing rests on it. Not used: Wikipedia
"Four-valued logic" (calls X a "don't care"); an Accellera 2003 draft. Not
readable: MIT 6.S965 lecture 03 (502), cocotb triggers page and two tutorials
(404), NPTEL 106105165 (script-loaded), the Sutherland X paper (no free copy).
Not opened on purpose: Cummings papers rehosted on rfsoc.mit.edu (C18).

## Lesson rows

### tb-01: What a simulator does: time, events and delta cycles

- **Slug:** `delta-cycles`
- **Tagline:** Simulated time stands still while the simulator works through a queue of events.
- **Level:** S. **Prerequisites:** rtl-04, rtl-09.
- **Objectives:**
  - O1 Trace the order in which a simulator runs the events of one time step: blocks woken by an edge, then nonblocking updates, then the blocks those updates wake.
  - O2 Predict whether `$display` and `$strobe` in the same block print the old or the new value of a nonblocking assignment.
  - O3 Explain why many events share one time stamp, and why time advances only when no event is left at the current time.
- **Misconception:** "Simulated time moves on a little with every statement or event." Fix: time stays put until every event of the current time step is done; those events run in delta cycles, which take no simulated time (U1, L1, LO, CG).
- **Warm-up:** none (lesson 1).
- **Central picture:** the 10 ns time step of a flip-flop `q <= d` with `assign y = q ^ d` (d = 1, q = 0): region boxes, events moving per Next, the recorded log beside. Predict: "the block prints q on the line after `q <= d`. 0 or 1?" (0).
- **Drawn by:** needs drawer: event-queue (spec in "Gaps"; the log is text). The lesson waits for that drawer.
- **Kit:** `stepper`, `quiz`.
- **Stops:**
  1. A list of events and a clock of its own: simulation time.
  2. One time step: run everything due now, then move to the next event time.
  3. Regions: the active region, then the NBA region.
  4. Delta cycles: "delta cycle" is the everyday name, not a word of the Verilog standard. Here it means one pass in which the simulator runs the work that is due and then applies the updates it produced, at the same time stamp; cocotb calls it an evaluation cycle (CG). The `<dfn>` matches.
  5. Seeing the order: `$display` against `$strobe`.
  6. The order between blocks woken together is not promised (LO); the print order of "q changed" and "y changed" is the simulators' choice, while y changing after q's update is what both runs show.
- **Worked example:** the log (both simulators, scratch run): "10 ns block runs, q=0 (display)"; "10 ns q changed to 1"; "10 ns y changed to 0"; "10 ns end of step: q=1 y=0 (strobe)". One time stamp; y falls only after q's update, in a later delta cycle.
- **Try it:** start with d = 0 (stored second run): q is already 0, the update changes nothing, so nothing wakes and the log has two lines.
- **Check yourself:**
  1. (O3, misconception) Three log lines say 10 ns. Did time pass between them? Answer: no; one time step, in delta cycles.
  2. (O2) q is 0; a block runs `q <= 1; $display(q); $strobe(q);`. What prints? Answer: 0, then 1 at the end of the step.
  3. (O1) After q's update, what runs next: the assign that reads q, or the move to the next time? Answer: the assign, in the same time step.
  4. (O3) At 10 ns an event schedules work `#5` later. When does it run? Answer: at 15 ns, after every 10 ns event.
  5. (two lessons back: rtl-09) Why does a testbench module usually have no ports? Answer: it is the top of the run; it makes the design's inputs itself.
- **Terms:** simulation time, simulation event, time step, delta cycle, active region, NBA region.
- **Recorded run:** yes, `knowledge-src/delta-cycles/`: "one-step" (Icarus and Verilator) and "no-change". At 0 ns Verilator printed one extra line ("q changed to 0") that Icarus did not: Go deeper only.
- **Simplified model:** "Simplified model: three parts of a time step. SystemVerilog defines more regions, and blocks woken together may run in either order."
- **Go deeper:** the inactive region and `#0` (U1); 17 regions in a SystemVerilog time slot (L1); Verilator may re-run combinational logic or repeat prints (VL); time 0 order differs between the runs; `$strobe` and `$monitor` both print at the end of the step, in an order that differed between the two tools (recorded run); delta delay in VHDL (W-DD).
- **Sources:** U1, L1, LO, CG, VL.
- **Passes:** check pass, and a second domain pass by the verification-lead seat (agent), which re-runs the recorded runs at CI's versions and reads every scheduling row against L1, LO and the run record.

### tb-02: Your first testbench

- **Slug:** `your-first-testbench`
- **Tagline:** A clock, a reset, inputs and an end: the parts every bench needs.
- **Level:** S. **Prerequisites:** tb-01, cft-04, cft-08, rtl-05, rtl-09.
- **Objectives:**
  - O1 Compute the delay a simulator really waits when a delay is rounded to the time precision, and the clock period and frequency that follow.
  - O2 Trace a bench of several `initial` and `always` blocks, which run side by side, to the time each input changes.
  - O3 Explain why a bench with a free-running clock needs `$finish` to end.
- **Misconception:** "`#2.5` always waits 2.5 time units." Fix: a delay is rounded to the time precision. Under `timescale 1ns/1ns` the line `always #2.5 clk = ~clk;` toggles every 3 ns, so the period is 6 ns (about 166.7 MHz), not 5 ns (recorded run, both simulators; U1 for rounding to the precision).
- **Warm-up:** none (lesson 2).
- **Central picture:** two recorded clocks from the same line `always #2.5 clk = ~clk;`, one under 1ns/1ps (rises at 2.5, 7.5, 12.5 ns) and one under 1ns/1ns (rises at 3, 9, 15 ns), shown as a stored table of edge times from the records, not as a wave. Predict: "When does the 1ns/1ns clock first rise?" (3 ns).
- **Drawn by:** no drawer for the precision table; `wave` for the counter bench (1ns/1ns).
- **Kit:** `stepper`, `wave`, `quiz`.
- **Stops:**
  1. A bench is several blocks running side by side.
  2. Time unit and time precision: `timescale`, and rounding.
  3. A clock generator.
  4. Reset first, then inputs, changed between edges (why: tb-04).
  5. Ending the run: `$finish`.
- **Worked example:** the rounding run above. Then the bench from rtl-09, now with its parts named: one clock generator, one `initial` block for reset and enable, one for `$finish`; its timings are not taught again as new.
- **Try it:** switch the precision between 1ns/1ps and 1ns/1ns (stored runs).
- **Check yourself:**
  1. (O1, misconception) `always #1.4 clk = ~clk;` under `timescale 1ns/1ns`: period? Answer: #1.4 rounds to 1, so 2 ns (500 MHz).
  2. (O1) Under `timescale 1us/1ns`, how long is `#3`? Answer: 3 us.
  3. (O2) Two `initial` blocks start at 0 ns: one waits `#12` and sets rst = 0, the other waits `#20` and sets en = 1. When does each change? Answer: 12 ns and 20 ns; the blocks run side by side, so their delays do not add.
  4. (O3) The bench has the clock line and no `$finish`. What happens? Answer: it never ends; the clock always has a next event.
  5. (two lessons back, documented exception: rtl-05) Edges at 5, 15, 25 ns; a synchronous reset is high from 8 to 18 ns. At which edge does the counter clear? Answer: 15 ns, the only edge with reset high.
- **Terms:** time unit, time precision, clock generator.
- **Recorded run:** yes, `knowledge-src/your-first-testbench/`: "precision" (Icarus and Verilator, both timescales) and "counter-bench" (Icarus, VCD, plus a Verilator lint step).
- **Simplified model:** "Simplified model: RTL with no delays inside the design; outputs change at the clock edge."
- **Go deeper:** test vectors from a file (B4, IS); `+` arguments (IS); `$stop` and `$finish` (U1).
- **Sources:** IG, IS, B4, U1.
- **Passes:** check pass. No domain pass.

### tb-03: Self-checking tests and reference models

- **Slug:** `self-checking-tests`
- **Tagline:** Give the bench the right answers, compare every cycle, and count the checks.
- **Level:** S. **Prerequisites:** tb-02.
- **Objectives:**
  - O1 Compute the expected value a reference model gives on each cycle of a test.
  - O2 Trace a self-checking bench to its first mismatch, and explain why later mismatches can come from the same bug.
  - O3 Explain why a run with no errors and no checks is a failing run.
- **Misconception:** "No error messages means the test passed." Fix: a bench that never compares prints nothing too; count the checks and fail at 0 (this course's own rule; TD calls such a run "result unknown"). A PASS means these checks passed on these cycles, not that the design is correct (C29).
- **Warm-up:** from tb-02: "`always #2.4 clk = ~clk;` under `timescale 1ns/1ns`: when does clk first rise?" (2 ns: the delay rounds to 2).
- **Central picture:** recorded waveform of the counter with the planted bug (wraps at 10): clk, count, expected, a mismatch row; the stepper moves check by check. Predict: "at 105 ns the model goes to 0. What does count show at the 110 ns check?" (10, hex A: the first mismatch).
- **Drawn by:** `wave`.
- **Kit:** `wave`, `stepper`, `quiz`.
- **Stops:**
  1. Looking is not checking.
  2. Expected values: written out as test vectors, or computed by a reference model. Factory test calls the same idea a test pattern (`testing-is-not-verification`, tcf-01).
  3. A model written differently from the design.
  4. When to compare: at the falling edge, when nothing in this design changes.
  5. Count checks and errors; print one PASS or FAIL line.
  6. Read the first mismatch first.
- **Worked example:** model `expected = (expected == 9) ? 0 : expected + 1`. Checks at 10, 20 ... 210 ns: 21 checks. First mismatch at 110 ns: count 10, expected 0. From then on the two are one step apart, so every check fails: "checks=21 errors=11 FAIL", one bug. Fixed design: "checks=21 errors=0 PASS". The compare uses `!==`, which also counts an unknown output as a mismatch (why that matters: tb-07).
- **Try it:** the "silent" run, whose checker waits on a signal that never rises: "checks=0 errors=0 FAIL".
- **Check yourself:**
  1. (O3, misconception) A run prints only "errors=0". A pass? Answer: not yet; 0 checks would be a fail.
  2. (O1) A counter from 0 to 5 (wraps after 5), enable always on, from reset: expected value after 7 enabled edges? Answer: 1 (1, 2, 3, 4, 5, 0, 1).
  3. (O2) Why does one wrong wrap give 11 errors? Answer: after it, design and model are a step apart, so every later check differs.
  4. (O2) Why compare at the falling edge here? Answer: the design changes only at rising edges, so halfway between them its outputs are steady.
  5. (O1) Why not copy the design's code into the model? Answer: both would share the mistake and agree.
  6. (two lessons back: tb-01) count is 3; at an edge a block runs `count <= 4;` then `$display(count)` and `$strobe(count)`. What prints? Answer: 3, then 4.
- **Terms:** self-checking testbench, expected value, reference model, test vector, scoreboard (in Go deeper; later courses link to it).
- **Recorded run:** yes, `knowledge-src/self-checking-tests/`: "wrap-bug", "fixed", "silent" (Icarus).
- **Simplified model:** the tb-02 line.
- **Go deeper:** a scoreboard holds expected results until the actual ones arrive (UT); a model as a table (TD) or in another language; vectors from a file (B4).
- **Sources:** B4 (test vectors, falling-edge checks), TD (reference model, error count), UT (scoreboard).
- **Passes:** check pass. No domain pass.

### tb-04: Driving at the right time: races and clocking blocks

- **Slug:** `races-and-clocking-blocks`
- **Tagline:** Change an input on the clock edge, and the answer depends on who runs first.
- **Level:** S. **Prerequisites:** tb-01, tb-02, rtl-04.
- **Objectives:**
  - O1 Explain why a bench that sets an input with a blocking assignment at the edge the design samples it on has a race.
  - O2 Predict the edge at which a flip-flop captures an input driven with a nonblocking assignment.
  - O3 Trace a clocking block's input sample (just before the edge) and output drive (a skew after it) on a waveform.
- **Misconception:** "If the bench sets an input at the clock edge, the flip-flop takes the new value at that edge, every time." Fix: both wake in the same time step and their order is not defined (L1, U2, LO); the recorded runs on this page take different values for the same bench.
- **Warm-up:** from tb-01: "A block runs `q <= d;` then `$display(q)`. Old or new q?" (old).
- **Central picture:** d, clk and q from three recorded runs: the racing bench in Icarus and in Verilator, and the fixed bench. Predict: "The bench drives `d <= 0` at the 15 ns edge. What is q just after 15 ns?" (1: the flop took the old value.) The race runs follow as the reveal: "With `=` instead, the recorded runs disagree", values as the record shows.
- **Drawn by:** `wave` (one picture per recorded run).
- **Kit:** `wave`, `stepper`, `quiz`.
- **Stops:**
  1. Two processes, one time step.
  2. The race, on two simulators.
  3. Fix one: drive with `<=`, updated after the design has sampled.
  4. Fix two: drive at the falling edge.
  5. Clocking blocks: sample before the edge, drive after it. Input and output skew are not the clock skew of cft-04.
  6. Choosing a fix.
- **Worked example:** edges at 5, 15, 25 ns; the bench sets d = 1 at 5 ns, d = 0 at 15 ns. With `<=` both simulators give q = 0, 1, 0, as intended. With `=`, each run's q values are quoted from its run record with tool and version, never typed into prose. Clocking block declaring `default input #1step output #2;` (no page text states the language's defaults): d rises at 7 ns, q at 15 ns; `cb.q` read at the 25 ns edge gives 1, the value just before it.
- **Try it:** switch the stored runs between `=` and `<=` and compare q in both simulators.
- **Check yourself:**
  1. (O1, misconception) Two simulators give different q for one bench. Is one broken? Answer: no; the bench races.
  2. (O2) The bench drives `en <= 1` at the 35 ns edge; edges every 10 ns. First edge that sees en = 1? Answer: 45 ns.
  3. (O3) Output skew 3 ns, edge at 50 ns, period 10 ns. When does the pin change, and when is it captured? Answer: 53 ns; at 60 ns.
  4. (O3) A signal goes 0 to 1 exactly at the 40 ns edge. What does a clocking block input with input skew `#1step` read there? Answer: 0, the last value before the edge (DO).
  5. (two lessons back: tb-02) `always #3.6 clk = ~clk;` under `timescale 1ns/1ns`: period? Answer: #3.6 rounds to 4, so 8 ns (125 MHz).
- **Terms:** race condition, clocking block, input skew, output skew.
- **Recorded run:** yes, `knowledge-src/races-and-clocking-blocks/`: "race" and "nonblocking-drive" (Icarus and Verilator), "clocking-block" (Verilator with `--timing` at the version `--verify` uses; Icarus stays out, 13.0 gave a syntax error). No Check yourself answer depends on which value a race gives. If CI's simulators agree on the racing bench, the page shows the two bench forms (`#` delays against `@(posedge clk)`) on one simulator, which disagree in the recorded runs; if every run agrees, the stop says so and the lesson rests on the `<=` fix and the sources, never on a drawn race.
- **Simplified model:** "Simplified model: RTL with no delays; where two orders are possible, a simulator may pick either."
- **Go deeper:** input skew `#1step`, `@(cb)`, `##n`, where clocking blocks may sit (DO); a clocking drive written between clocking events lands at the next event plus the skew (recorded run "clocking-between"); `verilator --lint-only -Wall` does not report the race; Verilator promises no event order (VL).
- **Sources:** U2 (edge stimulus and fixes), L1 ("either one"), LO (order), DO (skews), VL (ordering).
- **Passes:** check pass, and a second domain pass by the verification-lead seat (agent), which re-runs the recorded runs at CI's versions and reads every scheduling row against L1, LO and the run record.

### tb-05: The verification plan

- **Slug:** `verification-plan`
- **Tagline:** Before writing tests, write down what must be shown to work, and how you will know.
- **Level:** S. **Prerequisites:** tb-03.
- **Objectives:**
  - O1 Explain how a plan item comes from one line of the specification: the feature, how it is checked, and the test that exercises it.
  - O2 Predict the corner cases a plan needs for a small design: smallest, largest and turning-point values, and resets at awkward moments.
  - O3 Trace a plan row to the tests and check results that close it.
- **Misconception:** "A verification plan lists the tests we already wrote." Fix: the plan comes from the specification before the bench; a feature the design forgot never appears in a list built from code or tests (UT).
- **Warm-up:** from tb-03: "What does a reference model give the bench on each cycle?" (the expected value).
- **Central picture:** the counter's plan as a table (ID, feature, how checked, test, status) whose status fills as the stepper links tests. Rows: RST-01 reset gives 0; EN-01 holds while en = 0; UP-01 counts up by one; WRAP-01 9 goes to 0; RST-02 reset mid-count. Predict: "a test resets, then runs 6 enabled edges. Which rows can it close?" (RST-01 and UP-01, not WRAP-01: it never reaches 9).
- **Drawn by:** no drawer needed: a stepper over a stored HTML table.
- **Kit:** `stepper`, `quiz`.
- **Stops:**
  1. From specification lines to features.
  2. One row: ID, feature, how checked, which test, status.
  3. Corner cases.
  4. Tests map to rows; one test may close several.
  5. A row closes when a test that checks it ran with checks > 0 and errors = 0; the plan follows the specification.
- **Worked example:** a row closes when a test that checks it ran with checks > 0 and errors = 0. Fixed design: t_reset closes RST-01; t_hold (en low 3 cycles at 4: 4, 4, 4) closes EN-01; t_count20 closes UP-01 and WRAP-01; t_reset_mid (reset at 6, 0 next edge) closes RST-02 and also checks UP-01. With the planted bug, t_count20 fails, so WRAP-01 stays open and UP-01 is closed only by t_reset_mid.
- **Try it:** delete the WRAP-01 row: a short test now closes every row while the wrap bug is still in the design.
- **Check yourself:**
  1. (O1, misconception) A team's plan lists the tests in its folder. What can it miss? Answer: features in the specification nobody built or tested.
  2. (O2) Three corner cases for a counter from 0 to 15 with a load input? Answer: for example 15 wrapping to 0, loading 15, loading while counting, reset mid-count.
  3. (O3) A test ran, but its checker counted 0 checks. Does it close its row? Answer: no.
  4. (O1) Why does each row get an ID? Answer: it links the specification line, tests, results and bugs.
  5. (two lessons back: tb-03) A model for an 8-bit adder gets 250 + 10. What does it expect? Answer: 260, in 9 bits 1 0000 0100.
- **Terms:** verification plan, plan item, corner case, directed test.
- **Recorded run:** yes, `knowledge-src/verification-plan/`: t_reset, t_hold, t_count20, t_reset_mid on the fixed and the bug design (Icarus); the table's statuses are read from the records.
- **Simplified model:** not needed (the table holds recorded results).
- **Go deeper:** as of 2026-12-07, OpenTitan testplans list planned tests and a coverage plan, through stages V1 to V3 (OT; a dated fact, so the fact-check file sets a review-by date); coverage is a later course, and full code coverage does not mean no bugs.
- **Sources:** UT, OT, B4. W-FV for background.
- **Passes:** check pass. No domain pass.

### tb-06: Reading waveforms

- **Slug:** `reading-waveforms`
- **Tagline:** Cursor, radix and edges: reading what the run did, at the right instant.
- **Level:** S. **Prerequisites:** tb-01, tb-03, dl-01, cft-03.
- **Objectives:**
  - O1 Predict the value a flip-flop captured at an edge by reading its input just before the edge, not at it.
  - O2 Predict how one value reads in each radix, including a hex digit that shows x when any of its four bits is x or z.
  - O3 Trace a failing run back from the first mismatch to the edge where a signal first went wrong.
- **Misconception:** "The value the cursor shows on a clock edge is the value the flip-flop captured." Fix: when the input comes from a flip-flop on the same clock (or a bench that drives with `<=`), the dump at the edge's time already holds that step's updates; the flip-flop took its input as it was just before the edge (cft-03, IW, VS, the recorded VCD).
- **Warm-up:** from dl-01: "Write 1010 in hex and in decimal." (A, 10).
- **Central picture:** the recorded wrap-bug run, count in hex, a cursor the learner steps across edges with a time and value readout. Predict: "cursor on the 105 ns edge: does the readout say 9 or A?" (A; 9 is the value just before).
- **Drawn by:** `wave` (one picture each for `--radix hex`, `dec` and `bin`).
- **Kit:** `wave`, `quiz`.
- **Stops:**
  1. A dump is a list of value changes with times.
  2. The cursor: a value at each step; for a time difference, read the time of two cursor steps and subtract.
  3. Radix.
  4. At the edge, or just before it?
  5. Working back from the first mismatch.
  6. What a dump leaves out: changes inside a time step, undumped signals.
- **Worked example:** tb-03's bench reports its first mismatch at 110 ns. Step back: count became A (1010) at the 105 ns edge; just before it, count was 9 and en was 1, so the wrong step is 9 to A, the wrap compare. Cursor steps at 15 ns and 105 ns are 90 ns apart: 9 periods.
- **Try it:** switch radix and read count at 105 ns: A, 10, 1010. A partly unknown bus (01x0) reads "x" in hex, so it is drawn with `--radix bin`.
- **Check yourself:**
  1. (O1, misconception) d is the output of another flip-flop on the same clock and goes 0 to 1 exactly at the 40 ns rising edge. What did this flip-flop capture there? Answer: 0.
  2. (O2) A 4-bit bus holds 01x0. What do binary and hex show? Answer: 01x0 and x.
  3. (O2) An 8-bit signal shows 0x9F. Binary and decimal? Answer: 1001 1111, 159.
  4. (O3) The first mismatch is reported at 110 ns by a falling-edge check. Which rising edge do you inspect first? Answer: 105 ns.
  5. (O3) Why start from the first mismatch, not the last? Answer: later ones can follow from the first.
  6. (two lessons back: tb-04) Output skew 2 ns, edge at 25 ns: when does the pin change? Answer: 27 ns.
- **Terms:** cursor, radix.
- **Recorded run:** yes, `knowledge-src/reading-waveforms/`: "wrap-bug-wave", tb-03's files copied in (C21).
- **Simplified model:** the tb-02 line.
- **Go deeper:** changes inside a time step that a trace does not show (VS); GTKWave's markers and how x and z are drawn (GW); FST (IW); signed readings (dl-02).
- **Sources:** IW, GW, B4. W-VCD for background.
- **Passes:** check pass. No domain pass.

### tb-07: X and Z in simulation

- **Slug:** `x-and-z`
- **Tagline:** Unknown and undriven values travel through a design, and slip past a careless check.
- **Level:** S. **Prerequisites:** tb-03, rtl-05, rtl-06, dl-06.
- **Objectives:**
  - O1 Predict what a conditional operator `?:` gives when its select is X, bit by bit.
  - O2 Explain why a check written with `!=` can let an X output through, and why `!==` catches it.
  - O3 Explain why a simulator that keeps only 0 and 1 can hide a missing reset that a four-state run shows.
- **Misconception:** "A check written with `!=` flags an output that is X." Fix: `!=` gives x when the bits that are known agree and the difference could only be in an X or Z bit; `if` treats x as false (rtl-06), so the error branch never runs. `!==` compares X and Z as values and gives 1 (L2, B3, recorded run). The fact-check file records `4'b1x01 != 4'b0000` giving 1, and the page never repeats the sources' short form.
- **Warm-up:** from tb-03: "A bench prints errors=0. What else must you see before calling it a pass?" (checks greater than 0).
- **Central picture:** the counter with its reset never pulsed, recorded twice: Icarus shows xxxx all run; Verilator counts 1, 2, 3 from a start value it chose. The log: "!= errors 0, !== errors 10". Predict: "the checker uses `!=` and count is xxxx. Does it count an error?" (no).
- **Drawn by:** `wave` (its `kd-x` and `kd-z` classes draw X and Z).
- **Kit:** `wave`, `quiz`.
- **Stops:**
  1. Where X and Z come from: no reset, no driver, two drivers.
  2. Recap: a known 0 in AND or 1 in OR stops X (rtl-06).
  3. A multiplexer with an X select: equal bits pass, different bits become X.
  4. Checks: `!=` against `!==`.
  5. A simulator that keeps only 0 and 1 shows no X at all; Verilator started the counter at 0 under its default settings, and other settings start it elsewhere (VL).
  6. X means "the simulator does not know", not a voltage.
- **Worked example:** no reset, checks at 10 to 100 ns: 10 checks, `!=` finds 0 errors, `!==` finds 10 (scratch run). `s ? 4'b0110 : 4'b0100` with s = X gives 01x0. Recap line only: X & 0 = 0, X | 1 = 1. On one wire: drivers of 1 and 0 give x, one driver of 1 gives 1, no driver gives z.
- **Try it:** put the reset pulse back (stored run): count reads 0, 1, 2 and both checks agree.
- **Check yourself:**
  1. (O2, misconception) out = 4'b10x1, expected = 4'b1001. Values of `out != expected` and `out !== expected`? Answer: x (the check is skipped) and 1.
  2. (O1) `s ? 4'b0110 : 4'b0100` with s = X? Answer: 01x0.
  3. (O1) `s ? 4'b1010 : 4'b1001` with s = X? Answer: 10xx: the bits that agree pass, the two that differ become x.
  4. (O3) The no-reset counter passes in Verilator and fails in Icarus with `!==`. Which run shows the real problem? Answer: Icarus; the counter has no defined start, and Verilator started it at 0 under its default settings (VL).
  5. (O1) Two drivers put 1 and 0 on one wire. What does the simulator show? Answer: x.
  6. (two lessons back: tb-05) Name the corner case of the 0 to 9 counter that a 6-edge test misses. Answer: the wrap from 9 to 0.
- **Terms:** case equality, bus contention (X propagation is rtl-06's, used here).
- **Recorded run:** yes, `knowledge-src/x-and-z/`: "no-reset" (Icarus and Verilator), "x-table" (Icarus) and "with-reset". The x-table bench's undriven and two-driver nets are wrong on purpose and the page says so; Verilator lint is the last `run.toml` step and a test checks the expected warnings (UNDRIVEN, PINCONNECTEMPTY). The unconnected-inverter example stays out (Icarus printed z, Verilator 1).
- **Simplified model:** "Simplified model: the values a four-state simulator keeps. A real wire always has some voltage."
- **Go deeper:** Verilator's `--x-assign`, `--x-initial`, several runs with different start values, and `===` against X (VL); contention on real buses (W-3S).
- **Sources:** L2, B3, VL. W-3S for background.
- **Passes:** check pass. No domain pass.

## Words defined in this course

Each term is defined once, in the lesson listed (C14). Words from earlier
courses and the RTL words under "Overlap" are used, not redefined.

| Lesson | Terms |
|---|---|
| tb-01 | simulation time, simulation event, time step, delta cycle, active region, NBA region |
| tb-02 | time unit, time precision, clock generator |
| tb-03 | self-checking testbench, expected value, reference model, test vector, scoreboard (Go deeper) |
| tb-04 | race condition, clocking block, input skew, output skew |
| tb-05 | verification plan, plan item, corner case, directed test |
| tb-06 | cursor, radix |
| tb-07 | case equality, bus contention |

"2-state type" belongs to the next course; tb-07 says "a simulator that keeps
only 0 and 1". "Coverage" is named in tb-05, defined in Functional coverage.

## Settled by the owner seat on 2026-12-07 (G3 reading)

1. Overlap: tb-02, tb-07 and "Overlap" re-scoped; owners per the design-architect's term table.
2. Regions: tb-01 owns active region, NBA region, delta cycle; rtl-04 says "read" and "update".
3. Second domain pass for tb-01 and tb-04: granted (agent check).
4. Race versions: no predict moment or answer depends on a race value.
5. Clocking blocks: DO plus a Verilator run suffice for one stop.
6. Route: tracks.toml's; RTL two-lessons-back for tb-01 and tb-02, a documented exception.
7. Slugs: no clash (rtl-09 is `seeing-your-design`).

For the chair: retitling tb-02 (for example "Testbench parts: time, clocks and an end") is a curriculum map change; the catalog title stays until then.

For later courses: Design for test links `test vector` (tb-03) and keeps `test pattern` (tcf-01) as its own entry; "Is it done?" takes a slug other than `verification-plan`.

## Gaps and planned drawers

**Drawers.** Pictures are drawn by `scripts/knowledge_draw.py` (C10); on
`main` it has `truth-table`, `bits`, `wave` and `folder`, and the kit has
`core`, `quiz` and `stepper`, so lessons using `wave` also wait for that kit
component. One drawer is missing, to land in one small pull request before
tb-01 starts:

- Subcommand: `knowledge_draw.py event-queue --steps FILE.toml --log FILE --id ID --label LABEL [--format svg|html]`, also a `[[picture]]` in `run.toml`.
- Input: a TOML list of events in the order shown, each with `region` (`active`, `nba` or `end`), `pass` (delta-cycle number, from 1), `text` (for example "q updates 0 to 1") and an optional `log` (a line the bench printed).
- Build time only: three boxes; one stored state per event (`g.kd-eq-state` with `data-state`, `data-region`, `data-pass`, `data-text`), so `stepper` shows state k on Next; state 0 is the empty step. An `active` event with a higher `pass` than an earlier `nba` event is drawn as the return to the active box. `--format html` gives a table (C12).
- Tests: (1) the `log` strings, in order, are a subsequence of the stdout lines at that time stamp in the named run's `run-record.json`; (2) within a pass `active` comes before `nba`, `pass` never decreases, `end` comes last and once; (3) states = events + 1; (4) accessible SVG with drawn children; (5) same input, same bytes; (6) a committed example regenerates byte for byte.
- tb-01 data: "one-step" and "no-change", checked against the Icarus record; the fact-check file notes Verilator agrees at 10 ns.

Until C11's Wave 2 "event-queue stepper", tb-01 uses `stepper`. No `wave
--unit` option is needed while drawn benches use `timescale 1ns/1ns`.

**Syllabus gaps.** Test vectors from a file: Go deeper only. Random stimulus,
coverage, assertions, classes and cocotb are later courses.

## Proposed catalog file

For `scripts/knowledge_catalog/testbenches-from-zero.toml`; not yet validated
by any check. Cross-course prerequisites come earlier in the route.

```toml
title = "Testbenches from zero"
level = "S"
start_with = "checking-a-chip"
tagline = "How simulators keep time, and benches that drive, check and tell the truth."
outcomes = "explain how a simulator orders the events of one time step, write a testbench that drives a clock, reset and inputs and checks the outputs against a reference model, drive inputs without races, plan what to check from a specification, find in a waveform the value a flip-flop captured, and catch X and Z in checks."

lessons = [
  {id = "tb-01", slug = "delta-cycles", title = "What a simulator does: time, events and delta cycles", level = "S", status = "planned", tagline = "Simulated time stands still while the simulator works through a queue of events.", prerequisites = ["rtl-04", "rtl-09"], kit = ["stepper", "quiz"]},
  {id = "tb-02", slug = "your-first-testbench", title = "Your first testbench", level = "S", status = "planned", tagline = "A clock, a reset, inputs and an end: the parts every bench needs.", prerequisites = ["tb-01", "cft-04", "cft-08", "rtl-05", "rtl-09"], kit = ["stepper", "wave", "quiz"]},
  {id = "tb-03", slug = "self-checking-tests", title = "Self-checking tests and reference models", level = "S", status = "planned", tagline = "Give the bench the right answers, compare every cycle, and count the checks.", prerequisites = ["tb-02"], kit = ["wave", "stepper", "quiz"]},
  {id = "tb-04", slug = "races-and-clocking-blocks", title = "Driving at the right time: races and clocking blocks", level = "S", status = "planned", tagline = "Change an input on the clock edge, and the answer depends on who runs first.", prerequisites = ["tb-01", "tb-02", "rtl-04"], kit = ["wave", "stepper", "quiz"]},
  {id = "tb-05", slug = "verification-plan", title = "The verification plan", level = "S", status = "planned", tagline = "Before writing tests, write down what must be shown to work, and how you will know.", prerequisites = ["tb-03"], kit = ["stepper", "quiz"]},
  {id = "tb-06", slug = "reading-waveforms", title = "Reading waveforms", level = "S", status = "planned", tagline = "Cursor, radix and edges: reading what the run did, at the right instant.", prerequisites = ["tb-01", "tb-03", "dl-01", "cft-03"], kit = ["wave", "quiz"]},
  {id = "tb-07", slug = "x-and-z", title = "X and Z in simulation", level = "S", status = "planned", tagline = "Unknown and undriven values travel through a design, and slip past a careless check.", prerequisites = ["tb-03", "rtl-05", "rtl-06", "dl-06"], kit = ["wave", "quiz"]},
]
```
