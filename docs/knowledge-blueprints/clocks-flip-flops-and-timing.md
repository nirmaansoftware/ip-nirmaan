# Blueprint: Clocks, flip-flops and timing

Course slug: `clocks-flip-flops-and-timing`. Track: How chips work. Level: For
students. Planned lessons: 9. Release: R2 (council record 2026-12-07, C7).
Owner seat for gate G3: design-architect.
Written 2026-12-07 by the blueprint writer (agent), from the curriculum map in
the council record and the positions of the course-developer, design-architect,
student-voice and learning UX roles. Read by the owner seat for gate G3 on
2026-12-07 (agent check) and accepted with required changes, which are applied
here.

The course teaches setup and hold as two checks with two different fixes
(C7): a setup failure is fixed by a longer clock period or a shorter slow
path; a hold failure is fixed only by adding delay to the fast path (or
reducing clock skew), and slowing the clock never fixes it (truth line,
`docs/KNOWLEDGE_RULES.md` section 2).

## Course outcomes

After this course a learner will be able to: explain how feedback stores a
bit, trace latches and flip-flops through a waveform, check a path for setup
and hold and fix each failure the right way, compute a maximum clock frequency,
and step a Moore and a Mealy machine through an input sequence.

Catalog `outcomes` string (follows "You will be able to "): "explain how
feedback stores a bit, trace latches and flip-flops through a waveform, check a
path for setup and hold and fix each failure the right way, compute a maximum
clock frequency, and step a Moore and a Mealy machine through an input
sequence."

## Who it is for, and before this

For students: a first-year engineering student who has finished Digital logic
or knows the same ground.

Before this: Digital logic, at least "Bits, binary and hex" (dl-01), "Gates
and truth tables" (dl-03), "Boolean algebra and De Morgan's laws" (dl-04),
"Multiplexers, decoders and encoders" (dl-06) and "Adders: half, full and
ripple carry" (dl-07).
Delays are given as numbers here; why a gate takes time (a resistor charging a
capacitor) belongs to Electricity for chips and CMOS circuits, which ship
later, so no lesson depends on them.

## Suggested order and prerequisite graph

The suggested order is the lesson order, cft-01 to cft-09, after Digital logic.
Each edge points to an earlier lesson in the suggested route:

```
cft-01 Why circuits need memory      <- dl-03
cft-02 Latches                       <- cft-01
cft-03 Flip-flops: the edge matters  <- cft-02
cft-04 The clock                     <- cft-03
cft-05 Delay and glitches            <- dl-03, dl-04, cft-04
cft-06 Setup time and hold time      <- cft-03, cft-05
cft-07 The critical path             <- dl-07, cft-06
cft-08 Registers, counters, shift registers <- dl-01, dl-06, dl-07, cft-03
cft-09 State machines: Moore and Mealy      <- cft-03, cft-08
```

The timing spine is cft-03, cft-04, cft-05, cft-06, cft-07. cft-08 and cft-09
need only flip-flops (cft-03) and Digital logic, so a learner who wants state
machines first can take them right after cft-03. They sit last in the route
because one Check yourself question in cft-08 retrieves the hold check from
cft-06 (the "two lessons back" question), and its Go deeper links to it.

A warm-up retrieves from a direct or transitive prerequisite of its lesson. The
"two lessons back" question in Check yourself follows the suggested route
instead (C8), across the course boundary where needed, and is tied to that
earlier lesson's objective: a documented exception to "each question tied to
an objective of this lesson".

## Total time

Target: about 12 to 13 minutes per lesson, so about 110 minutes for the nine
lessons, plus about 15 minutes for the whole-course check. Pages show the
computed "About N minutes".

## Whole-course check (course page, 10 questions)

All delay numbers are a teaching model, not a real process, and the course
page says so once above the questions.

1. (cft-02, cft-03) A signal rises at 0 ns, is high to 5 ns and low to
   10 ns, and rises again at 10 ns. D goes from 0 to 1 at 2 ns and back to 0 at 4 ns. The
   signal drives the enable of a D latch and the clock of a rising-edge D
   flip-flop. What does each output do?
   Worked answer: the latch is open while the signal is high, so its Q follows
   D: 1 from 2 to 4 ns. The flip-flop copies D only at rising edges, 0 ns and
   10 ns, when D is 0 both times, so its Q stays 0.
2. (cft-04) What is the period of a 400 MHz clock?
   Worked answer: T = 1 / f = 1 / (400 x 10^6) s = 2.5 ns.
3. (cft-05) A combinational output glitches in the middle of the clock cycle
   and settles 1 ns before the next edge. The capturing flip-flop's setup time is
   0.2 ns. Does the glitch cause a wrong value to be stored?
   Worked answer: no. The flip-flop samples near the next edge; the output has
   been steady for 1 ns, longer than the 0.2 ns setup time.
4. (cft-06) Clock period 3 ns, longest clock-to-q 0.25 ns, longest logic
   delay 2.4 ns, setup time 0.2 ns. The capturing flip-flop's clock arrives
   0.1 ns before the launching flip-flop's (skew -0.1 ns). What is the setup
   slack?
   Worked answer: data arrives at 0.25 + 2.4 = 2.65 ns. The capturing edge
   comes at 3 - 0.1 = 2.9 ns, so data is required by 2.9 - 0.2 = 2.7 ns;
   slack = 2.7 - 2.65 = +0.05 ns. The check passes, just: an early capture
   clock eats into the setup budget.
5. (cft-06) A path has shortest clock-to-q 0.1 ns and shortest logic delay
   0.05 ns. The capturing flip-flop's hold time is 0.05 ns and its clock arrives
   0.2 ns after the launching flip-flop's clock. Does hold pass? Would halving
   the clock frequency help?
   Worked answer: the new data arrives 0.15 ns after the launch edge and must
   not arrive before 0.2 + 0.05 = 0.25 ns: hold slack = 0.15 - 0.25 =
   -0.10 ns, a failure. The clock period appears nowhere in the hold check, so
   halving the frequency changes nothing. Add at least 0.10 ns of delay to this
   path (or reduce the skew).
6. (cft-07) Three paths between flip-flops have logic delays of 1.6, 0.9 and
   2.1 ns. Clock-to-q is 0.3 ns and setup 0.1 ns. What is the highest clock
   frequency?
   Worked answer: the 2.1 ns path is critical: Tmin = 0.3 + 2.1 + 0.1 =
   2.5 ns, so fmax = 1 / 2.5 ns = 400 MHz.
7. (cft-08) A 3-bit synchronous counter starts at 000. What does it hold after
   11 clock edges?
   Worked answer: it counts modulo 8; 11 = 8 + 3, so 011.
8. (cft-08) A 4-bit shift register shifts left, taking the new bit into bit 0.
   It starts at 1001 and receives 0, 1, 1, 0 on four edges. What does it hold?
   Worked answer: 0010, 0101, 1011, 0110. It holds 0110: every bit it started
   with has been shifted out of the top.
9. (cft-09) Take the two detectors of cft-09, a Moore and a Mealy machine
   that both detect two 1s in a row. How many states does each need, and which
   output rises first for the input 0, 1, 1?
   Worked answer: Mealy needs 2 states (last input 1 or not), Moore needs 3
   (the "seen two 1s" state carries the output). The Mealy output rises during
   the cycle of the second 1; the Moore output rises one cycle later.
10. (cft-06, cft-07) A 2 ns clock has rising edges at 0, 2 and 4 ns. Data is
    launched by the edge at 0 ns. Against which edge is its setup checked, and
    against which edge its hold, and which path delay does each check use?
    Worked answer: setup is checked against the next edge, at 2 ns, using the
    longest path; hold is checked against the same edge, at 0 ns, using the
    shortest path.

## Coverage check against the GATE syllabus (planning only, never on pages)

Read on 2026-12-07: GATE 2026 EC syllabus, Section 5 "Digital Circuits",
sequential circuits; GATE 2026 EE syllabus, Section 9 (sources G1, G2).
Coverage only; pages carry no syllabus tags (C29).

