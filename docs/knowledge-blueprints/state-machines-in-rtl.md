# Blueprint: State machines in RTL

Course slug: `state-machines-in-rtl`. Track: Chip design (Designing). Level:
For students. Planned lessons: 4. Wave 2 (council record 2026-12-07, C23).
Owner seat for gate G3: design-architect.
Written 2026-12-07 by the blueprint writer (agent) from the council record's
curriculum map and the seats' positions. Read by the owner seat
(design-architect, agent check) on 2026-12-07; its required changes are
applied.

The course turns cft-09's state diagrams into SystemVerilog that lints and
simulates, and redefines none of cft-09's, dl-05's, dl-06's or the Verilog
course's terms.

Every bench whose run is drawn by `wave` (fsm-01 to fsm-04) uses
`` `timescale 1ns/1ns ``, so the drawer labels times in nanoseconds. No worked
example needs a time finer than 1 ns.

## Course outcomes

After this course a learner will be able to: trace a state machine's
SystemVerilog through a waveform, compute what binary, Gray and one-hot
encodings cost, compute the states of a sequence detector from a bit pattern,
and explain how a serial receiver finds and samples each bit.

Catalog `outcomes`: the same sentence (see the catalog block).

## Who it is for, and before this

For students who have finished Clocks, flip-flops and timing and the Verilog
course, or know the same ground.

Before this: cft-08 (shift registers, counters), cft-09 (Moore and Mealy),
rtl-02 (modules), rtl-03 (always_comb, the accidental latch), rtl-04
(always_ff, nonblocking), rtl-05 (resets), rtl-09 (a first testbench and
waveform); dl-05 (Gray code) and dl-06 (one-hot) for fsm-02.

## Suggested order and prerequisite graph

Order fsm-01 to fsm-04, after rtl-10. Every edge points earlier in the route:

```
fsm-01 Coding a state machine  <- cft-09, rtl-02, rtl-03, rtl-04, rtl-05, rtl-09
fsm-02 State encoding          <- dl-05, dl-06, fsm-01
fsm-03 A sequence detector     <- fsm-01, fsm-02
fsm-04 A serial receiver       <- cft-08, fsm-01, fsm-03
```

Warm-ups retrieve from a prerequisite. "Two lessons back" follows the route
(C8): fsm-01's question retrieves rtl-09 O1 and fsm-02's retrieves rtl-10 O1;
fsm-03 and fsm-04 retrieve fsm-01 and fsm-02.

## Total time

About 13 minutes per lesson, so about 50 minutes, plus about 15 for the
whole-course check. Pages show the computed "About N minutes".

## Whole-course check (course page, 10 questions)

New numbers; no item repeats a lesson question.

1. (fsm-01) Edges at 40 and 50 ns; an input changes at 47 ns. When can `next`
   change, and `state`? Answer: `next` (logic) at 47 ns in the zero-delay
   model; `state` (register) at the 50 ns edge.
2. (fsm-01) The crossing gets a state PAUSE between ENDING and GO, left on
   `tick`. What changes? Answer: the enum (3 bits for 5 states) and the
   next-state case; the always_ff block and outputs stay.
3. (fsm-02) Flip-flops for 11 states in binary, Gray, one-hot? Answer: 2^3 = 8
   is too few, so 4, 4 and 11.
4. (fsm-02) Illegal codes for those 11 states, binary and one-hot? Answer:
   16 - 11 = 5; 2^11 - 11 = 2037.
5. (fsm-02) An 8-state machine steps 0 to 7 and back to 0. State bits flipped
   per round, binary and Gray? Answer: 1+2+1+3+1+2+1+3 = 14; Gray 8.
6. (fsm-02) A log says a 3-state machine was recoded to one-hot. Flip-flops
   now, and does its simulated output change? Answer: 3 instead of 2; no.
7. (fsm-03) A Moore 0110 detector with overlap: states, and where does a 1
   after a detection lead? Answer: 5; state "01", the start of a new match.
8. (fsm-03) Inputs 1, 1, 0, 1, 1, 0, 1, 1, 0, 1 to the 1101 detectors.
   Detections with and without overlap? Answer: matches start at inputs 1, 4
   and 7: 3 with overlap; 2 without (1 and 7 share no bits).
9. (fsm-04) 16 clocks per bit, mid-bit sampling, clock 0 the edge that first
   sees the line low. When are data bit 3 and the stop bit (after 8 data bits)
   sampled? Answer: bit k at 8 + 16(k + 1): 72; the stop bit, the tenth bit,
   at 8 + 16 x 9 = 152.
10. (fsm-04) Teaching model: 50 MHz clock, 1 Mbit/s. Clocks per bit, and the
    line levels for 0x4D? Answer: 50. 0x4D = 0100 1101, least significant
    bit first: 0, then 1, 0, 1, 1, 0, 0, 1, 0, then 1.

## Coverage check against the GATE syllabus (planning only, never on pages)

Read 2026-12-07: GATE 2026 EC, Section 5 "Digital Circuits" (G1). No tags on
pages (C29). The syllabus names no hardware language.

| Syllabus topic | Covered by | Notes |
|---|---|---|
| EC: finite state machines | fsm-01 to fsm-04 | Diagrams and Moore/Mealy are cft-09. |
| EC: counters, shift registers | fsm-04 (used) | Taught in cft-08. |
| EC: code converters | fsm-02 (partial) | Gray state codes; no converter circuit. |
| EC: data-path and control unit | fsm-04 (partial) | Full topic in How a processor works. |

## Sources

All opened 2026-12-07 with WebFetch, free, no login; "pdftotext" marks PDFs
whose text was read from the same URL with `pdftotext`. Cited, never copied.

| Id | Source | Access | Licence |
|---|---|---|---|
| M6 | MIT OCW 6.004 (Spring 2017), 6.1 "Finite State Machines" (state bits; encoding and logic; unused codes), https://ocw.mit.edu/courses/6-004-computation-structures-spring-2017/pages/c6/c6s1/ | free | CC BY-NC-SA 4.0 |
| T6 | MIT OCW 6.111 (Spring 2006), L6 "FSMs and Synchronization" (three blocks; default next state; output glitches; registered outputs; asynchronous inputs), https://ocw.mit.edu/courses/6-111-introductory-digital-systems-laboratory-spring-2006/42a54faab45fe61591730e7846643cc9_l6_fsm.pdf | free; pdftotext | CC BY-NC-SA 4.0 |
| EC9 | Ed Casas, ELEX 7660 (2017), lecture 9 "State Machine Design" (always_comb; one-hot; Gray counters; sequence detectors), https://people.ece.ubc.ca/~edc/7660.jan2017/lectures/lec9.pdf | free; pdftotext | not stated |
| SM | Sutherland and Mills, "Synthesizing SystemVerilog", SNUG Silicon Valley 2013, 2.6.1 enumerated types (base type `int`), 5.4.2 unique case, https://sutherland-hdl.com/papers/2013-SNUG-SV_Synthesizable-SystemVerilog_paper.pdf | free; pdftotext; link and cite only, for language semantics only (its tool statements are 2012 tools) | not stated |
| CR | Cornell ECE 5745, "Verilog Usage Rules", rev. 2021-03-04 (enum with an explicit `logic [$clog2(N)-1:0]` base type), https://www.csl.cornell.edu/courses/ece5745/handouts/ece5745-verilog-rules.pdf | free; pdftotext | not stated |
| Y1 | Yosys documentation, "FSM handling" (fsm_detect conditions, recode to one-hot, `fsm_encoding = "none"`), https://yosyshq.readthedocs.io/projects/yosys/en/latest/using_yosys/synthesis/fsm.html | free | not stated |
| B373 | Prabal Dutta, EECS 373 notes "Serial Busses", 2015 (no shared clock; mid-bit sampling; oversampling; drift), https://people.eecs.berkeley.edu/~prabal/teaching/eecs373/notes/Serial-Notes.pdf | free; pdftotext | not stated |
| W-UART | Wikipedia, "Universal asynchronous receiver-transmitter", https://en.wikipedia.org/w/index.php?title=Universal_asynchronous_receiver-transmitter&oldid=1387643915 | background only | CC BY-SA 4.0 |
| W-GRAY | Wikipedia, "Gray code", https://en.wikipedia.org/w/index.php?title=Gray_code&oldid=1390039053 | background only | CC BY-SA 4.0 |
| G1 | GATE 2026 EC syllabus, https://gate2026.iitg.ac.in/doc/GATE2026_Syllabus/EC_2026_Syllabus.pdf | free; pdftotext | coverage only |

Opened, now not cited: Yosys fsm command reference (Y1 covers it) and Wikipedia
"One-hot" (revision 1385907485). Not cited: Cummings SNUG 2003 FSM paper (redirects to a login library, C18);
UW CSE 370 encoding slides (login); Analog Devices UART article (no answer);
Cornell ECE 2300 FSM handout and Microchip SAMA5D29 receiver page (opened, not
useful). Opened and dropped: Texas Instruments, KeyStone UART User Guide
(SPRUGP1); ti.com's Terms of Use (effective 2025-03-27, section 4) forbid data
mining, robots and similar scraping or extraction methods, so it is not cited
(quoting rule, KNOWLEDGE_RULES.md section 6).

## Lesson rows

### fsm-01: Coding a state machine

- **Slug:** `coding-a-state-machine`
- **Tagline:** Three parts, two blocks: a state diagram turned into code.
- **Level:** S. **Prerequisites:** cft-09, rtl-02, rtl-03, rtl-04, rtl-05, rtl-09.
- **Objectives:**
  - O1 Trace a two-block state machine's code through an input sequence, cycle by cycle.
  - O2 Explain which lines become the state register, the next-state logic and the output logic.
  - O3 Predict when `next` and `state` change after an input changes between clock edges.
- **Misconception:** "The state changes as soon as an input changes." Fix:
  `next` is logic and follows the inputs at once; `state` is a register and
  takes `next` only at the rising edge.
- **Warm-up:** none (lesson 1).
- **Central picture:** a crossing controller, states GO, STOPPING, WALK,
  ENDING, inputs `req` and `tick`, Moore outputs `go` and `walk`: its diagram
  (`fsm`) beside its code, and the recorded waveform (`wave`) of clk, req,
  tick, next, state, go, walk. Predict: "req rises at 22 ns, between the edges
  at 20 and 30 ns. When do `next` and `state` change?" (22 ns, 30 ns).
- **Drawn by:** `fsm` and `wave`.
- **Kit:** `fsm`, `wave`, `quiz`.
- **Stops:**
  1. From diagram to code: `typedef enum logic [1:0]` names the states and
     gives them a width. Without a width an enum is a 32-bit `int` (SM 2.6.1);
     CR writes the width as `$clog2(N)`.
  2. The state register: one always_ff block with an asynchronous active-low
     `rst_n` (rtl-05; the course's choice for every snippet).
  3. Next-state logic: always_comb, `next = state` first, then a case.
  4. Outputs decoded from the state.
  5. Reading the run: `next` moves with the inputs, `state` at the edge.
- **Worked example (the recorded stimulus):** 10 ns clock, edges at 10, 20,
  30 ns and on; reset to GO. `req` is 1 from 22 to 32 ns; `tick` from 42 to
  52, 62 to 72 and 82 to 92 ns. `state`: STOPPING at 30 ns, WALK at 50,
  ENDING at 70, GO at 90. `go` is 1 before 30 and from 90; `walk` from 50 to
  70. `next` shows STOPPING from 22 ns, 8 ns before `state`. From 50 to
  52 ns `next` shows ENDING, because tick is still 1 just after the edge; the
  page says so beside the waveform (the 60 ns edge sees tick = 0).
- **Code:** the whole `crossing.sv` (about 30 lines).
- **Try it:** three stored runs of req.
- **Check yourself:**
  1. (O1) In GO; req = 1 in the first cycle; tick = 1 in every cycle. States after four edges? Answer: STOPPING, WALK, ENDING, GO.
  2. (O2) Which block becomes flip-flops? Answer: the always_ff block; the rest is logic.
  3. (O3, misconception) Edges at 60 and 70 ns; req rises at 63 ns in GO. When does `state` leave GO? Answer: 70 ns; `next` changes at 63.
  4. (O2) Why does always_comb start with `next = state`? Answer: every path then assigns `next`, so no latch, and "stay" needs no line per state.
  5. (two lessons back: rtl-09) Which part of a first testbench becomes hardware? Answer: none; it drives and watches in simulation only.
- **Terms:** enumerated type, two-block style.
- **Recorded run:** yes. `crossing.sv` and a bench; Verilator `--lint-only -Wall`, Icarus `-g2012`; `knowledge-src/coding-a-state-machine/`; the test checks `next` at 22 ns and the state changes. The `fsm` spec's `sequence` is the recorded stimulus sampled at each rising edge. A test checks that the drawer's state for every clock equals the state in the VCD at that edge.
- **Simplified model:** "Simplified model: no gate delays, so `next` changes the instant an input does."
- **Go deeper:** one block or three (T6); `unique case` (SM).
- **Sources:** T6, SM, EC9, CR.
- **Passes:** check pass with the design trap list (enum state type, default branch, no latch). No domain pass.

### fsm-02: State encoding: binary, one-hot, Gray

- **Slug:** `state-encoding`
- **Tagline:** Same machine, different bits: what each encoding costs.
- **Level:** S. **Prerequisites:** dl-05, dl-06, fsm-01.
- **Objectives:**
  - O1 Compute the flip-flops and illegal codes for N states in binary, Gray and one-hot encoding.
  - O2 Trace which state bits change on each transition under each encoding.
  - O3 Explain why a new encoding leaves the outputs unchanged cycle by cycle, and why a synthesis tool may pick its own.
- **Misconception:** "Changing the state encoding changes what the machine
  does." Fix: three recorded runs of the crossing controller, one per
  encoding, have identical `go` and `walk`; only the state bits, the flip-flop
  count and the logic differ.
- **Warm-up:** none (lesson 2).
- **Central picture:** the three runs stacked (`wave`, state shown as its bits)
  and a stepper over a stored table of transitions, codes and flipped bits.
  Predict: "with one-hot codes, does `walk` rise in the same cycle?" (yes).
- **Drawn by:** `wave`; the table is stored stepper states.
- **Kit:** `wave`, `stepper`, `quiz`.
- **Stops:**
  1. Binary: ceil(log2 N) flip-flops.
  2. Gray: the same count, neighbours in the cycle one bit apart.
  3. One-hot: one flip-flop per state; one bit tells the state.
  4. Illegal states, and a default branch back to reset in the RTL. A tool
     that re-encodes may not keep it (Go deeper).
  5. Same outputs, different bits.
  6. The tool may re-encode: a Yosys run turns 2 bits into 4.
- **Worked example:** binary 00, 01, 10, 11; Gray 00, 01, 11, 10; one-hot
  0001, 0010, 0100, 1000. Bits flipped per round: 1+2+1+2 = 6, 4, 2 x 4 = 8.
  Flip-flops 2, 2, 4. Illegal codes 0, 0, 16 - 4 = 12. The recorded Yosys log
  reports the "auto" encoding mapped to one-hot: 4 state bits.
- **Try it:** step one round per encoding.
- **Check yourself:**
  1. (O1) 6 states: flip-flops and illegal codes in binary and one-hot? Answer: 3 and 2; 6 and 58.
  2. (O2) Gray codes 00, 01, 11, 10 for A, B, C, D; the machine jumps A to C. Bits changed? Answer: 2; one bit only between code neighbours.
  3. (O3, misconception) The crossing in binary and in one-hot, same inputs. Does `walk` rise in the same cycle? Answer: yes.
  4. (O2) One-hot: bits changed on a move between two states? Answer: 2, one falls and one rises.
  5. (O3) A log reports the 4-state crossing recoded to one-hot. Flip-flops now? Answer: 4, with the same outputs.
  6. (two lessons back: rtl-10) Lint warns that `next` is not assigned on every path of an always_comb block. What would synthesis build? Answer: a latch (some tools stop with an error inside `always_comb`); assign `next` first, then branch.
- **Terms:** Gray encoding (its definition names dl-05's Gray code), illegal state. "Binary encoding" is cft-09's.
- **Recorded run:** yes. Three copies of `crossing.sv` differing only in enum values, the fsm-01 bench, and a Yosys step (`proc; opt_clean; fsm`); Yosys `synth` and `write_verilog` of the one-hot copy with and without `(* fsm_encoding = "none" *)`, and an Icarus bench that sets the netlist's `state` to 0000 and 0011; `knowledge-src/state-encoding/`. The test checks identical outputs in all three RTL runs.
- **Simplified model:** "Simplified model: the waveforms show behaviour; the logic each encoding needs is not drawn."
- **Go deeper:** outputs can glitch while several state bits change (T6, W-GRAY background); one-hot in FPGAs, "almost one-hot" (EC9); in the recorded Yosys run, the re-encoded one-hot machine stays in 0000 forever, and from 0011 it cycles without recovering (0011 and 1100 in turn, `go` and `walk` both 1 every other edge). Marking the state register `(* fsm_encoding = "none" *)` (Y1) keeps the default branch: from 0000 or 0011 it returns to GO at the next edge. This is what this tool did in this run, never a general law.
- **Sources:** M6, EC9, Y1, T6.
- **Passes:** check pass with the design trap list (tools may re-encode; Gray helps only along its order). No domain pass.

### fsm-03: Worked example: a sequence detector

- **Slug:** `sequence-detector`
- **Tagline:** One state for each part of the pattern matched so far.
- **Level:** S. **Prerequisites:** fsm-01, fsm-02.
- **Objectives:**
  - O1 Compute the states of a Moore detector for a bit pattern, one per prefix matched.
  - O2 Trace an overlapping and a non-overlapping detector through an input sequence and predict each output.
  - O3 Explain where a detector goes after a wrong bit: to the longest part of the pattern still matched.
- **Misconception:** "After a wrong bit, the detector starts again from
  nothing." Fix: in the 1101 detector a third 1 after 11 still leaves 11, so
  it stays in S11.
- **Warm-up:** from fsm-02: "Flip-flops for 5 states in binary?" (3).
- **Central picture:** the 1101 Moore detector (`fsm`: S0, S1, S11, S110,
  S1101) stepped through 1, 1, 0, 1, 1, 0, 1, 0, with the recorded waveform
  (`wave`) of x and both `found` outputs. Predict: "after the first find the
  input goes on 1, 0, 1. Does each detector fire again?" (overlapping yes).
- **Drawn by:** `fsm` and `wave`.
- **Kit:** `fsm`, `wave`, `quiz`.
- **Stops:**
  1. One state per prefix.
  2. The wrong bit: fall back to the longest prefix still matched.
  3. Overlap or not: the arrow out of S1101 on a 1.
  4. The code and the bench.
  5. Outputs: decoded from the state (can glitch briefly while several state
     bits change, cft-05), or registered (changes only at the edge).
- **Worked example:** inputs c0 to c7. Overlapping: S1, S11, S110, S1101, S11,
  S110, S1101, S0; `found` high in c4 and c7. Non-overlapping (S1101 on 1 to
  S1): S1, S11, S110, S1101, S1, S0, S1, S0; `found` in c4 only. The two
  matches share the 1 at c3.
- **Code:** the whole `det.sv` (5 enum labels, a parameter `OVERLAP`).
- **Try it:** three stored sequences, each through both detectors.
- **Check yourself:**
  1. (O1) States of a Moore detector for 101? Answer: 4: nothing, 1, 10, 101.
  2. (O2) Overlapping 1101 detector, inputs 1, 1, 1, 0, 1, 0. When is `found` high? Answer: in the cycle after the fifth input.
  3. (O3, misconception) In S11 the input is 1. Next state? Answer: S11.
  4. (O2) Inputs 1, 0, 1, 1, 0, 1, 1, 0, 1: detections with and without overlap? Answer: 2 and 1.
  5. (O2) Why does `found` rise a cycle after the match's last input? Answer: it is decoded from the state, which changes at the next edge.
  6. (two lessons back: fsm-01) An input changes 3 ns after an edge; period 10 ns. When does `state` take the new `next`? Answer: at the next edge, 7 ns later.
- **Terms:** sequence detector, overlapping detection, registered output.
- **Recorded run:** yes. Both detectors, three sequences; Verilator lint, Icarus; `knowledge-src/sequence-detector/`. The `fsm` spec's `sequence` is the recorded stimulus sampled at each rising edge. A test checks that the drawer's state for every clock equals the state in the VCD at that edge.
- **Simplified model:** "Simplified model: zero delay; the input is held steady through each cycle."
- **Go deeper:** a shift register and a compare as another detector (EC9); a Mealy version fires a cycle earlier (cft-09, T6).
- **Sources:** EC9, T6, M6.
- **Passes:** check pass with the design trap list. No domain pass.

### fsm-04: Worked example: a serial receiver

- **Slug:** `serial-receiver`
- **Tagline:** No clock on the wire: count from the start bit, sample in the middle.
- **Level:** S. **Prerequisites:** cft-08, fsm-01, fsm-03.
- **Objectives:**
  - O1 Compute the clocks at which a receiver checks the start bit and samples each data bit.
  - O2 Trace the receiver's state, bit counter and shift register through one frame.
  - O3 Explain why the receiver counts clocks from the start edge, and what it does on a false start and a bad stop bit.
- **Misconception:** "The receiver reads a new bit each time the line
  changes." Fix: equal bits make no change (for 0xB2 the line stays low 8
  clocks, start bit and bit 0); the receiver counts its own clocks from the
  start edge and samples mid-bit.
- **Warm-up:** from cft-08: "A 4-bit register shifts right, new bit into bit
  3. From 0000 it takes 1, then 0. Value?" (0100).
- **Central picture:** the receiver (`fsm`, Mealy: IDLE, START, DATA, STOP,
  WAIT_HIGH; inputs rx, sample point, last bit; arrow outputs `done` and
  `bad_stop`) and the recorded waveform (`wave`) of rx, state, counters, data,
  and `valid` and `frame_error`, the registers those arrows load one clock
  later, for 0xB2. Predict: "the line has been low since clock 0. What does the
  receiver take in at clock 6?" (0, bit 0).
- **Drawn by:** `fsm` and `wave`.
- **Kit:** `fsm`, `wave`, `quiz`.
- **Stops:**
  1. The frame: idle high, start 0, eight data bits least significant first,
     stop 1 (simplified for learning; both ends agree on it). Page wording:
     "this frame sends the least significant bit first; both ends must agree
     on how a frame is built (B373)".
  2. No shared clock: an agreed bit period, counted in the receiver's clocks.
  3. The middle: check the start half a bit in, then every bit period.
  4. The machine and its helpers: two counters and a shift register.
  5. Going wrong: a false start; a stop bit of 0.
- **Worked example (teaching model, 4 clocks per bit):** clock 0 is the first
  edge that sees rx low. Start checked at 2; bit k at 6 + 4k (bit 7 at 34);
  stop at 38, then `valid` with data 0xB2. 0xB2 arrives as 0, 1, 0, 0, 1, 1,
  0, 1; the register reads 0x00, 0x80, 0x40 after three bits. At 16 clocks per
  bit: start at 8, bit k at 24 + 16k.
- **Try it:** three stored runs: a good frame; a 1-clock low pulse (back to
  IDLE at clock 2); a stop bit of 0 (frame error, WAIT_HIGH until rx rises).
- **Check yourself:**
  1. (O1) 16 clocks per bit: when is bit 5 sampled? Answer: 24 + 80 = 104.
  2. (O2) The register shifts right from 0x00, new bit into bit 7; bits 0, 1, 0 of 0xB2 arrive. Value? Answer: 0x40.
  3. (O3, misconception) For 0xB2 the line is low from clock 0 to 7. Data bits in by clock 7? Answer: one, at clock 6.
  4. (O3) rx is low one clock, then high (4 clocks per bit). What happens? Answer: high at clock 2, so no start bit; back to IDLE.
  5. (O3) The stop bit reads 0. Why wait for rx high before IDLE? Answer: a low line in IDLE looks like a new start bit.
  6. (two lessons back: fsm-02) 5 states: flip-flops in binary and one-hot? Answer: 3 and 5.
- **Terms:** start bit, stop bit, bit period, oversampling, framing error.
- **Recorded run:** yes. `serial_rx.sv`, three runs; Verilator lint, Icarus; `knowledge-src/serial-receiver/`; the test checks samples at 6 + 4k and data 0xB2. The `fsm` spec's `sequence` is the recorded stimulus sampled at each rising edge. A test checks that the drawer's state for every clock equals the state in the VCD at that edge.
- **Simplified model:** "Simplified model: 4 clocks per bit (often 16); matched clocks; rx already in step with this clock; no parity bit."
- **Go deeper:** two flip-flops on rx, which is not timed to this clock (B373, T6; metastability is cft-06); mismatched clocks drift, and the last sample must stay within half a bit (B373); a majority of three samples (B373); this is how the serial port most chips have receives, named in plain words once, with no `<dfn>`; the full source in a fold.
- **Note for the builder:** `done` on the STOP to IDLE arrow loads the `valid` register, so `valid` rises one clock later; say so beside both pictures.
- **Sources:** B373 (no shared clock; mid-bit sampling; oversampling; drift); a second source, to be found and opened before the fact-check, for 16 samples per bit with the bit read at the eighth, least significant bit first, and a framing error followed by waiting for the line to go high; W-UART background.
- **Passes:** check pass, and a domain pass (clock domain crossing) on the Go deeper synchronizer note and on the Simplified model line "rx already in step with this clock".

## Words defined in this course

Each term is defined once, in the lesson listed (C14).

| Lesson | Terms |
|---|---|
| fsm-01 | enumerated type, two-block style |
| fsm-02 | Gray encoding, illegal state |
| fsm-03 | sequence detector, overlapping detection, registered output |
| fsm-04 | start bit, stop bit, bit period, oversampling, framing error |

Used, not redefined: cft-09's terms and binary encoding (cft-09, follow-up
F2); one-hot (dl-06); Gray code (dl-05); cft-08's terms; metastability
(cft-06); X (rtl-02); `always_comb` block and inferred latch (rtl-03);
`always_ff` block and nonblocking assignment (rtl-04); asynchronous reset and
active-low (rtl-05); testbench (rtl-09). UART, baud rate and parity bit are
ctt-04's; fsm-04's main body avoids them.

## Settled at G3 (design-architect, 2026-12-07)

1. RTL terms: confirmed against the RTL blueprint; no rtl lesson defines
   "enumerated type", so fsm-01 keeps it; binary encoding is cft-09's; X is
   rtl-02's.
2. fsm-04 defines start bit, stop bit, bit period, oversampling and framing
   error; ctt-04 links to them and owns UART, baud rate and parity bit.
3. Illegal-state recovery: no general claim; the run-scoped note (0000, 0011
   and 1100, `fsm_encoding = "none"`) is in fsm-02 Go deeper.
4. fsm-04 gets a clock domain crossing pass on its synchronizer note and the
   "rx already in step" line.
5. TI SPRUGP1 dropped under the quoting rule (ti.com Terms of Use forbid
   robots and scraping). Least significant bit first, 16x sampling and the
   framing error need a second source before the fact-check; W-UART stays
   background.
6. SM may be cited: link and cite only, for language semantics only.

## Gaps and planned drawers

**Drawers.** The `wave` and `fsm` kit components and the `fsm` drawer are
not on main on 2026-12-07 (W0-8); the `wave` drawer is. fsm-02 waits for the
`wave` kit component. fsm-01, fsm-03 and fsm-04 wait for the `fsm` drawer and
component (C9, C10). The drawer's limits are 8 states and 6 inputs
(MAX_STATES, MAX_INPUTS). It checks that every state has exactly one
transition for every input value. It takes Moore or Mealy, with Mealy outputs
on every arrow. The receiver uses 5 states and 3 inputs. Optional, not
blocking: named values on a `wave` bus (GO, not 0); meanwhile a legend.

**Topics not covered.** State minimisation; parity and baud-rate generation
(ctt-04).

**Builder notes** (scratch runs 2026-12-07, Icarus 13.0, Verilator 5.052,
Yosys 0.69; not recorded runs): `verilator -Wall` fails when a file name
differs from its module (DECLFILENAME); hold reset across the first edge; Yosys
finds the state register only if `fsm` runs before `opt`; Icarus rejects
`?:` between enum labels (write if/else).

## Proposed catalog file

For `scripts/knowledge_catalog/state-machines-in-rtl.toml` after W0-1
merges; not validated by any committed check until it is applied.

```toml
title = "State machines in RTL"
level = "S"
tagline = "From a state diagram to RTL that simulates: coding, encoding and two worked machines."
outcomes = "trace a state machine's SystemVerilog through a waveform, compute what binary, Gray and one-hot encodings cost, compute the states of a sequence detector from a bit pattern, and explain how a serial receiver finds and samples each bit."