| Syllabus topic | Covered by | Notes |
|---|---|---|
| EC: latches and flip-flops | cft-01, cft-02, cft-03 | |
| EC: counters, shift registers | cft-08 | |
| EC: finite state machines | cft-09 | |
| EC: propagation delay | cft-05 | |
| EC: setup and hold time | cft-06 | |
| EC: critical path delay | cft-07 | |
| EE: sequential logic circuits | cft-01 to cft-09 | |
| EC: semiconductor memories (ROM, SRAM, DRAM) | not covered | Memories on a chip and CMOS circuits (later waves). |
| EC: instruction pipelining | cft-07 (idea of a pipeline register only) | Full treatment in How a processor works. |
| EE: Schmitt triggers | not covered | Analog; later courses. |

## Sources

All opened on 2026-12-07 with WebFetch, free, no login. PDFs whose text WebFetch
could not read were downloaded from the same URL and read with `pdftotext`; that
is noted. Licences are as stated on the page. Every source is cited, never
copied: no text, figure, example, problem or quiz question is reused, and no
worked example here uses a source's numbers (M5's worked example uses its own
values; ours differ).

| Id | Source | Access | Licence |
|---|---|---|---|
| K10 | Tony R. Kuphaldt, Lessons in Electric Circuits, Volume IV (Digital), chapter 10 "Multivibrators" (feedback, S-R latch, gated latches, D latch, edge-triggered flip-flops, asynchronous inputs), https://www.ibiblio.org/kuphaldt/electricCircuits/Digital/DIGI_10.html | free, no login | CC BY |
| K11 | Same book, chapter 11 "Sequential Circuits" (asynchronous and synchronous counters, finite state machines; marked incomplete by the book, its counter sections are complete), https://www.ibiblio.org/kuphaldt/electricCircuits/Digital/DIGI_11.html | free, no login | CC BY |
| K12 | Same book, chapter 12 "Shift Registers" (serial-in serial-out, parallel-in serial-out, serial-in parallel-out, ring and Johnson counters), https://www.ibiblio.org/kuphaldt/electricCircuits/Digital/DIGI_12.html | free, no login | CC BY |
| KAC1 | Same author, Lessons in Electric Circuits, Volume II (AC), chapter 1 "Basic AC Theory", section "AC waveforms" (period, frequency, frequency as the reciprocal of the period), https://www.ibiblio.org/kuphaldt/electricCircuits/AC/AC_1.html | free, no login | CC BY 4.0 |
| M4 | MIT OpenCourseWare, 6.004 Computation Structures (Spring 2017), 4.1 Annotated Slides, "Combinational Logic" (glitches and how covering all prime implicants prevents them), https://ocw.mit.edu/courses/6-004-computation-structures-spring-2017/pages/c4/c4s1/ | free, no login | CC BY-NC-SA 4.0 |
| M5 | Same course, 5.1 Annotated Slides, "Sequential Logic" (digital state; D latch; D register as two latches; propagation and contamination delay; the clock-period constraint with propagation delays; the hold constraint with contamination delays, which does not involve the clock period; filler gates to fix hold; single-clock discipline; clock skew), https://ocw.mit.edu/courses/6-004-computation-structures-spring-2017/pages/c5/c5s1/ | free, no login | CC BY-NC-SA 4.0 |
| M6 | Same course, 6.1 Annotated Slides, "Finite State Machines" (state transition diagrams; Moore and Mealy; equivalent states; synchronizers and metastability), https://ocw.mit.edu/courses/6-004-computation-structures-spring-2017/pages/c6/c6s1/ | free, no login | CC BY-NC-SA 4.0 |
| M8 | Same course, 8.1 Annotated Slides, "Design Tradeoffs" (the carry chain as the critical path; pipelining as a trade-off), https://ocw.mit.edu/courses/6-004-computation-structures-spring-2017/pages/c8/c8s1/ | free, no login | CC BY-NC-SA 4.0 |
| T4 | MIT OpenCourseWare, 6.111 Introductory Digital Systems Laboratory (Spring 2006), lecture L4 "Sequential Building Blocks" (setup and hold windows; Tcq and its contamination value; minimum period T > Tcq + Tlogic + Tsu; minimum delay Tcq,cd + Tlogic,cd > Thold), https://ocw.mit.edu/courses/6-111-introductory-digital-systems-laboratory-spring-2006/7b4d1c017578e7e20e050168444382e8_l4_seql_blocks.pdf (resource page: https://ocw.mit.edu/courses/6-111-introductory-digital-systems-laboratory-spring-2006/resources/l4_seql_blocks/) | free, no login; PDF opened with WebFetch, text read with pdftotext | CC BY-NC-SA 4.0 (footer link on the course page) |
| WB-L | Wikibooks, Digital Circuits, "Latches" (S-R latch and its forbidden input; gated D latch; transparent), https://en.wikibooks.org/wiki/Digital_Circuits/Latches | free, no login | CC BY-SA 4.0 |
| WB-R | Wikibooks, Digital Circuits, "Registers and Counters" (registers on a common clock; shift registers; ripple and synchronous counters), https://en.wikibooks.org/wiki/Digital_Circuits/Registers_and_Counters | free, no login | CC BY-SA 4.0 |
| WB-F | Wikibooks, Digital Circuits, "Finite State Machines" (Moore and Mealy definitions), https://en.wikibooks.org/wiki/Digital_Circuits/Finite_State_Machines | free, no login | CC BY-SA 4.0 |
| W-FF | Wikipedia, "Flip-flop (electronics)", timing considerations (setup, hold, clock-to-output delay, metastability), https://en.wikipedia.org/wiki/Flip-flop_(electronics) | background only | CC BY-SA 4.0 |
| W-STA | Wikipedia, "Static timing analysis" (critical path, arrival and required time, slack; setup as a max-time and hold as a min-time violation), https://en.wikipedia.org/wiki/Static_timing_analysis | background only | CC BY-SA 4.0 |
| W-HZ | Wikipedia, "Hazard (logic)" (static and dynamic hazards; the consensus term), https://en.wikipedia.org/wiki/Hazard_(logic) | background only | CC BY-SA 4.0 |
| W-CLK | Wikipedia, "Clock signal" (square wave, edges, distribution, arrival differences), https://en.wikipedia.org/wiki/Clock_signal | background only | CC BY-SA 4.0 |
| W-DUTY | Wikipedia, "Duty cycle" (duty cycle as high time over the period), https://en.wikipedia.org/w/index.php?title=Duty_cycle&oldid=1388711749 | free, no login | CC BY-SA 4.0 |
| G1 | GATE 2026 EC syllabus, https://gate2026.iitg.ac.in/doc/GATE2026_Syllabus/EC_2026_Syllabus.pdf | free, no login; text read with pdftotext | coverage check only, never cited on a page |
| G2 | GATE 2026 EE syllabus, https://gate2026.iitg.ac.in/doc/GATE2026_Syllabus/EE_2026_Syllabus.pdf | free, no login; text read with pdftotext | coverage check only, never cited on a page |

Opened, not a teaching source: the Icarus Verilog documentation home,
https://steveicarus.github.io/iverilog/ (lists the iverilog and vvp usage
pages; the recording script's own pins and the fact-check file name the tool
version).

Could not be opened or read, so not cited: the Berkeley EECS 151 lecture
slides linked from https://eecs151.org/ (Google Drive links; whether they open
without a login was not confirmed); NPTEL "Digital Circuits", IIT Kharagpur,
https://nptel.ac.in/courses/108105113 (course data loads by script);
https://computationstructures.org/notes/top10.html (HTTP 404).

Kuphaldt's book does not cover setup and hold. The setup and hold rows lean on
two MIT courses (6.004 and 6.111, different courses with different authors);
whether that meets "two independent sources" is an open question below.

## Lesson rows

### cft-01: Why circuits need memory

- **Slug:** `why-circuits-need-memory`
- **Tagline:** Same input, different answer: the circuit has to remember.
- **Level:** S. **Prerequisites:** dl-03.
- **Objectives:**
  - O1 Explain, with an example, why a circuit whose output depends on past inputs cannot be built from gates without feedback.
  - O2 Trace an S-R latch built from two NOR gates through set, hold and reset.
  - O3 Predict what a cross-coupled pair of gates holds after its inputs return to 0.
- **Misconception:** "Remembering needs a special storage part; ordinary gates
  cannot remember." Fix: two ordinary gates wired in a loop (feedback) have two
  steady states and hold either one.
- **Warm-up:** none (lesson 1 of the course).
- **Central picture:** two NOR gates drawn crossed (`gates`), S and R buttons,
  Q and Q' readouts, every reachable state stored. Predict: "S goes to 1, then
  back to 0. Predict Q after S returns to 0" (Q stays 1).
- **Drawn by:** needs drawer: circuit (the cross-coupled NOR gates);
  `truth-table` for the state table. The lesson does not start until the
  `circuit` drawer merges.
- **Kit:** `gates`, `stepper`, `quiz`.
- **Stops:**
  1. Combinational logic: same inputs, same output, every time.
  2. A job that needs history: light a lamp on the third button press.
  3. Feedback: two inverters in a loop hold either value.
  4. The S-R latch: set, reset and hold.
  5. The input pair to avoid: S = R = 1.
- **Worked example:** Q = NOR(R, Q'), Q' = NOR(S, Q). Start Q = 0. S = 1,
  R = 0: Q' = NOR(1, 0) = 0, so Q = NOR(0, 0) = 1. S = 0, R = 0: Q' = NOR(0, 1)
  = 0 and Q = NOR(0, 0) = 1: held. S = 0, R = 1: Q = 0, Q' = 1. Back to
  S = R = 0: Q = 0, held. The same input, S = R = 0, gave Q = 1 once and Q = 0
  once.
- **Try it:** press S and R in different orders and compare Q at each S = R = 0
  step.
- **Check yourself:**
  1. (O1) Which needs memory: a 4-bit adder, or a circuit that lights a lamp after the third press? Answer: the second; the adder's output depends only on its present inputs.
  2. (O2) A NOR S-R latch holds Q = 1. Then S = 0, R = 1. Q? Answer: 0.
  3. (O3, misconception) Can two ordinary inverters store a bit? Answer: yes, connected in a loop.
  4. (O2) Why is S = R = 1 avoided? Answer: both outputs are forced to 0, and if both inputs then fall together the latch's next state cannot be predicted.
  5. (two lessons back in the route: dl-07) A full adder gets 1, 1 and carry in 0. S and carry out? Answer: S = 0, carry out = 1.
- **Terms:** combinational logic, sequential logic, state, feedback, S-R latch.
- **Recorded run:** none. The latch states are stored from the Python reference.
- **Simplified model:** "Simplified model: gates switch with no delay, so the race after S = R = 1 is described, not shown."
- **Go deeper:** S-R latch from NAND gates with active-low inputs; why the S = R = 1 release can leave the latch undecided for a while (WB-L), in words only.
- **Sources:** K10 (digital logic with feedback; the S-R latch), M5 (digital state), WB-L (S-R latch; forbidden input; state at power-up).
- **Passes:** check pass. No domain pass.

### cft-02: Latches

- **Slug:** `latches`
- **Tagline:** A door that stays open while the enable is high.
- **Level:** S. **Prerequisites:** cft-01.
- **Objectives:**
  - O1 Trace a gated D latch's output through a waveform while its enable is high and while it is low.
  - O2 Explain why a D latch is called transparent, and why it has no forbidden input.
  - O3 Predict what a latch passes on when its input changes briefly while it is enabled.
- **Misconception:** "A latch is the same thing as a flip-flop." Fix: a latch
  is level-sensitive: while enabled, Q follows D the whole time. A flip-flop
  (next lesson) copies D only at a clock edge.
- **Warm-up:** none (lesson 2 of the course).
- **Central picture:** a waveform (`wave`) of EN, D and Q from a recorded run,
  with a cursor. Predict: "D falls at 7 ns while EN is high: predict Q at 8 ns"
  (0, it follows), then "D rises at 12 ns while EN is low: predict Q at 13 ns"
  (0, it holds).
- **Drawn by:** `wave`.
- **Kit:** `gates`, `wave`, `quiz`.
- **Stops:**
  1. Adding an enable to the S-R latch.
  2. The D latch: one data input, no forbidden pair.
  3. Transparent while enabled, holding while not.
  4. Reading a latch waveform.
  5. What transparency lets through.
- **Worked example (the recorded stimulus):** EN high from 0 to 10 ns, low
  from 10 to 20 ns, high from 20 to 30 ns. D rises at 3 ns, falls at 7 ns,
  rises at 12 ns, falls at 15 ns, rises at 24 ns. Q: 1 from 3 to 7 ns; 0 from
  7 ns; held at 0 through 10 to 20 ns although D changes twice; still 0 at 20 ns
  (D is 0 then); 1 from 24 ns.
- **Try it:** move the cursor in 1 ns steps; then switch to a second stored run
  in which D pulses high from 5 to 6 ns while EN is high, and see the pulse
  appear on Q.
- **Check yourself:**
  1. (O1) EN is 1 and D goes from 0 to 1 at 4 ns. Q at 5 ns? Answer: 1.
  2. (O1) EN is 0 and D changes. What does Q do? Answer: holds its value.
  3. (O2, misconception) Is a D latch edge-triggered? Answer: no; it is level-sensitive and follows D for as long as it is enabled.
  4. (O3) A 1 ns pulse on D while EN is high: what reaches Q? Answer: the same pulse.
  5. (two lessons back in the route: dl-08) Is 0111 + 0001 = 1000 right when read as signed 4-bit numbers? Answer: no; 7 + 1 = 8 does not fit in -8 to 7, and 1000 reads as -8: the sum overflowed.
- **Terms:** enable, D latch, transparent, level-sensitive, waveform.
- **Recorded run:** yes. A behavioural D latch driven by the stimulus above, and a second run with the 5 to 6 ns pulse, in Icarus Verilog at the version CI pins; VCD turned into the page's SVG by the W0-5 script; sources in `knowledge-src/latches/`.
- **Simplified model:** "Simplified model: zero delay. A real latch takes a short time to pass D to Q."
- **Go deeper:** a D latch from a gated S-R latch and an inverter (K10, WB-L); latches used on purpose in some designs, and why most designs avoid them (only with a source read in full).
- **Sources:** K10 (gated S-R latch; D latch: Q follows D while enabled), M5 (the D latch open and closed), WB-L (gated D latch; transparent).
- **Passes:** check pass. No domain pass.

### cft-03: Flip-flops: the edge matters

- **Slug:** `flip-flops`
- **Tagline:** Two latches back to back, and a copy taken only at the edge.
- **Level:** S. **Prerequisites:** cft-02.
- **Objectives:**
  - O1 Trace a rising-edge D flip-flop through a waveform, copying D only at rising edges.
  - O2 Explain how two latches, open on opposite clock levels, make an edge-triggered flip-flop.
  - O3 Compute when Q changes, from the edge time and the clock-to-q delay.
- **Misconception:** "A flip-flop's output changes exactly at the clock edge."
  Fix: Q changes a short time after the edge, the clock-to-q delay; that gap is
  what later lessons build on.
- **Warm-up:** from cft-02: "While a D latch is enabled, D changes. What does Q
  do?" (follows D).
- **Central picture:** one waveform (`wave`) with CLK, D, a latch's Q and a
  flip-flop's Q, all from one recorded run on the same D and clock. Predict:
  "D rises at 13 ns, between rising edges at 10 and 20 ns: predict when the
  flip-flop's Q rises" (21 ns).
- **Drawn by:** `wave`.
- **Kit:** `wave`, `stepper`, `quiz`.
- **Stops:**
  1. One copy per edge.
  2. Master and slave: two latches, open on opposite levels.
  3. Reading a flip-flop waveform.
  4. Clock-to-q: just after the edge.
  5. Latch and flip-flop side by side.
- **Worked example:** a 10 ns clock, rising at 0, 10, 20 and 30 ns and high
  for the first 5 ns of each cycle; D is 0 until 13 ns, 1 from 13 to 24 ns, 0
  after. Clock-to-q is 1 ns (teaching model, not a real process). Flip-flop: at
  10 ns D = 0, so Q stays 0; at 20 ns D = 1, so Q rises at 21 ns; at 30 ns
  D = 0, so Q falls at 31 ns. A latch on the same signal, open while it is
  high: open from 10 to 15 ns, so its Q rises at 13 ns with D; closed from 15
  to 20 ns, holding 1; open from 20 to 25 ns, so it falls at 24 ns with D. The
  latch's Q is 1 from 13 to 24 ns, the flip-flop's from 21 to 31 ns.
- **Try it:** step the stepper through the master and slave latches across one
  edge, then switch the waveform to a second stored run where D pulses between
  edges: the latch passes the pulse while open, the flip-flop does not.
- **Check yourself:**
  1. (O1) Rising edges at 0, 10 and 20 ns; D is 1 only from 4 to 8 ns. What does the flip-flop's Q do? Answer: stays 0; D is 0 at every edge.
  2. (O2) In a rising-edge master-slave flip-flop, which latch is open while the clock is low? Answer: the master.
  3. (O3, misconception) An edge arrives at 40 ns and clock-to-q is 0.5 ns. When does Q change? Answer: 40.5 ns.
  4. (O1, O2) Which passes a short pulse on D between edges, a latch (while open) or a flip-flop? Answer: the latch.
  5. (two lessons back: cft-01) What makes a circuit sequential rather than combinational? Answer: its output depends on stored state, that is on past inputs, through feedback.
- **Terms:** flip-flop, D flip-flop, rising edge, edge-triggered, master-slave flip-flop, clock-to-q delay.
- **Recorded run:** yes. A D latch that passes D with no delay and a rising-edge D flip-flop with a 1 ns clock-to-q teaching delay, on the same D and clock; a second run with the pulse between edges; Icarus Verilog; `knowledge-src/flip-flops/`.
- **Simplified model:** "Simplified model: a fixed 1 ns clock-to-q delay, a latch that passes D with no delay, and no setup or hold window. Real latches and flip-flops have all three."
- **Go deeper:** falling-edge flip-flops; a flip-flop with an enable is a multiplexer in front of D (dl-06); asynchronous set and clear inputs (K10).
- **Sources:** K10 (edge-triggered flip-flops respond only at the transition), M5 (the register samples D at the rising edge; two back-to-back latches, no path from D to Q at any time), W-FF for background (clock-to-output delay).
- **Note for the builder:** the page takes every Q value from the recorded run;
  the run's test checks the times above.
- **Passes:** check pass and a separate domain pass (timing: clock-to-q).

### cft-04: The clock

- **Slug:** `clock-signal`
- **Tagline:** Period, frequency and edges: the beat every flip-flop follows.
- **Level:** S. **Prerequisites:** cft-03.
- **Objectives:**
  - O1 Compute a clock's period from its frequency, and its frequency from its period.
  - O2 Explain what happens between two rising edges: the logic settles, then the next edge captures its result.
  - O3 Compute a clock's high time from its period and duty cycle, and trace its edges.
- **Misconception:** "The logic between flip-flops only works at the clock
  edge." Fix: gates respond whenever their inputs change; the clock only
  decides when the next flip-flop copies the result.
- **Warm-up:** from cft-03: "A flip-flop's clock rises at 20 ns and its
  clock-to-q delay is 1 ns. When does Q change?" (21 ns).
- **Central picture:** a waveform (`wave`) from a recorded run: CLK at 100 MHz,
  register A's output, the logic output, and register B's output. Predict: "3 ns
  after the edge, has the logic output reached its new value?" (no: it settles
  at 5 ns).