lessons = [
  {id = "fsm-01", slug = "coding-a-state-machine", title = "Coding a state machine", level = "S", status = "planned", tagline = "Three parts, two blocks: a state diagram turned into code.", prerequisites = ["cft-09", "rtl-02", "rtl-03", "rtl-04", "rtl-05", "rtl-09"], kit = ["fsm", "wave", "quiz"]},
  {id = "fsm-02", slug = "state-encoding", title = "State encoding: binary, one-hot, Gray", level = "S", status = "planned", tagline = "Same machine, different bits: what each encoding costs.", prerequisites = ["dl-05", "dl-06", "fsm-01"], kit = ["wave", "stepper", "quiz"]},
  {id = "fsm-03", slug = "sequence-detector", title = "Worked example: a sequence detector", level = "S", status = "planned", tagline = "One state for each part of the pattern matched so far.", prerequisites = ["fsm-01", "fsm-02"], kit = ["fsm", "wave", "quiz"]},
  {id = "fsm-04", slug = "serial-receiver", title = "Worked example: a serial receiver", level = "S", status = "planned", tagline = "No clock on the wire: count from the start bit, sample in the middle.", prerequisites = ["cft-08", "fsm-01", "fsm-03"], kit = ["fsm", "wave", "quiz"]},
]
```