- **Drawn by:** `wave`.
- **Kit:** `wave`, `quiz`.
- **Stops:**
  1. A clock is a steady square wave: period and frequency, f = 1 / T.
  2. Edges, high time and duty cycle.
  3. One clock for every flip-flop: synchronous design.
  4. Between edges: launch, settle, capture.
  5. The clock does not arrive everywhere at once: skew.
- **Worked example:** 250 MHz: T = 1 / (250 x 10^6) s = 4 ns; at a 50% duty
  cycle it is high for 2 ns. The run: 100 MHz (10 ns). Register A changes 1 ns
  after the edge, the logic takes 4 ns, so the logic output is steady 5 ns
  after the edge, and register B copies it at the next edge, 10 ns after the
  first. If B's clock arrived 0.2 ns late, B would copy it at 10.2 ns: that
  difference is clock skew.
- **Try it:** move the cursor across one cycle; the readout names the phase:
  "A has changed", "logic settling", "settled", "captured".
- **Check yourself:**
  1. (O1) The period of a 500 MHz clock? Answer: 2 ns.
  2. (O1) A period of 8 ns is what frequency? Answer: 125 MHz.
  3. (O3) A 10 ns clock with a 40% duty cycle is high for how long? Answer: 4 ns.
  4. (O2, misconception) Register A changes just after an edge. When does the logic after it start to change? Answer: as soon as A's output changes, not at the next edge.
  5. (two lessons back: cft-02) Is a latch edge-triggered or level-sensitive? Answer: level-sensitive.
- **Terms:** clock, clock period, clock frequency, duty cycle, synchronous circuit, clock skew.
- **Recorded run:** yes. Register, 4 ns logic delay, register, at 100 MHz with 1 ns clock-to-q; Icarus Verilog; `knowledge-src/clock-signal/`.
- **Simplified model:** "Simplified model: fixed delays, one perfect clock edge that reaches both flip-flops at the same instant, and flip-flops with no setup or hold time; real clocks also wobble from cycle to cycle and reach different flip-flops at slightly different times."
- **Go deeper:** how a clock is spread across a chip (a tree or a grid) and why arrival times differ (W-CLK, background, and M5 on skew); clock jitter named, with no number.
- **Sources:** M5 (single-clock synchronous discipline; registers capture at the rising edge; the period must exceed every register-to-register path; clock skew), K11 (a synchronous counter's flip-flops share one clock), T4 (setup and hold), KAC1 (period and frequency as reciprocals), W-DUTY (duty cycle), W-CLK for background (square wave, 50% duty cycle, edges, distribution).
- **Passes:** check pass and a separate domain pass (timing).

### cft-05: Delay and glitches

- **Slug:** `delay-and-glitches`
- **Tagline:** Gates take time, so outputs can wobble before they settle.
- **Level:** S. **Prerequisites:** dl-03, dl-04, cft-04.
- **Objectives:**
  - O1 Compute a small circuit's propagation delay (its longest path) and contamination delay (its shortest path) from gate delays.
  - O2 Trace, step by step in time, how unequal path delays make a glitch.
  - O3 Explain when a glitch does not matter (it settles before the next capturing edge) and where it does (on a clock, on an asynchronous reset, on an output that leaves the chip).
- **Misconception:** "A glitch means the circuit is broken." Fix: in a
  clocked design, glitches on logic between flip-flops are normal and harmless
  if they settle before the next edge; they matter on signals that act at any
  moment.
- **Warm-up:** from cft-04: "What is the period of a 250 MHz clock?" (4 ns).
- **Central picture:** the circuit F = AB + A'C (`gates`) with B = C = 1, and a
  waveform (`wave`) of A, A', the two AND outputs and F from a recorded run with
  1 ns per gate. Predict: "A falls at 0 ns. Before and after, F should be 1.
  Does F stay at 1 the whole time?" (no: it drops to 0 from 2 to 3 ns).
- **Drawn by:** needs drawer: circuit (F = AB + A'C, and the version with BC);
  `wave` for the recorded run. The lesson does not start until the `circuit`
  drawer merges.
- **Kit:** `gates`, `wave`, `quiz`.
- **Stops:**
  1. Gates take time: propagation delay.
  2. The longest and the shortest path.
  3. Two paths, two arrival times: a glitch.
  4. Why a clocked design usually does not care.
  5. Where a glitch does matter.
  6. Removing this glitch with one more term, the consensus term BC, explained
     in the main body in plain words: BC is 1 whenever B = C = 1, whatever A
     does, so it holds F at 1 while A changes.
- **Worked example:** every gate takes 1 ns (teaching model, not a real
  process). A falls at 0 ns. AB falls at 1 ns. A' rises at 1 ns, so A'C rises
  at 2 ns. Between 1 and 2 ns both OR inputs are 0, so F falls at 2 ns and
  rises again at 3 ns: a 1 ns glitch, settled by 3 ns. Propagation delay of F:
  3 ns (A through NOT, AND, OR). Contamination delay: 2 ns (through AND, OR).
  With a 10 ns clock, the flip-flop that captures F at the next edge sees 1.
- **Try it:** switch to the second stored run with the extra AND gate for BC:
  F stays at 1.
- **Check yourself:**
  1. (O1) A path through NOT, AND and OR gates of 2 ns each: its delay? Answer: 6 ns.
  2. (O1) A circuit's input-to-output paths pass through 2, 3 and 5 gates of 1 ns each. Its propagation delay and contamination delay? Answer: 5 ns and 2 ns.
  3. (O2) In the worked example, if the inverter took 3 ns, how long would the glitch last? Answer: AB falls at 1 ns, A'C rises at 4 ns, so F is low from 2 to 5 ns: 3 ns.
  4. (O3, misconception) F feeds a flip-flop clocked every 10 ns, and A changes just after an edge. Does the glitch get stored? Answer: no; F has settled long before the next edge.
  5. (O3) Why must a signal used as a clock never come from logic that can glitch? Answer: a glitch is an extra edge, and every flip-flop on that clock could copy its input at it.
  6. (two lessons back: cft-03) Which ignores a short pulse on D between clock edges, a latch or a flip-flop? Answer: the flip-flop.
- **Terms:** propagation delay, contamination delay, glitch, hazard, consensus term.
- **Recorded run:** yes. Gate-level circuit with 1 ns delays on each gate, without and with the consensus term; Icarus Verilog, not Verilator (it models gate delays; the run's command and version go in the fact-check file); `knowledge-src/delay-and-glitches/`. The glitch is exactly as wide as the OR gate's 1 ns delay: a gate-delay model that rejects pulses no wider than the delay would hide it, and the C17 regenerate-and-compare test catches any drift.
- **Simplified model:** "Simplified model: every gate takes exactly 1 ns, whatever its input and load, and its shortest and longest delays are equal."
- **Go deeper:** static and dynamic hazards (W-HZ, background); in a two-level sum of products, including every prime implicant removes static-1 glitches caused by one input changing at a time (M4); glitches when several inputs change together are not removed this way; why designers rely on the clock instead of removing every glitch.
- **Sources:** M4 (glitches when one product term turns off as another turns on; including all prime implicants prevents them), M5 (propagation and contamination delay defined), T4 (worst-case and contamination delay of a logic network), W-HZ for background.
- **Source note for the builder:** the claim about asynchronous resets and chip
  outputs is reasoned from sourced facts (an asynchronous input acts at once:
  K10 "asynchronous flip-flop inputs"; an extra edge is a capture: M5); W-HZ's
  sentence on registering outputs carries a "citation needed" tag and is
  background only.
- **Passes:** check pass and a separate domain pass (timing).

### cft-06: Setup time and hold time

- **Slug:** `setup-and-hold`
- **Tagline:** Two checks around every clock edge, and two different fixes.
- **Level:** S. **Prerequisites:** cft-03, cft-05.
- **Objectives:**
  - O1 Compute the setup slack of a path from the clock period, the longest clock-to-q, the longest logic delay, the setup time and the skew.
  - O2 Compute the hold slack of a path from the shortest clock-to-q, the shortest logic delay, the hold time and the skew.
  - O3 Explain why a setup failure can be fixed by a longer clock period or a shorter path, while a hold failure is fixed only by adding delay to the short path (or reducing skew), never by the clock.
- **Misconception:** "Slowing the clock fixes a hold violation." Fix: the hold
  check compares two times measured from the same edge; the clock period is not
  in it.
- **Warm-up:** from cft-05: "A circuit's paths pass through 2, 3 and 4 gates of
  1 ns each. What are its propagation and contamination delays?" (4 ns, 2 ns).
- **Central picture:** a launching flip-flop, logic and a capturing
  flip-flop, with the stepper laying both checks on one timeline: the setup
  window before the next edge and the hold window after the same edge, and two
  arrows for the latest and earliest arriving data. Predict: "the clock period
  doubles from 2 ns to 4 ns. Predict which check changes" (only setup). The
  arrival times come from recorded runs at every period shown. The windows are
  an overlay labelled "The check, drawn from the stored numbers; not simulated
  behaviour". Any picture of a failing capture or a metastable output is
  labelled "Drawn to explain; not a simulation run".
- **Drawn by:** needs drawer: circuit (launch flip-flop, logic, capture
  flip-flop); `wave` for the arrival times, plus a window overlay that the
  `wave` drawer does not have yet. The lesson does not start until both
  merge.
- **Kit:** `wave`, `stepper`, `quiz`.
- **Stops:**
  1. A window around every edge: setup time and hold time.
  2. Check one, setup: the slowest data must arrive before the next edge.
  3. Check two, hold: the fastest data must not arrive too soon after the same edge.
  4. Reading slack: positive passes, negative fails.
  5. Two checks, two fixes.
  6. What happens when a check fails.
- **Worked example (teaching model, not a real process):**
  - Setup, path P, no skew: T = 2.0 ns, longest clock-to-q 0.3 ns, longest logic
    1.8 ns, setup 0.2 ns. Data arrives at 0.3 + 1.8 = 2.1 ns and is required by
    2.0 - 0.2 = 1.8 ns: slack -0.3 ns, a failure. Fix one: T = 2.5 ns, required
    by 2.3 ns, slack +0.2 ns. Fix two: shorten the logic to 1.4 ns, arrival
    1.7 ns, slack +0.1 ns.
  - Hold, path Q, a direct wire between two flip-flops (as in a shift
    register): shortest clock-to-q 0.10 ns, no logic, hold 0.05 ns, and the
    capturing flip-flop's clock arrives 0.15 ns late (skew). New data arrives
    at 0.10 ns; it must not arrive before 0.15 + 0.05 = 0.20 ns: slack
    -0.10 ns, a failure. Skew is half the cause; the other half is a path
    faster than hold time plus skew. With T = 2.5 ns or T = 10 ns the slack is still
    -0.10 ns. Fix: add 0.15 ns of delay to path Q (buffers): arrival 0.25 ns,
    slack +0.05 ns.
  - Formulas, with skew s = capture clock arrival minus launch clock arrival:
    setup slack = (T + s - setup) - (longest clock-to-q + longest logic); hold slack =
    (shortest clock-to-q + shortest logic) - (hold + s).
- **Try it:** the stepper holds stored states for three periods (2.0, 2.5 and
  4.0 ns) and two choices on path Q (no added delay, 0.15 ns added). The
  readout shows both slacks: setup slack moves with the period, hold slack never
  does. All values are computed at build time by the Python reference.
- **Check yourself:**
  1. (O1) T = 5 ns, longest clock-to-q 0.4 ns, longest logic 4.1 ns, setup 0.3 ns, no skew. Setup slack? Answer: (5 - 0.3) - (0.4 + 4.1) = +0.2 ns.
  2. (O2) Shortest clock-to-q 0.12 ns, shortest logic 0.05 ns, hold 0.07 ns, skew 0.13 ns. Hold slack? Answer: 0.17 - 0.20 = -0.03 ns.
  3. (O3, misconception) For the path in question 2, the clock frequency is halved. Is the hold failure fixed? Answer: no; the period is not in the hold check. Add at least 0.03 ns of delay to the path, or reduce the skew.
  4. (O3) Name two fixes for a setup failure. Answer: a longer clock period (lower frequency); less logic delay on the path (for example a faster structure, or a register splitting the path).
  5. (O1, O2) Which check uses the longest path and which the shortest? Answer: setup the longest, hold the shortest.
  6. (two lessons back: cft-04) A 4 ns clock with a 50% duty cycle is high for how long? Answer: 2 ns.
- **Terms:** setup time, hold time, slack, setup violation, hold violation, metastability (Go deeper).
- **Recorded run:** yes, for the arrival times only: path P at T = 2.0, 2.5 and 4.0 ns (every period drawn on the page), path Q with and without the added delay, with fixed delays in Icarus Verilog; `knowledge-src/setup-and-hold/`. The run does not model setup and hold windows or what a flip-flop does when they are broken, so the page never shows a "violation" waveform as simulated. Any picture of a failing capture is labelled "Drawn to explain; not a simulation run".
- **Simplified model:** "Simplified model: both flip-flops capture on the rising edge of one clock; fixed delays, one skew value and a perfect clock edge. The checks are computed from these numbers, not measured." Within this scope the truth line holds; launch and capture on opposite edges (a half-cycle path) are outside it.
- **Go deeper:** metastability in words: data that changes inside the window can leave a flip-flop between levels for a time with no fixed upper bound before it settles; extra flip-flops in a row make a failure rarer but never impossible (M6, W-FF for background). Never drawn as a coin flip. Skew that helps one check hurts the other. Timing tools run both checks on every path of a chip without input patterns (W-STA, background).
- **Sources:** M5 (the clock-period constraint with propagation delays; the hold constraint with contamination delays, which does not involve the period; filler gates to fix hold; skew makes the downstream register's windows look larger), T4 (setup and hold windows; T > Tcq + Tlogic + Tsu; Tcq,cd + Tlogic,cd > Thold), W-FF and W-STA for background.
- **Passes:** check pass and a separate domain pass (timing and metastability). The check pass reads the page against the truth line "Slowing the clock never fixes a hold violation". The skew rows rest on M5 alone (T4 has no skew), with W-STA as background; the domain pass looks for a second free source on skew and hold.
- **Slug note:** this lesson owns `setup-and-hold`. The Static timing analysis lesson on the same checks takes a clearly different slug (for example `setup-and-hold-on-every-path`), defines no new term for setup time or hold time (C14), and links here.

### cft-07: How fast can it run? The critical path

- **Slug:** `critical-path`
- **Tagline:** The slowest path between two flip-flops sets the clock.
- **Level:** S. **Prerequisites:** dl-07, cft-06.
- **Objectives:**
  - O1 Compute the minimum clock period and the maximum frequency from the slowest flip-flop-to-flip-flop path.
  - O2 Trace which path is critical in a small circuit with several paths.
  - O3 Explain two ways to raise the maximum frequency (shorten the critical path; split it with a register) and what each costs.
- **Misconception:** "The clock period only has to cover the logic delay."
  Fix: it must also cover the launching flip-flop's clock-to-q and the
  capturing flip-flop's setup time.
- **Warm-up:** from cft-06: "Which check, setup or hold, can a longer clock
  period fix?" (setup).
- **Central picture:** three flip-flop-to-flip-flop paths with logic delays of
  1.2, 2.6 and 0.8 ns; the stepper adds clock-to-q, logic and setup on each,
  and the longest is marked critical. Predict: "which path sets the clock?"
  (the 2.6 ns path).
- **Drawn by:** no drawer needed: a stepper over a stored table of the three
  paths and their sums.
- **Kit:** `stepper`, `quiz`.
- **Stops:**
  1. Every path must fit in one period.
  2. Minimum period and maximum frequency.
  3. Finding the critical path.
  4. An adder on the critical path.
  5. Faster: shorter logic, or a register in the middle.
  6. Hold does not limit the frequency.
- **Worked example (teaching model, not a real process):** clock-to-q 0.3 ns,
  setup 0.2 ns. Tmin = 0.3 + 2.6 + 0.2 = 3.1 ns, so fmax = 1 / 3.1 ns, about
  322.6 MHz. The 2.6 ns path is an 8-bit ripple-carry adder whose carry passes
  8 stages of 0.3 ns (2.4 ns) plus 0.2 ns of other logic. Split it into two
  halves of 1.3 ns with a register between: Tmin = 0.3 + 1.3 + 0.2 = 1.8 ns,
  about 555.6 MHz, and each sum now takes two cycles instead of one.
- **Try it:** the stepper holds three stored versions of the critical path
  (2.6, 2.0 and 1.3 ns) with the readouts 3.1 ns and about 322.6 MHz, 2.5 ns
  and 400 MHz, 1.8 ns and about 555.6 MHz.
- **Check yourself:**
  1. (O1) Paths of 2.0, 3.5 and 1.5 ns; clock-to-q 0.25 ns; setup 0.25 ns. Tmin and fmax? Answer: 4.0 ns, 250 MHz.
  2. (O1, misconception) Logic delay 3 ns, clock-to-q 0.5 ns, setup 0.5 ns. Can it run at 333 MHz (a 3 ns period)? Answer: no; it needs 4 ns, so 250 MHz at most.
  3. (O2) Path A has one 1.1 ns block; path B has blocks of 0.9 and 0.7 ns in series; path C one 1.4 ns block. Which is critical? Answer: B (1.6 ns).
  4. (O3) A 4 ns path is split into two 2 ns halves; clock-to-q plus setup is 0.5 ns. What happens to Tmin, and what does it cost? Answer: from 4.5 ns to 2.5 ns; one more register and one more cycle before each result appears.
  5. (two lessons back: cft-05) Paths through 2, 3 and 5 gates of 1 ns each: what is the contamination delay? Answer: 2 ns.
- **Terms:** critical path, minimum clock period, maximum clock frequency, pipeline register, latency.
- **Recorded run:** none. The page shows arithmetic and stored stepper states, no waveform.
- **Simplified model:** "Simplified model: one fixed delay per path and a perfect clock with no skew or jitter."
- **Go deeper:** skew in the period check (the formula from cft-06); faster adders on the critical path (carry-lookahead, dl-07 Go deeper); pipelining's trade-off of throughput against latency (M8).
- **Sources:** M5 (the period must cover the register's propagation delay, the logic's and the setup time), T4 (minimum period T > Tcq + Tlogic + Tsu), M8 (the carry chain as the critical path; pipelining as a trade-off), W-STA for background (critical path as the longest path).
- **Passes:** check pass and a separate domain pass (timing).

### cft-08: Registers, counters and shift registers

- **Slug:** `registers-and-counters`
- **Tagline:** Flip-flops in a row: storing a word, counting, and moving bits along.
- **Level:** S. **Prerequisites:** dl-01, dl-06, dl-07, cft-03.
- **Objectives:**
  - O1 Trace an n-bit register with a load enable through several clock edges.
  - O2 Predict the next values of a synchronous binary counter, including the wrap from all ones to zero, and the passing false values of a ripple counter.
  - O3 Trace bits entering a serial-in, parallel-out shift register edge by edge.
- **Misconception:** "In a shift register, a new bit races through every stage
  on one clock edge." Fix: every stage copies its neighbour's old value at the
  edge; the neighbour's new value appears only after clock-to-q, too late for
  that edge, so a bit moves one stage per edge.
- **Warm-up:** from cft-03: "In a rising-edge master-slave flip-flop, which
  latch is open while the clock is high?" (the slave).
- **Central picture:** a 4-bit shift register as a `bits` row, stepping edge by
  edge as 1, 0, 1, 1 enter, with the waveform (`wave`) of the recorded run
  below. Predict: "after the first edge, which stages hold the new 1?" (only the
  first).
- **Drawn by:** `bits` and `wave`.
- **Kit:** `bits`, `wave`, `quiz`.
- **Stops:**
  1. A register: n flip-flops on one clock, and a load enable (a multiplexer in front of each D).
  2. A synchronous counter: a register and an adder that adds one.
  3. A ripple counter, and the false counts it shows on the way.
  4. Shift registers: one stage per edge.
  5. Serial to parallel, and back.
- **Worked example:** shift left, new bit into bit 0, starting at 0000, inputs
  1, 0, 1, 1: 0001, 0010, 0101, 1011. A 4-bit synchronous counter from 1101:
  1110, 1111, 0000. A ripple counter going from 0111 to 1000 passes 0110, 0100
  and 0000 for a moment, because each bit toggles only after the bit below it
  falls.
- **Try it:** choose one of three stored input sequences for the shift
  register and step it; then step the counter run past 1111.
- **Check yourself:**
  1. (O1) A 4-bit register holds 0110. At an edge its load enable is 0 and D = 1010. What does it hold after? Answer: 0110.
  2. (O2) A 3-bit synchronous counter at 110 sees three edges. Value? Answer: 111, 000, 001: it holds 001.
  3. (O2) A ripple counter goes from 0011 to 0100. Which false values flash by? Answer: 0010, then 0000.
  4. (O3, misconception) A 4-bit left-shift register at 0000 gets input 1 at the first edge and 0 at the second. Value after the second edge? Answer: 0010; the 1 moved one stage per edge.
  5. (O3) Inputs 1, 1, 0, 1 into the same register from 0000: value after four edges? Answer: 1101.
  6. (two lessons back: cft-06) A direct wire joins two flip-flops: shortest clock-to-q 0.2 ns, hold 0.05 ns, skew 0.1 ns. Does hold pass? Answer: yes; 0.2 ns against 0.15 ns, slack +0.05 ns.
- **Terms:** register, load enable, counter, ripple counter, shift register, serial-in parallel-out.
- **Recorded run:** yes. A 4-bit shift register, a 4-bit synchronous counter, and a 4-bit ripple counter with 1 ns per stage for the false counts; Icarus Verilog; `knowledge-src/registers-and-counters/`.
- **Simplified model:** "Simplified model: in the shift register and the synchronous counter, every flip-flop changes at the same instant, just after the edge; delays are shown only in the ripple counter run."
- **Go deeper:** the hold check is what keeps a shift register from racing (cft-06); ring and Johnson counters (K12); parallel-in serial-out for sending a word over one wire (K12).
- **Sources:** K11 (asynchronous and synchronous counters; ripple delays and false counts), K12 (serial-in serial-out; serial-in parallel-out; parallel-in serial-out), WB-R (registers share a common clock; counters), M5 (registers).
- **Passes:** check pass. No domain pass (the timing claim in Go deeper rests on cft-06's rows).

### cft-09: State machines: Moore and Mealy

- **Slug:** `moore-and-mealy`
- **Tagline:** A register, some logic and a diagram: two ways to build one detector.
- **Level:** S. **Prerequisites:** cft-03, cft-08.
- **Objectives:**
  - O1 Trace a state machine through an input sequence using its state diagram, cycle by cycle.
  - O2 Explain the difference between a Moore output (state only) and a Mealy output (state and present input), and predict which one responds first.
  - O3 Compute the number of flip-flops a machine with N states needs in binary encoding.
- **Misconception:** "Moore and Mealy machines give the same output at the
  same time; only the drawings differ." Fix: a Mealy output can change in the
  same cycle as its input, through logic; a Moore output waits for the state to
  change at the next edge.
- **Warm-up:** from cft-08: "A 3-bit counter holds 111. What does it hold after
  the next edge?" (000).
- **Central picture:** two state diagrams (`fsm`) for the same job, "output 1
  when the last two inputs were 1": Moore with 3 states (A, B, C; output 1 in
  C), Mealy with 2 states (S0, S1; output 1 on the arrow from S1 on input 1).
  Both step through the same inputs, with the recorded waveform below. Predict:
  "the third input is the second 1 in a row: which machine's output is 1 during
  this cycle?" (Mealy).
- **Drawn by:** `fsm` and `wave`.
- **Kit:** `fsm`, `wave`, `quiz`.
- **Stops:**
  1. A state machine: a state register, next-state logic and output logic.
  2. Drawing one: states, arrows and labels.
  3. Moore: the output is written in the state.
  4. Mealy: the output is written on the arrow.
  5. One job, built both ways.
  6. How many flip-flops: the smallest k with 2^k >= N.
- **Worked example:** inputs by cycle, c0 to c6: 0, 1, 1, 1, 0, 1, 1.
  Mealy: states S0, S0, S1, S1, S1, S0, S1; output 0, 0, 1, 1, 0, 0, 1 (high in
  c2, c3, c6). Moore: states A, A, B, C, C, A, B, then C in c7; output 0, 0, 0,
  1, 1, 0, 0, then 1 in c7 (high in c3, c4, c7). For these two detectors, the
  Moore output is the Mealy output one cycle later. Mealy needs 1 flip-flop (2 states), Moore 2 (3
  states).
- **Try it:** press input 0 or 1 for each cycle and watch both machines; the
  `fsm` component shows the next stored state for the pressed input.
- **Check yourself:**
  1. (O1) The Mealy detector starts in S0 and sees 1, then 1. Outputs? Answer: 0, then 1.
  2. (O2, misconception) Same inputs to these two detectors: whose output goes high first, and by how much? Answer: the Mealy detector's, one cycle earlier.
  3. (O3) How many flip-flops does a 5-state machine need in binary encoding? Answer: 3 (2^2 = 4 is too few).
  4. (O2) Why can a Mealy output glitch when its input glitches? Answer: it is computed by logic from the present input, so input changes reach it between edges.
  5. (O1) The Moore detector starts in A and sees 0, 1, 1. Which state is it in, and what is its output? Answer: A, then B, then C; output 1.
  6. (two lessons back: cft-07) Clock-to-q 0.2 ns, critical logic 2.3 ns, setup 0.5 ns. Tmin and fmax? Answer: 3.0 ns, about 333 MHz.
- **Terms:** state machine, state diagram, next-state logic, Moore machine, Mealy machine, state encoding, binary encoding.
- **Recorded run:** yes. Both detectors on one clock, driven by 0, 1, 1, 1, 0, 1, 1; Icarus Verilog; `knowledge-src/moore-and-mealy/`. The test checks that the VCD shows the Mealy output high in cycles 2, 3 and 6 and the Moore output in 3, 4 and 7.
- **Simplified model:** "Simplified model: no delay. The Mealy output is shown for an input held steady through the cycle."
- **Go deeper:** one-hot encoding (one flip-flop per state); merging equivalent states (M6); registering a Mealy output to remove its path from input to output, which makes it behave like a Moore output one cycle later; the reset state. Coding a state machine in RTL is the course "State machines in RTL".
- **Sources:** M6 (state transition diagrams; Moore and Mealy; outputs on transitions after a slash; equivalent states), K11 (finite state machines), WB-F (Moore and Mealy definitions).
- **Passes:** check pass, read against the design trap list (a Mealy output can change in the same cycle as its input). No domain pass.

## Words defined in this course

Each term is defined once, in the lesson listed (C14). Terms from Digital logic
(for example "carry out", "multiplexer", "ripple-carry adder") are used here,
not redefined.

| Lesson | Terms |
|---|---|
| cft-01 | combinational logic, sequential logic, state, feedback, S-R latch |
| cft-02 | enable, D latch, transparent, level-sensitive |
| cft-03 | flip-flop, D flip-flop, rising edge, edge-triggered, master-slave flip-flop, clock-to-q delay |
| cft-04 | clock, clock period, clock frequency, duty cycle, synchronous circuit, clock skew |
| cft-05 | propagation delay, contamination delay, glitch, hazard, consensus term |
| cft-06 | setup time, hold time, slack, setup violation, hold violation, metastability (defined in Go deeper; the Clock domain crossing lesson links to it and does not redefine it) |
| cft-07 | critical path, minimum clock period, maximum clock frequency, pipeline register, latency |
| cft-08 | register, load enable, counter, ripple counter, shift register, serial-in parallel-out |
| cft-09 | state machine, state diagram, next-state logic, Moore machine, Mealy machine, state encoding |

"Latch" alone is defined by cft-01's "S-R latch" and cft-02's "D latch"; the
glossary may need one plain "latch" entry, which cft-02 owns.

## Open questions and decisions

The owner seat read both blueprints for gate G3 on 2026-12-07 (an agent
check) and accepted them with required changes, which this version carries.

1. Independent sources for timing: the setup, hold and glitch rows rest on MIT
   6.004 and MIT 6.111, with Wikipedia as background.
   Decided 2026-12-07 by the design-architect seat: they are independent (6.004
   Spring 2017 and 6.111 Spring 2006 have different instructors, and 6.111 L4
   draws on different textbooks), so no third source is needed before merge.
   Caveat: T4 does not mention skew, so the skew rows rest on M5 alone, with
   W-STA as background; the cft-06 domain pass looks for a second free source
   on skew and hold.
2. Skew as the cause of the hold failure, taught in the main body of cft-04.
   Decided 2026-12-07 by the design-architect seat: confirmed. Skew is defined
   in cft-04 stop 5 and used in cft-06. A hold failure without skew needs a
   clock-to-q shorter than the hold time, which reads as unrealistic; a short
   path plus skew is the real case, and "reduce the skew" is the second fix.
   cft-06 says that skew is half the cause and a path faster than hold time
   plus skew is the other half.
3. cft-06's picture against C17.
   Decided 2026-12-07 by the design-architect seat: accepted, with two labels.
   The arrival times come from recorded runs at every period shown (2.0, 2.5
   and 4.0 ns). The windows are labelled "The check, drawn from the stored
   numbers; not simulated behaviour". Any picture of a failing capture or a
   metastable output is labelled "Drawn to explain; not a simulation run".
4. Metastability appears only in cft-06's Go deeper, in words; the course
   "Clock domain crossing" teaches it in full.
   Decided 2026-12-07 by the design-architect seat: cft-06 keeps the
   definition of metastability in Go deeper, because a learner meets it there
   first and the lesson has the timing domain pass. The Clock domain crossing
   lesson links to it and does not redefine it (C14).
5. The slug `setup-and-hold` sits close to the Static timing analysis lesson
   "Setup and hold, two checks".
   Decided 2026-12-07 by the design-architect seat: cft-06 keeps
   `setup-and-hold`. The Static timing analysis lesson takes a clearly
   different slug (for example `setup-and-hold-on-every-path`), defines no new
   term for setup time or hold time (C14) and links to cft-06. The
   foundational lesson owns the plain name.
6. "Two lessons back" for cft-01 and cft-02 reaches into Digital logic (dl-07,
   dl-08).
   Decided 2026-12-07 by the design-architect seat: kept. The question follows
   the suggested route across the course boundary, where forgetting happens;
   warm-ups follow the prerequisite rule. cft-02 question 5 now needs only the
   overflow idea from dl-02, not the flag letter V.
7. Verilog on these pages.
   Decided 2026-12-07 by the design-architect seat: no code on either course's
   pages, in the main body or in Go deeper. Recorded-run sources stay in
   `knowledge-src/<slug>/`, and each fact-check file names them.

## Gaps and planned drawers

**Drawers.** Every picture is drawn at build time by `scripts/knowledge_draw.py`
(C10). The drawers below do not exist yet. Each lands in its own pull request
(C9, C10), and a lesson whose picture needs one does not start until it merges:

| Drawer | What it draws | Lessons that need it |
|---|---|---|
| `gate` | one gate symbol | dl-03 (Digital logic) |
| `fsm` | a state diagram | the lesson drawn by `fsm` (line 644 above) |
| `circuit` | a few gates laid out from a small netlist, evaluated by the same Python reference as the truth tables | eight lessons across both courses: dl-03 (later, for its worked example's circuit), dl-04, dl-06, dl-07, dl-08, cft-01, cft-05, cft-06 |
| `kmap` | a K-map from truth table data, every cell checked against the table | dl-05 (Digital logic) |
| `wheel` | the n-bit number wheel, using `from_bits` for both readings | dl-02 (Digital logic) |
| window overlay on `wave` | the setup and hold windows over a recorded waveform, labelled as the check | cft-06 |

The lessons of this course whose pictures use only existing drawers (`wave`,
`bits`, or a stepper over a stored table) are cft-02, cft-03, cft-04,
cft-07, cft-08 and cft-09.

## Proposed catalog file

To be applied to `scripts/knowledge_catalog/clocks-flip-flops-and-timing.toml`
after W0-1 merges. This block has not been validated by any committed check; it
must be validated when it is applied. The cross-course prerequisites (dl-01,
dl-03, dl-04, dl-06, dl-07) are intended to come earlier in the suggested route.

```toml
title = "Clocks, flip-flops and timing"
level = "S"
tagline = "How chips remember, keep in step, and how fast they can run."
outcomes = "explain how feedback stores a bit, trace latches and flip-flops through a waveform, check a path for setup and hold and fix each failure the right way, compute a maximum clock frequency, and step a Moore and a Mealy machine through an input sequence."

lessons = [
  {id = "cft-01", slug = "why-circuits-need-memory", title = "Why circuits need memory", level = "S", status = "planned", tagline = "Same input, different answer: the circuit has to remember.", prerequisites = ["dl-03"], kit = ["gates", "stepper", "quiz"]},
  {id = "cft-02", slug = "latches", title = "Latches", level = "S", status = "planned", tagline = "A door that stays open while the enable is high.", prerequisites = ["cft-01"], kit = ["gates", "wave", "quiz"]},
  {id = "cft-03", slug = "flip-flops", title = "Flip-flops: the edge matters", level = "S", status = "planned", tagline = "Two latches back to back, and a copy taken only at the edge.", prerequisites = ["cft-02"], kit = ["wave", "stepper", "quiz"]},
  {id = "cft-04", slug = "clock-signal", title = "The clock", level = "S", status = "planned", tagline = "Period, frequency and edges: the beat every flip-flop follows.", prerequisites = ["cft-03"], kit = ["wave", "quiz"]},
  {id = "cft-05", slug = "delay-and-glitches", title = "Delay and glitches", level = "S", status = "planned", tagline = "Gates take time, so outputs can wobble before they settle.", prerequisites = ["dl-03", "dl-04", "cft-04"], kit = ["gates", "wave", "quiz"]},
  {id = "cft-06", slug = "setup-and-hold", title = "Setup time and hold time", level = "S", status = "planned", tagline = "Two checks around every clock edge, and two different fixes.", prerequisites = ["cft-03", "cft-05"], kit = ["wave", "stepper", "quiz"]},
  {id = "cft-07", slug = "critical-path", title = "How fast can it run? The critical path", level = "S", status = "planned", tagline = "The slowest path between two flip-flops sets the clock.", prerequisites = ["dl-07", "cft-06"], kit = ["stepper", "quiz"]},
  {id = "cft-08", slug = "registers-and-counters", title = "Registers, counters and shift registers", level = "S", status = "planned", tagline = "Flip-flops in a row: storing a word, counting, and moving bits along.", prerequisites = ["dl-01", "dl-06", "dl-07", "cft-03"], kit = ["bits", "wave", "quiz"]},
  {id = "cft-09", slug = "moore-and-mealy", title = "State machines: Moore and Mealy", level = "S", status = "planned", tagline = "A register, some logic and a diagram: two ways to build one detector.", prerequisites = ["cft-03", "cft-08"], kit = ["fsm", "wave", "quiz"]},
]
```
