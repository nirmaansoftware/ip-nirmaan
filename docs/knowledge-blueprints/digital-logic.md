# Blueprint: Digital logic

Course slug: `digital-logic`. Track: How chips work. Level: For students.
Planned lessons: 8. Release: R1 (council record 2026-12-07, C7).
Owner seat for gate G3: design-architect.
Written 2026-12-07 by the blueprint writer (agent), from the curriculum map in
the council record and the positions of the course-developer, design-architect,
student-voice and learning UX roles. Read by the owner seat for gate G3 on
2026-12-07 (agent check) and accepted with required changes, which are applied
here.

Lesson 3 ("Gates and truth tables") is the pilot lesson (W0-10); its row is the
first one a builder uses.

## Course outcomes

After this course a learner will be able to: read and convert binary and hex,
add signed numbers and spot overflow, turn a truth table into a simplified
circuit, and trace how multiplexers, adders and a tiny ALU compute their
outputs.

Catalog `outcomes` string (follows "You will be able to "): "read and convert
binary and hex, add signed numbers and spot overflow, turn a truth table into a
simplified circuit, and trace how multiplexers, adders and a tiny ALU compute
their outputs."

## Who it is for, and before this

For students: a first-year engineering student, or a class 12 student who is
comfortable with school algebra. No electronics is needed; gates are taken as
given rules here, and the transistors inside them are a Go deeper note.

Before this: school arithmetic. "What is inside a chip?" (`inside-a-chip`,
live) is a gentle start but not required, so no lesson lists it as a
prerequisite. The course "Electricity for chips" comes before this one in the
suggested route but ships later (Wave 2), so no lesson here depends on it.

## Suggested order and prerequisite graph

The suggested order is the lesson order, dl-01 to dl-08. Each edge points to an
earlier lesson only:

```
dl-01 Bits, binary and hex            (none)
dl-02 Two's complement                <- dl-01
dl-03 Gates and truth tables          <- dl-01
dl-04 Boolean algebra, De Morgan      <- dl-03
dl-05 K-maps                          <- dl-04
dl-06 Multiplexers, decoders, encoders <- dl-01, dl-03, dl-04
dl-07 Adders                          <- dl-01, dl-03
dl-08 Comparators and a tiny ALU      <- dl-02, dl-06, dl-07
```

Two strands meet at the end: numbers (dl-01, dl-02) and logic (dl-03 to dl-05),
joined by the building blocks (dl-06, dl-07) in the tiny ALU (dl-08). A
learner who skips dl-05 can still follow dl-06 to dl-08.

A warm-up retrieves from a direct or transitive prerequisite of its lesson. The
"two lessons back" question in Check yourself follows the suggested route
instead (C8), and is tied to that earlier lesson's objective: a documented
exception to "each question tied to an objective of this lesson".

## Total time

Target: about 12 minutes per lesson (10 to 15), so about 95 minutes for the
eight lessons, plus about 15 minutes for the whole-course check. Pages show the
computed "About N minutes".

## Whole-course check (course page, 10 questions)

Each question is ours, has a worked answer on the course page, and is tied to
the lesson it comes from. Answers are shown with scripts off as a reveal.

1. (dl-01) Write 0x3C in binary and in decimal.
   Worked answer: 3 is 0011 and C is 1100, so 0011 1100. Place weights:
   32 + 16 + 8 + 4 = 60.
2. (dl-02) Write -45 as an 8-bit two's complement number, in binary and hex.
   Worked answer: 45 is 0010 1101. Invert: 1101 0010. Add one: 1101 0011,
   which is 0xD3. Check: -128 + 64 + 16 + 2 + 1 = -45.
3. (dl-02) In 4 bits, add 0111 and 0010. Is there a carry out? Is there
   overflow?
   Worked answer: 0111 + 0010 = 1001 with no carry out. Read as signed, two
   positive numbers (7 and 2) gave a negative result (-7), so the signed sum
   overflowed: 9 does not fit in -8 to 7. No carry, yet overflow.
4. (dl-03) How many rows does the truth table of a 5-input circuit have?
   Worked answer: each input doubles the rows: 2 x 2 x 2 x 2 x 2 = 32.
5. (dl-04) Use De Morgan's laws to remove the bar from NOT(A + B + C).
   Worked answer: breaking the bar over an OR turns it into an AND of the
   complements: A'B'C'. Check one row: A = 1, B = C = 0 gives 0 on both sides.
6. (dl-04) Simplify F = A'B' + A'B + AB.
   Worked answer: A'B' + A'B = A'(B' + B) = A', so F = A' + AB = A' + B. A
   four-row truth table confirms: F is 0 only when A = 1 and B = 0.
7. (dl-05) Simplify the 4-input function that is 1 for minterms 1, 3, 9 and 11.
   Worked answer: with rows AB and columns CD in Gray order, m1 and m3 sit in
   row 00, m9 and m11 in row 10, both in columns 01 and 11. Rows 00 and 10 are
   neighbours because the rows wrap. In all four cells B = 0 and D = 1, while A
   and C take every value, so F = B'D.
8. (dl-06) How many select lines does a 64-input multiplexer need, and how many
   outputs does a decoder with 5 inputs have?
   Worked answer: 6 select lines, because 2^6 = 64. The decoder has 2^5 = 32
   outputs, exactly one of them high.
9. (dl-07) In a teaching model where each full adder passes a carry on in
   0.25 ns, how long can a 16-bit ripple-carry adder take, at worst? What
   happens if it is made 32 bits wide?
   Worked answer: the carry may have to pass all 16 stages: 16 x 0.25 =
   4 ns. At 32 bits the worst case doubles to 8 ns: ripple-carry delay grows
   in step with width.
10. (dl-08) Compare A = 1001 and B = 0110, first as unsigned numbers, then as
    signed (two's complement) numbers.
    Worked answer: unsigned, A = 9 and B = 6, so A > B. Signed, A = -7 and
    B = 6, so A < B. The same bits give opposite answers; a comparator must be
    told which reading to use.

## Coverage check against the GATE syllabus (planning only, never on pages)

Read on 2026-12-07: GATE 2026 EC syllabus, Section 5 "Digital Circuits", and
GATE 2026 EE syllabus, Section 9 "Analog and Digital Electronics" (sources G1,
G2). Coverage only; pages carry no syllabus tags (C29).

| Syllabus topic | Covered by | Notes |
|---|---|---|
| EC: number representations: binary, integer | dl-01, dl-02 | |
| EC: floating-point numbers | not covered | Recorded gap; see "Gaps and planned drawers". No lesson and no Go deeper note in this course. |
| EC: Boolean algebra, minimization with Boolean identities | dl-04 | |
| EC: minimization with Karnaugh map | dl-05 | |
| EC: logic gates and their static CMOS implementations | dl-03 | Gates in the main body; static CMOS only in Go deeper. Full treatment in CMOS circuits (Wave 3). |
| EC: arithmetic circuits | dl-07, dl-08 | |
| EC: code converters | dl-06 (Go deeper, optional) | Binary to Gray code, only if a source is found (see the dl-06 row). |
| EC: multiplexers, decoders | dl-06 | |
| EC: ALU (Computer Organization) | dl-08 | A tiny ALU only; datapath and control are How a processor works. |
| EE: combinatorial logic circuits | dl-03 to dl-08 | |
| EE: multiplexers, demultiplexers | dl-06 | Demultiplexer as a decoder with a data input. |
| EC and EE: sequential circuits | next course | Clocks, flip-flops and timing. |
| EE: Schmitt triggers, sample and hold, ADC and DAC | not covered | Analog topics; later courses. |

## Sources

All opened on 2026-12-07 with WebFetch, free, no login. PDFs whose text WebFetch
could not read were downloaded from the same URL and read with `pdftotext`; that
is noted. Licences are as stated on the page. Every source is cited, never
copied: no text, figure, example, problem or quiz question is reused, and no
worked example in this blueprint uses a source's numbers.

| Id | Source | Access | Licence |
|---|---|---|---|
| K1 | Tony R. Kuphaldt, Lessons in Electric Circuits, Volume IV (Digital), chapter 1 "Numeration Systems", https://www.ibiblio.org/kuphaldt/electricCircuits/Digital/DIGI_1.html | free, no login | CC BY (stated on the book's contents page) |
| K2 | Same book, chapter 2 "Binary Arithmetic" (negative numbers, subtraction, overflow), https://www.ibiblio.org/kuphaldt/electricCircuits/Digital/DIGI_2.html | free, no login | CC BY |
| K3 | Same book, chapter 3 "Logic Gates" (each gate, CMOS gate circuitry, gate universality), https://www.ibiblio.org/kuphaldt/electricCircuits/Digital/DIGI_3.html | free, no login | CC BY |
| K7 | Same book, chapter 7 "Boolean Algebra" (identities, simplification, DeMorgan's theorems, truth tables to expressions), https://www.ibiblio.org/kuphaldt/electricCircuits/Digital/DIGI_7.html | free, no login | CC BY |
| K8 | Same book, chapter 8 "Karnaugh Mapping" (Gray code order, simplification, don't cares, minterm and maxterm), https://www.ibiblio.org/kuphaldt/electricCircuits/Digital/DIGI_8.html | free, no login | CC BY |
| K9 | Same book, chapter 9 "Combinational Logic Functions" (half adder, full adder, decoder, encoder, demultiplexer, multiplexer), https://www.ibiblio.org/kuphaldt/electricCircuits/Digital/DIGI_9.html | free, no login | CC BY |
| M1 | MIT OpenCourseWare, 6.004 Computation Structures (Spring 2017), 1.1 Annotated Slides, "Basics of Information" (binary, hexadecimal, two's complement, range), https://ocw.mit.edu/courses/6-004-computation-structures-spring-2017/pages/c1/c1s1/ | free, no login | CC BY-NC-SA 4.0 (footer link) |
| M4 | Same course, 4.1 Annotated Slides, "Combinational Logic" (truth tables, sum of products, De Morgan, why CMOS favours NAND and NOR, K-maps, glitches, multiplexers, decoders in ROMs), https://ocw.mit.edu/courses/6-004-computation-structures-spring-2017/pages/c4/c4s1/ | free, no login | CC BY-NC-SA 4.0 |
| M8 | Same course, 8.1 Annotated Slides, "Design Tradeoffs" (ripple-carry delay grows with width, carry-lookahead, carry-select, an ALU of separate modules), https://ocw.mit.edu/courses/6-004-computation-structures-spring-2017/pages/c8/c8s1/ | free, no login | CC BY-NC-SA 4.0 |
| T8 | MIT OpenCourseWare, 6.111 Introductory Digital Systems Laboratory (Spring 2006), lecture L8/9 "Arithmetic Structures" (two's complement range, overflow rule, add/subtract with one adder, a comparator from a subtractor, carry lookahead), https://ocw.mit.edu/courses/6-111-introductory-digital-systems-laboratory-spring-2006/e429de99234a3519553bfc45ee151b7f_l8_9_arithmetic.pdf (resource page: https://ocw.mit.edu/courses/6-111-introductory-digital-systems-laboratory-spring-2006/resources/l8_9_arithmetic/) | free, no login; PDF opened with WebFetch, text read with pdftotext | CC BY-NC-SA 4.0 (footer link on the course page) |
| WB-M | Wikibooks, Digital Circuits, "Multiplexers-Demultiplexers", https://en.wikibooks.org/wiki/Digital_Circuits/Multiplexers-Demultiplexers | free, no login | CC BY-SA 4.0 |
| W-2C | Wikipedia, "Two's complement", https://en.wikipedia.org/wiki/Two%27s_complement | background only | CC BY-SA 4.0 |
| W-CMP | Wikipedia, "Digital comparator", https://en.wikipedia.org/wiki/Digital_comparator | background only | CC BY-SA 4.0 |
| W-ALU | Wikipedia, "Arithmetic logic unit", https://en.wikipedia.org/wiki/Arithmetic_logic_unit | background only | CC BY-SA 4.0 |
| WB-LO | Wikibooks, Digital Circuits, "Logic Operations" (notation; properties; simplification; duality), revision 4666746, https://en.wikibooks.org/wiki/Digital_Circuits/Logic_Operations | free, no login; added by the dl-04 builder, read 2026-12-07 | CC BY-SA 4.0 |
| WB-ED | Wikibooks, Digital Circuits, "Encoders-Decoders" (encoder and decoder definitions; the 4:2 encoder table; a short stub, used only beside K9, M4 or W-PE), https://en.wikibooks.org/wiki/Digital_Circuits/Encoders-Decoders | free, no login; added by the dl-06 builder, read 2026-12-07 | CC BY-SA 4.0 |
| W-PE | Wikipedia, "Priority encoder", https://en.wikipedia.org/wiki/Priority_encoder | background only, never the only source of a row; added by the dl-06 builder | CC BY-SA 4.0 |
| W-1H | Wikipedia, "One-hot" (the name of the term; the idea is in M4), https://en.wikipedia.org/wiki/One-hot | background only; added by the dl-06 builder | CC BY-SA 4.0 |
| G1 | GATE 2026 EC syllabus, https://gate2026.iitg.ac.in/doc/GATE2026_Syllabus/EC_2026_Syllabus.pdf | free, no login; text read with pdftotext | coverage check only, never cited on a page |
| G2 | GATE 2026 EE syllabus, https://gate2026.iitg.ac.in/doc/GATE2026_Syllabus/EE_2026_Syllabus.pdf | free, no login; text read with pdftotext | coverage check only, never cited on a page |

Opened but not used as a lesson source: MIT 6.004 9.1 "Designing an Instruction
Set" (names compare instructions but not how they are computed); Wikibooks
"Digital Circuits/ALU" (a stub with empty sections).

Could not be opened or read, so not cited: https://computationstructures.org/notes/top10.html
(HTTP 404); https://computationstructures.org/notes/index.html (returned no
readable content); NPTEL "Digital Circuits", IIT Kharagpur,
https://nptel.ac.in/courses/108105113 (the page loads its course data by script,
so the lecture list could not be read without a browser).

The ShareAlike and NonCommercial licences above apply to the sources' text and
figures. Nothing from them is reproduced; lessons state facts in our own words
and cite.

Sources whose access column names a builder were added by that lesson's builder and are recorded, with
the date read and the licence as stated, in that lesson's fact-check file
(`docs/knowledge-factcheck/<slug>.md`). Under the quoting rule
(`docs/KNOWLEDGE_RULES.md` section 6; council record 2026-12-07, addendum A1)
the Kuphaldt book and Wikibooks are open for reuse and may be quoted in
fact-check files within its limits; MIT OpenCourseWare (NonCommercial) gets a
locator and our paraphrase; Wikipedia is open but background only, never the
only source of a row.

## Lesson rows

### dl-01: Bits, binary and hex

- **Slug:** `bits-binary-and-hex`
- **Tagline:** Eight switches, 256 patterns, and a shorter way to write them.
- **Level:** S. **Prerequisites:** none.
- **Objectives:**
  - O1 Compute the decimal value of an 8-bit binary number from its place weights.
  - O2 Compute the hex form of a binary number by grouping bits in fours, and the binary form of a hex number.
  - O3 Predict how many patterns n bits can hold (2^n) and the largest unsigned value (2^n - 1).
- **Misconception:** "Hex is a different kind of number, stored differently
  inside the chip." Fix: hex is only a way of writing bits; each hex digit is
  exactly four bits, and the chip holds the same bits either way.
- **Warm-up:** none (lesson 1).
- **Central picture:** an 8-bit register (`bits`) with the bit number above
  each cell, place weights 128 down to 1 below the cells, and a readout in decimal and hex. Predict: the register
  shows 1011 0110; "write the hex before you press Next" (B6). As built, the
  register shows the unsigned and hex readings only, so no signed reading
  appears one lesson before two's complement, and every reading it can reach
  is in a folded 256-row table under it. The predict moment hides the steps
  list, the register's reading line and that fold; the cells and weights stay
  in view.
- **Drawn by:** `bits --readings unsigned,hex` (the reading line marked with
  `--answer`), and `bit-states` for the folded 256-row table and the stop 4
  nibble table, neither with a signed column.
- **Kit:** `bits`, `stepper`, `quiz`.
- **Stops:**
  1. A bit is one of two values.
  2. Place weights: counting in binary.
  3. n bits make 2^n patterns.
  4. Hex: four bits to a digit.
  5. Bytes, and writing 0x in front.
- **Worked example:** 1011 0110 = 128 + 32 + 16 + 4 + 2 = 182. Grouped in
  fours: 1011 is B (11), 0110 is 6, so 0xB6. Check: 11 x 16 + 6 = 182.
- **Try it:** set bits to make 100 (0110 0100, 0x64), then 0xFF (255), and
  read both readouts.
- **Check yourself:**
  1. (O1) What is 0010 1101 in decimal? Answer: 32 + 8 + 4 + 1 = 45.
  2. (O2) Write 0x9C in binary. Answer: 1001 1100.
  3. (O3) How many values can 10 bits hold, and what is the largest unsigned one? Answer: 1024; 1023.
  4. (O2, misconception) One tool shows a register as 0x2F and another as 0010 1111. Do they hold different contents? Answer: no; the same eight bits, written two ways.
  5. (O2) Why does one hex digit stand for exactly four bits? Answer: four bits make 2^4 = 16 patterns, and hex has 16 digits.
  - Two lessons back: not possible (lesson 1).
- **Terms:** bit, binary, place value, byte, hexadecimal, most significant bit, least significant bit.
- **Recorded run:** none.
- **Simplified model:** not needed (the readouts are stored values, nothing is left out).
- **Go deeper:** octal (groups of three bits); words of 16, 32 and 64 bits; why hex rather than octal is the usual shorthand (K1).
- **Sources:** K1 (decimal versus binary numeration; octal and hexadecimal numeration), K2 (byte, nibble and word; bit width; the negative place weight), M1 (encoding positive integers; hexadecimal notation).
- **Passes:** check pass. No domain pass.

### dl-02: Negative numbers: two's complement

- **Slug:** `twos-complement`
- **Tagline:** How the same bits hold negative numbers, and why carry is not overflow.
- **Level:** S. **Prerequisites:** dl-01.
- **Objectives:**
  - O1 Compute the two's complement of a number by inverting every bit and adding one.
  - O2 Predict the range of an n-bit signed number: -2^(n-1) to 2^(n-1) - 1.
  - O3 Explain the difference between carry out and overflow, and compute both for a 4-bit sum.
- **Misconception:** "A carry out of the top bit means the signed answer
  overflowed." Fix: carry out and signed overflow are different things; a
  signed sum overflows when two numbers of the same sign give a result of the
  other sign (equivalently, when the carry into the top bit differs from the
  carry out of it).
- **Warm-up:** none (lesson 2).
- **Central picture:** a 4-bit number wheel drawn as a static picture: the 16
  patterns 0000 to 1111 around a circle, each labelled with its unsigned value
  (0 to 15) and its signed value (-8 to 7), with the wrap between 0111 and 1000
  marked; beside it a `bits` row for the sum. Predict: "6 + 3 in 4 bits: predict
  the signed result before you press Next" (1001, read as -7: overflow, no
  carry out). As built, the wheel is drawn with no step and stays in view
  during the predict, because it is the tool the learner predicts with; the
  sum row is drawn at the first number, 0110, and the learner sets it to the
  sum after predicting. The wheel drawn with a step is used in stop 5, for
  (-2) + (-3), the carry-without-overflow case.
- **Drawn by:** `wheel --width 4` (merged) for the number wheel;
  `bits --signed --readings unsigned,signed` and `bit-states` for the sum row
  and its 16-row table. The wheel's own table is left out, because the sum
  row's table holds the same patterns with both readings (byte budget).
- **Kit:** `bits`, `stepper`, `quiz`.
- **Stops:**
  1. Why not a plain sign bit: sign and magnitude has two zeros.
  2. The top bit weighs -8 (in 4 bits).
  3. Negate: invert and add one.
  4. The range is uneven: -8 to 7, and -8 has no positive partner.
  5. Carry out and overflow are different checks.
  6. Subtracting is adding the negative.
- **Worked example:** -3 in 4 bits: 3 is 0011, inverted 1100, plus one 1101.
  Check: -8 + 4 + 1 = -3. (Not -5, as first planned: -5 and 7 + (-5) are K2's
  own worked examples, which the quoting rule, A1, never copies.) Then two sums: (-2) + (-3) = 1110 + 1101 = 1 1011:
  carry out 1, result 1011 = -5, correct, no overflow. 6 + 3 = 0110 + 0011 =
  1001: no carry out, but two positives gave a negative, so it overflowed.
- **Try it:** negate 1000 by hand on the sum row (`bits`): flip every bit, add
  one, and see that it comes back as 1000.
- **Check yourself:**
  1. (O1) Write -20 as 8 bits. Answer: 1110 1100.
  2. (O2) What range does 8-bit two's complement cover? Answer: -128 to 127.
  3. (O3, misconception) 1100 + 0110 in 4 bits gives a carry out and 0010. Did the signed sum overflow? Answer: no; -4 + 6 = 2 is correct; the carry is discarded.
  4. (O3) 0101 + 0100: carry out? overflow? Answer: no carry; overflow (5 + 4 = 9 does not fit).
  5. (O1, O2) Why does negating 1000 give 1000? Answer: +8 is outside the 4-bit range.
  - Two lessons back: not possible (lesson 2).
- **Terms:** signed number, unsigned number, two's complement, sign bit, carry out, overflow.
- **Recorded run:** none.
- **Simplified model:** not needed.
- **Go deeper:** the overflow check as the carry into the top bit compared with the carry out of it (T8); why hardware prefers two's complement: one adder for both signs (K2, T8). Sign extension is left out: no free source read in full states the rule (W-2C is background only, and K2 shows -5 in 8 bits without stating it).
- **Sources:** K2 (negative binary numbers; subtraction; overflow), M1 (two's complement; range; the top bit as a negative weight), T8 (asymmetric range; overflow when the carry into the sign bit differs from the carry out; slides 2, 4 and 7 only: slide 3 is marked as Katz and Borriello's material, used with permission rather than under the OCW licence, so it is not cited). W-2C is not used on the page.
- **Passes:** check pass. No domain pass.

### dl-03: Gates and truth tables (pilot lesson, W0-10)

- **Slug:** `gates-and-truth-tables`
- **Tagline:** Six small rules, every input written down, and one gate that builds the rest.
- **Level:** S. **Prerequisites:** dl-01.
- **Objectives:**
  - O1 Trace the output of NOT, AND, OR, NAND, NOR and XOR for any input row.
  - O2 Compute the number of rows in a truth table (2^n) and write the full table of a small circuit.
  - O3 Explain how NAND gates alone build NOT, AND and OR.
- **Misconception:** "OR means one or the other, but not both." Fix: OR is 1
  when either input or both inputs are 1. "One or the other, but not both" is
  XOR, and the row A = B = 1 is where the two differ (K3).
- **Warm-up:** from dl-01: "How many different patterns can 3 bits hold?"
  (8: the number of rows a 3-input table needs).
- **Central picture:** a two-input gate (`gates`) whose type the learner can
  switch, with buttons for A and B and its truth table beside it, the current
  row lit. Predict: "the gate is NAND and both inputs are 1: predict the output,
  then press Next" (0). A second predict runs on the worked example's truth
  table, row ABC = 101; the three-gate circuit itself is not drawn until the
  `circuit` drawer lands (the table carries the lesson). As built, the
  picture is a stepper in predict mode over five gate players (NAND, AND, OR,
  NOR, XOR), one per step, each with its symbol and table; before the first
  Next the steps list and NAND's drawing are hidden.
- **Drawn by:** `gate --expect` (merged; each gate's symbol and table from one
  gate expression), and `truth-table --expect` for NOT, the NAND-only table and
  the worked example's table. The worked example's circuit is not drawn yet.
- **Kit:** `gates`, `stepper`, `quiz`.
- **Stops:**
  1. A gate is a rule from inputs to one output.
  2. Six gates: NOT, AND, OR, NAND, NOR, XOR.
  3. A truth table lists every row: 2^n of them.
  4. The truth table of a small circuit.
  5. One gate builds the rest: NAND.
- **Worked example:** F = (A AND B) OR (NOT C), 8 rows. NOT C is 1 in the four
  rows with C = 0 (ABC = 000, 010, 100, 110), and A AND B adds row 111, so F has
  five 1s. Row 101: A AND B = 0 and NOT C = 0, so F = 0.
- **Try it:** with the gate set to NAND, tie both inputs together and see a NOT;
  then follow it with a second NAND-as-NOT and compare the four rows with AND.
- **Check yourself:**
  1. (O1, misconception) A = 1, B = 1: what do OR and XOR output? Answer: OR 1, XOR 0.
  2. (O1) NOR with A = 0, B = 0? Answer: 1.
  3. (O2) How many rows for 4 inputs? Answer: 16.
  4. (O2) In the worked example, what is F for ABC = 011? Answer: A AND B = 0, NOT C = 0, so 0.
  5. (O3) With only NAND gates, how many do you need to make an AND? Answer: two: a NAND, then a NAND with its inputs tied together as a NOT.
  6. (two lessons back: dl-01) Write 13 in 4-bit binary and in hex. Answer: 1101, 0xD.
- **Terms:** logic gate, truth table, inverter, AND gate, OR gate, NAND gate, NOR gate, XOR gate, universal gate.
- **Recorded run:** none. The gate tables are drawn at build time by `scripts/knowledge_draw.py` and checked exhaustively against the Python reference (C10).
- **Simplified model:** "Simplified model: outputs change the instant an input changes. Real gates take a short time to respond."
- **Go deeper:** a CMOS NAND as two p-type transistors in parallel and two n-type in series, so that in CMOS the NAND is the one-stage gate and an AND is a NAND followed by an inverter (K3 CMOS gate circuitry, M4). This stays in Go deeper only; no question tests it. XNOR; wide gates built from two-input gates (M4). Link back to `inside-a-chip` (live) for switches.
- **Sources:** K3 (gate sections; CMOS gate circuitry; gate universality), M4 (truth tables; sum of products; inverting logic and why CMOS favours NAND and NOR), K1 (only for the warm-up and question 6, which come from dl-01).
- **Passes:** check pass, reading the Go deeper text against the design trap list (NAND and NOR are the natural one-stage CMOS gates). No domain pass.

### dl-04: Boolean algebra and De Morgan's laws

- **Slug:** `boolean-algebra`
- **Tagline:** Algebra for 0 and 1, and the rule for breaking a bar.
- **Level:** S. **Prerequisites:** dl-03.
- **Objectives:**
  - O1 Compute a simpler form of an expression using the basic identities (A + 0 = A, A·1 = A, A + A' = 1, A·A' = 0, A + AB = A, A + A'B = A + B).
  - O2 Trace De Morgan's laws through an expression, changing AND to OR (or OR to AND) where a bar breaks.
  - O3 Explain how to write a sum-of-products expression from a truth table.
- **Misconception:** "NOT(A AND B) equals (NOT A) AND (NOT B)": moving the bar
  inside without changing the operation. Fix: NOT(A·B) = A' + B' and
  NOT(A + B) = A'·B'.
- **Warm-up:** from dl-03: "What does a NAND gate output when A = 1 and B = 0?" (1).
- **Central picture:** three circuits on one `gates` picture: NOT(A·B), A' + B'
  and the wrong A'·B', with their tables stepping through the four rows
  together. Predict: "at A = 1, B = 0, do NOT(A·B) and A'·B' agree?" (no: 1
  against 0). The tables show the true pair agreeing in all four rows. As
  built, the three circuits are one netlist with three outputs (X a NAND; Y and
  Z from two shared inverters) in a `gates` player, and a stepper holds the
  four rows in the order 10, 00, 01, 11, so the first Next answers the predict;
  its steps list and the circuit's table are held back until then. The stepper
  and the gates player are driven separately (the kit has no link between
  them), so the circuit does not step with the tables.
- **Drawn by:** `circuit` (merged) from the netlist `demorgan.toml`, with its
  table; `truth-table --expect` for the identity, laws, sum-of-products and
  worked example tables. A fourth output for NOR was dropped: every layout the
  drawer accepts crossed the picture with long wires.
- **Kit:** `gates`, `stepper`, `quiz`.
- **Stops:**
  1. Notation: · for AND, + for OR, a bar or a prime for NOT.
  2. Identities, each checked by a truth table.
  3. Simplifying step by step.
  4. De Morgan's two laws.
  5. A NAND is an OR with inverted inputs.
  6. From a truth table to a sum of products.
- **Worked example:** F = AB + AB' + A'B. AB + AB' = A(B + B') = A·1 = A, so
  F = A + A'B = A + B, checked against the four-row table. Then De Morgan:
  NOT(A + BC) = A'·(BC)' = A'(B' + C').
- **Try it:** press the four input rows on the gates player and compare Z
  (A'·B') with the NOR rule from dl-03, NOT(A + B); they agree in every row.
  The laws table in stop 4 shows (A + B)' beside A'·B'.
- **Check yourself:**
  1. (O2, misconception) Which equals NOT(A + B): A' + B' or A'·B'? Answer: A'·B'.
  2. (O1) Simplify A + AB. Answer: A.
  3. (O1) Simplify (A + B)(A + B'). Answer: A (multiply out: A + AB' + AB + BB' = A).
  4. (O2) A NOR gate is the same as which gate with both inputs inverted? Answer: AND.
  5. (O3) Write the sum of products for a 2-input function that is 1 only for rows AB = 01 and 10. Answer: A'B + AB' (the XOR).
  6. (two lessons back: dl-02) In 4-bit two's complement, what is 1111? Answer: -1. dl-02 is not a prerequisite of this lesson; the course publishes whole, so dl-02 is live before this question is.
- **Terms:** Boolean algebra, complement, De Morgan's laws, sum of products, minterm.
- **Recorded run:** none.
- **Simplified model:** the `gates` line from dl-03.
- **Go deeper:** duality; product of sums and maxterms (K8 minterm versus maxterm); the consensus identity, which returns in "Delay and glitches" in the next course.
- **Sources:** K7 (identities; rules for simplification; DeMorgan's theorems; truth tables into expressions), M4 (De Morgan's law; sum of products; NAND/NAND forms), WB-LO (notation and order of operations; properties; duality), K8 (the words minterm and maxterm, which K7 does not use), K2 (stop 1's binary sum; question 6, from dl-02).
- **Passes:** check pass. No domain pass.

### dl-05: Simplifying with K-maps

- **Slug:** `k-maps`
- **Tagline:** A truth table folded so that neighbours differ by one input.
- **Level:** S. **Prerequisites:** dl-04.
- **Objectives:**
  - O1 Trace the rows of a 3- or 4-input truth table into their K-map cells, columns in Gray order.
  - O2 Predict which cells can be grouped (1, 2, 4 or 8 neighbours, edges wrapping) and read each group as a product term.
  - O3 Compute a minimal sum of products and check it against the truth table.
- **Misconception:** "K-map columns run in counting order: 00, 01, 10, 11."
  Fix: they run in Gray order, 00, 01, 11, 10, so that neighbouring cells
  differ in one input, and the left and right edges are neighbours too.
- **Warm-up:** from dl-03: "How many rows does a 3-input truth table have?" (8:
  the 8 cells of the map).
- **Central picture:** a 3-input K-map (rows A = 0, 1; columns BC = 00, 01, 11,
  10) beside its truth table; the stepper moves each row into its cell, then
  draws the groups. Predict: for F = Σm(0, 2, 4, 6), "can the cells in columns
  00 and 10 be grouped?" (yes: the edges wrap, giving one group of four, F = C').
  As built, the readout gives the setting first (F is 1 in the map's first and
  last columns, which are drawn apart) and then asks whether those four 1s can
  form one group; the map's text alternative stops at the cells, so a screen
  reader does not hear the answer before Next.
- **Drawn by:** `kmap` (merged; every cell and group checked against the
  table); `truth-table --expect` for the table beside it. The simplified form
  is checked against the table as truth table rows, not as a drawn circuit:
  the `gates` player holds the drawn table of F and G = A'C' + BC (both held to
  10110001), three input buttons and the readout, and no drawn symbol, since
  no single gate stands for A'C' + BC.
- **Kit:** `stepper`, `gates` (to check the simplified form against the table), `quiz`.
- **Stops:**
  1. Why simplify: fewer gates and fewer inputs per gate.
  2. Gray order and neighbours.
  3. Filling the map from the table.
  4. Groups: sizes that are powers of two, as large as possible, edges wrapping.
  5. Reading the answer, and checking it.
  6. Four inputs.
- **Worked example:** F(A, B, C) = Σm(0, 2, 3, 7). Group m0 with m2 (A = 0,
  C = 0): A'C'. Group m3 with m7 (B = 1, C = 1): BC. F = A'C' + BC: two terms
  of 2 inputs, against four terms of 3 inputs for the sum of minterms (the
  same numbers as 4 literals against 12, said without the new word literal).
  Four inputs: Σm(0, 2, 8, 10) is the four corners, F = B'D'.
- **Try it:** in the worked example, add a third group m2 with m3 and see that
  its term A'B covers nothing new. The map with the third group is pasted in
  the drawer's table form (`kmap --format html`), not as a drawing, to keep
  the page within 45,000 bytes.
- **Check yourself:**
  1. (O1, misconception) In a 3-input map with columns BC, what is the third column? Answer: 11.
  2. (O2) Which cells are neighbours of m0 in a 3-input map? Answer: m1, m2 (across the edge) and m4.
  3. (O3) Simplify Σm(0, 1, 4, 5). Answer: B'. (Replaces Σm(1, 3, 5, 7), answer C, a worked result in K8: A1 never copies a source's worked example.)
  4. (O2) Why can a group never hold three cells? Answer: a group is one product term in which some inputs take every value, so its size is a power of two.
  5. (two lessons back: dl-03) How many NAND gates make an OR? Answer: three: two as NOTs on the inputs, then one NAND.
- **Terms:** Karnaugh map, Gray code, prime implicant (Go deeper), don't care (Go deeper).
- **Recorded run:** none.
- **Simplified model:** the `gates` line from dl-03 on the checking picture.
- **Go deeper:** don't care cells (K8); prime implicants (M4); grouping the 0s for a product of sums (K8); why large functions are simplified by other methods than maps (read in full in K8 "Introduction" and M4 slide 13).
- **Sources:** K8 (Venn diagram to map; simplification; Gray code adjacency; don't care cells; 4-variable maps), M4 (K-maps: Gray-code layout, implicants, prime implicants).
- **Passes:** check pass. No domain pass.

### dl-06: Multiplexers, decoders and encoders

- **Slug:** `multiplexers-and-decoders`
- **Tagline:** Choosing one input, lighting one output, and naming the one that is on.
- **Level:** S. **Prerequisites:** dl-01, dl-03, dl-04.
- **Objectives:**
  - O1 Trace which input a multiplexer passes for a given select code.
  - O2 Compute the select lines a multiplexer needs and the outputs a decoder has.
  - O3 Explain why an encoder needs a priority rule when more than one input is on.
- **Misconception:** "A multiplexer with n select lines chooses among n
  inputs." Fix: n select lines form an n-bit number, so they choose among 2^n
  inputs.
- **Warm-up:** from dl-04: "Write the sum of products for a 2-input function
  that is 1 only when A = 1 and B = 0" (AB').
- **Central picture:** the select half of a 4-to-1 multiplexer in a `gates`
  player: S1 and S0 drive the four enable lines E0 to E3 (4 rows), the chosen
  line lit. Predict: "S1S0 = 10: which input reaches the output?" (I2). Stop 2
  states the other half, Y = E0·I0 + E1·I1 + E2·I2 + E3·I3, beside a 2-to-1
  multiplexer whose data inputs are buttons (8 rows); the select half doubles
  as the 2-to-4 decoder of stop 3. Byte budget: the planned 4-to-1 multiplexer
  with four data buttons and a 2-bit select row measured 51,068 own bytes
  against 45,000.
- **Drawn by:** `circuit` (merged) from two netlists with `expect` (the select
  half; the 2-to-1 multiplexer); `bits` for the four select lines of a 16-to-1
  multiplexer in stop 1, not in the central picture (a gates player and a bit
  row cannot share buttons without a page script); `truth-table --expect` for
  the encoder tables and the lookup-table stop.
- **Kit:** `gates`, `bits`, `stepper`, `quiz`.
- **Stops:**
  1. A multiplexer is a switch steered by a number.
  2. Inside a 2-to-1 multiplexer: Y = S'·I0 + S·I1.
  3. A decoder: n inputs, 2^n outputs, exactly one high.
  4. Encoders, and the priority encoder (a drawn table of a plain 4-to-2
     encoder beside a priority encoder, so the O3 misconception reads row by
     row).
  5. A multiplexer as a lookup table for any function.
  6. A demultiplexer: a decoder with a data input.
- **Worked example:** a 2-to-4 decoder with input 10 drives Y2 high and the
  others low. A 4-input priority encoder with I3..I0 = 0110 outputs 10 (I2 is
  the highest input that is on) and a valid bit of 1. A 4-to-1 multiplexer with
  S1 = A, S0 = B and data inputs 0, 1, 1, 0 is an XOR: A = 1, B = 0 selects I2 = 1.
- **Try it:** with the four data inputs tied to 0, 0, 0, 1 (stated, not
  pressed), step S1 and S0 in the picture and watch E3, which equals Y: the
  multiplexer is now an AND of S1 and S0.
- **Check yourself:**
  1. (O1) A 4-to-1 multiplexer has S1S0 = 01 and inputs I0..I3 = 1, 0, 1, 1. Output? Answer: 0 (I1).
  2. (O2, misconception) How many select lines does a 16-to-1 multiplexer need? Answer: 4.
  3. (O2) A 3-to-8 decoder gets 101. Which output is high? Answer: Y5.
  4. (O3) A plain 4-to-2 encoder built as Y1 = I2 + I3, Y0 = I1 + I3 sees I1 and I2 both on. What does it output, and why is that wrong? Answer: 11, which names I3, an input that is off; a priority rule picks I2.
  5. (two lessons back: dl-04) Remove the bar from NOT(A·B·C). Answer: A' + B' + C'.
- **Terms:** multiplexer, select line, decoder, one-hot, encoder, priority encoder, demultiplexer.
- **Recorded run:** none.
- **Simplified model:** the `gates` line from dl-03.
- **Go deeper:** building a 16-to-1 multiplexer from 4-to-1s; multiplexers as universal elements and lookup tables (M4); decoders inside memories (M4). Code converters (binary to Gray) are not included: no source was read in full for them.
- **Sources:** K9 (decoder; encoder; demultiplexers; multiplexers), M4 (multiplexers, their use as lookup tables and universality; decoders in ROMs), WB-M (a multiplexer as a controlled switch; select inputs), WB-ED (encoder and decoder definitions; the 4:2 encoder table), K7 (the notation, the warm-up and question 5, from dl-04). W-PE and W-1H for background: K9 names the multiple-input problem but not the priority rule, and no listed source names one-hot; neither is the only source of a row.
- **Passes:** check pass. No domain pass.

### dl-07: Adders: half, full and ripple carry

- **Slug:** `adders`
- **Tagline:** Adding with gates, and why a wider adder is a slower one.
- **Level:** S. **Prerequisites:** dl-01, dl-03.
- **Objectives:**
  - O1 Trace a half adder and a full adder for any input row.
  - O2 Compute a 4-bit sum through a ripple-carry adder, column by column.
  - O3 Explain why the worst-case delay of a ripple-carry adder grows in step with its width.
- **Misconception:** "An adder's answer appears all at once, whatever its
  width." Fix: each stage waits for the carry from the stage below, so the
  worst case is a carry that passes every stage.
- **Warm-up:** from dl-03: "What does XOR output when exactly one input is 1?"
  (1: the sum bit of a column).
- **Central picture:** a predict stepper over four stored `bits` drawings of
  the 4-bit sum, one after each step of the teaching model for 0111 + 0001,
  with the carry into each stage named in the step text; A and B are written
  as text above the sum rows (drawing them as `bits` rows put the page over
  its byte budget). Predict: the sum after step 1: is its top bit right yet?
  (no: it waits for the carry). Not the planned chain of four full adders: the
  `circuit` drawer takes at most 6 inputs and 12 gates (four full adders need
  9 and 20) and stores no per-step states.
- **Drawn by:** `bits` for the four sum rows and the worked example's bit row
  (with `bit-states`); `circuit` for the full adder with its table, and in
  stop 4 for two full adders in a chain (`rca2.toml`, 5 inputs, 10 gates) as a
  static picture of its first row, its 32-row table left out for the byte
  budget; `truth-table` for the half adder's table.
- **Kit:** `gates`, `bits`, `stepper`, `quiz`.
- **Stops:**
  1. Adding one column in binary.
  2. The half adder: S = A XOR B, C = A AND B.
  3. The full adder: three inputs, built from two half adders and an OR.
  4. Chaining full adders: the ripple-carry adder (two stages drawn, stage 0
     on the left so the carry runs left to right; a 4-bit adder repeats the
     pattern).
  5. The carry ripples: delay grows with width.
  6. The same adder subtracts: invert B, carry in 1 (worked on 0111 - 0011, so
     that dl-07 and dl-08 share no worked example).
- **Worked example:** 0111 + 0001. Column 0: 1 + 1 = 0, carry 1. Column 1:
  1 + 0 + 1 = 0, carry 1. Column 2: 1 + 0 + 1 = 0, carry 1. Column 3:
  0 + 0 + 1 = 1, carry 0. Sum 1000. Teaching model, not a real process: if
  each stage settles its sum and carry one time unit after its carry in
  arrives, stage 0 settles at 1 unit, stage 1 at 2, stage 2 at 3, and the top
  bit at 4 units; a 32-bit adder can need 32.
- **Try it:** step 0100 + 0010: starting from carries at 0, no carry changes,
  so every sum bit is right after the first step. The adder cannot know that,
  so a design must still allow time for the worst case (clocks are the next
  course). Compare with 0111 + 0001.
- **Check yourself:**
  1. (O1) A full adder gets 1, 0 and carry in 1. S and carry out? Answer: S = 0, carry out = 1.
  2. (O2) 0110 + 0011 in 4 bits? Answer: 1001 (6 + 3 = 9), carry out 0.
  3. (O3, misconception) In the teaching model, an 8-bit ripple adder takes up to 8 units. What about 16 bits? Answer: up to 16 units.
  4. (O1) Why can a half adder add only the lowest column? Answer: it has no carry input. (Worded so because K9 says the lowest bits also go through a full adder in practice; stop 4 says why.)
  5. (two lessons back: dl-05) F(A, B, C) is 1 only in rows 100 and 101. Simplify it. Answer: AB'. (Replaces Σm(0, 1, 2, 3), answer A', which is K8's own example: A1 never copies a source's worked example.)
- **Terms:** half adder, full adder, carry in, ripple-carry adder.
- **Recorded run:** none. The ripple steps are stored states from the Python reference with one time unit per stage; real waveforms with gate delays start in "Delay and glitches" in the next course.
- **Simplified model:** "Simplified model: each stage settles its sum and carry one time unit after its carry in arrives. Real stage delays differ."
- **Go deeper:** carry-lookahead (carry delay growing with log N rather than N) and carry-select (two halves computed for both carries, a multiplexer choosing) (M8, T8); generate and propagate signals.
- **Sources:** K9 (half adder; full adder from two half adders; chained adders wait for each carry), M8 (the carry chain is the critical path; latency grows linearly with width; lookahead and select), T8 (ripple carry structure; subtraction with the carry in set to 1), K2 (binary addition; negative numbers; subtraction), K8 (only for question 5, from dl-05).
- **Passes:** check pass. No domain pass (the delays are a labelled teaching model; real timing is the next course).

### dl-08: Comparators and a tiny ALU

- **Slug:** `comparators-and-alu`
- **Tagline:** Comparing by subtracting, and one block that adds, subtracts, ANDs and ORs.
- **Level:** S. **Prerequisites:** dl-02, dl-06, dl-07.
- **Objectives:**
  - O1 Compute A - B with an adder (invert B, carry in 1) and read the zero, carry, negative and overflow flags.
  - O2 Predict whether A < B for the same bits read as unsigned and as signed numbers.
  - O3 Trace a 2-bit operation code through a tiny ALU's multiplexer to its result.
- **Misconception:** "The same bits compare the same way whether they are read
  as signed or unsigned." Fix: 1000 is 8 unsigned and -8 signed, so against
  0111 the answers are opposite; unsigned comparison reads the carry, signed
  comparison reads the sign corrected by overflow.
- **Warm-up:** from dl-06: "A 4-to-1 multiplexer has S1S0 = 11. Which input
  reaches the output?" (I3).
- **Central picture:** a 4-bit tiny ALU: inputs A and B as `bits` rows, a 2-bit
  operation code (00 AND, 01 OR, 10 ADD, 11 SUB) steering a 4-to-1
  multiplexer, and flags Z, C, N and V. Predict: "A = 1000, B = 0111, SUB: does
  the signed reading say A < B?" (yes, -8 < 7, although N = 0, because V = 1).
  As built, a predict stepper over drawn parts: A and B as `bits` rows read
  unsigned and signed, and the ALU as its table of results, each result bit a
  4-to-1 multiplexer over op1 and op0; the flags are worked out in the steps
  in words, and the predict is answered at step 4. The whole ALU is not drawn
  as a circuit: A, B and the operation code are 10 inputs, far over the
  `circuit` drawer's 6 inputs and 12 gates.
- **Drawn by:** `bits` for A, B and the Try it bit row; `truth-table --expect`
  for the ALU's table of results; `circuit` for two static drawings showing
  their first row (the catalog kit has no `gates`): a 2-bit equality
  comparator in stop 1 (a 4-bit one needs 8 inputs; its 16-row table left out
  for the byte budget, the rule given in words) and the subtractor's top
  column in stop 4 (3 inputs, 8 gates, with its 8-row table; V drawn as a
  labelled inner net, because with N, C, V and LT all as outputs their value
  labels overlap). The flags are not a `bits` row: that drawer reads a row as
  a number with place weights.
- **Kit:** `bits`, `stepper`, `quiz`.
- **Stops:**
  1. Equal or not: XNOR each bit pair, then AND the results.
  2. Comparing by subtracting: A + B' + 1, and the zero flag.
  3. Unsigned: no carry out means A < B. C here is the carry out of
     A + B' + 1, so C = 1 means no borrow.
  4. Signed: the sign of the result, flipped when the subtraction overflowed.
  5. A tiny ALU: four operations and a multiplexer. ADD and SUB can share one
     adder, one control bit (op0 here) choosing B or B' and giving the carry
     in (T8 slide 7).
  6. Flags.
- **Worked example:** A = 0101 (5), B = 0011 (3): 0101 + 1100 + 1 = 1 0010.
  Result 0010 = 2, C = 1 (A >= B unsigned), Z = 0, so A > B. Then A = 1000,
  B = 0111: 1000 + 1000 + 1 = 1 0001. Result 0001, C = 1, so unsigned 8 >= 7.
  N = 0, but the carry into the top bit is 0 and the carry out is 1, so V = 1:
  the sign is wrong, and signed A < B (-8 < 7).
- **Try it:** with SUB, work A = 0011, B = 0101 (both readings agree: 3 < 5),
  then A = 1110, B = 0010 (unsigned 14 > 2, signed -2 < 2), and open a reveal
  with C, N and V; a bit row reads each pattern unsigned and signed. There is
  no live ALU to set: that needs a gates player or a page script.
- **Check yourself:**
  1. (O1) 0110 - 0010 with the adder: result and flags? Answer: 0110 + 1101 + 1 = 1 0100: result 0100 (4), Z = 0, C = 1, N = 0, V = 0.
  2. (O2, misconception) Compare 1011 and 0100 unsigned and signed. Answer: unsigned 11 > 4; signed -5 < 4.
  3. (O3) Operation 01 (OR) on A = 1100, B = 1010? Answer: 1110.
  4. (O1) Why does subtraction set the carry in to 1? Answer: inverting B and adding one makes -B in two's complement.
  5. (O2) Why does the sign of A - B alone give the wrong signed answer for 1000 - 0111? Answer: the subtraction overflows, which flips the sign.
  6. (two lessons back: dl-06) Which output of a 3-to-8 decoder is high for input 011? Answer: Y3.
- **Terms:** comparator, arithmetic logic unit (ALU), operation code, status flag.
- **Recorded run:** none.
- **Simplified model:** "Simplified model: no delay; the result and flags appear at once."
- **Go deeper:** a magnitude comparator that looks from the top bit down (W-CMP, background); ALUs built from separate modules whose unused inputs are held still to save power (M8); the parity flag (W-ALU, background). The parity flag rests on W-ALU alone, as the builder records; under A1 Wikipedia is never the only source of a row, so the owner seat confirms the item or names a second source.
- **Sources:** K2 (subtraction by adding the complement; overflow), K3 (XNOR is 1 when its inputs are equal), T8 (a comparator built from a subtractor with N and Z flags; overflow rule; one adder for ADD and SUB), M8 (an ALU with arithmetic, Boolean, shift and comparison modules), M1 (the two's complement weights the signed rule is derived from). W-CMP and W-ALU for background.
- **Source note for the builder:** T8's comparator slide gives A < B as the sign
  of the result alone, which holds only when the subtraction does not
  overflow; the lesson must not repeat that shortcut. No source opened on
  2026-12-07 other than Wikipedia states the signed rule "N XOR V" directly.
  The page derives it in shown steps from sourced facts (overflow flips the
  sign: K2, T8; two's complement weights: M1), recorded as a derived row (see
  decision Q3). The fact-check file also records an exhaustive 4-bit check, run
  by the Python reference as a run with its command and result (C16): over all
  256 pairs, N XOR V equals signed A < B, C = 0 equals unsigned A < B, and Z
  equals A = B.
- **Passes:** check pass. No domain pass.

## Words defined in this course

Each term is defined once, in the lesson listed (C14):

| Lesson | Terms |
|---|---|
| dl-01 | bit, binary, place value, byte, hexadecimal, most significant bit, least significant bit |
| dl-02 | signed number, unsigned number, two's complement, sign bit, carry out, overflow |
| dl-03 | logic gate, truth table, inverter, AND gate, OR gate, NAND gate, NOR gate, XOR gate, universal gate |
| dl-04 | Boolean algebra, complement, De Morgan's laws, sum of products, minterm |
| dl-05 | Karnaugh map, Gray code, prime implicant, don't care |
| dl-06 | multiplexer, select line, decoder, one-hot, encoder, priority encoder, demultiplexer |
| dl-07 | half adder, full adder, carry in, ripple-carry adder |
| dl-08 | comparator, arithmetic logic unit (ALU), operation code, status flag |

"Propagation delay" is not defined here: the next course defines it in "Delay
and glitches", and dl-07 says "takes time" in plain words.

## Open questions and decisions

The owner seat read both blueprints for gate G3 on 2026-12-07 (an agent
check) and accepted them with required changes, which this version carries.

1. dl-03's misconception: the first draft used "NAND is the complicated gate",
   which puts a CMOS fact in the main body before any transistor lesson is
   live.
   Decided 2026-12-07 by the design-architect seat: the misconception is "OR
   means one or the other, but not both", fixed by the row A = B = 1, which
   tells OR from XOR. The CMOS one-stage fact stays in Go deeper only. The
   alternative ("a truth table lists some example cases") is not taken.
2. Drawing the K-map grid (dl-05) and the number wheel (dl-02).
   Decided 2026-12-07 by the design-architect seat: each is drawn at build time
   by `knowledge_draw.py`, as the `kmap` and `wheel` drawers in "Gaps and
   planned drawers" below. A hand-drawn static picture checked by a test is not
   used.
3. Verilog on these pages.
   Decided 2026-12-07 by the design-architect seat: no code on either course's
   pages, in the main body or in Go deeper. Recorded-run sources stay in
   `knowledge-src/<slug>/`, and each fact-check file names them. C8 asks for
   code only in RTL and verification lessons, and Verilog arrives in Wave 2.
4. dl-08's signed rule (N XOR V) had no source other than Wikipedia.
   Decided 2026-12-07 by the design-architect seat: the shown derivation is
   enough, recorded as a derived row from K2 and T8 (overflow flips the sign)
   and M1 (weights), together with the exhaustive 256-pair check in the dl-08
   row. The page never repeats T8's sign-only shortcut.
5. Sign extension (dl-02 Go deeper) and binary-to-Gray conversion (dl-06 Go
   deeper) stay out unless a builder reads a free source in full. (Not raised
   with the seat; it stands as written.)

## Gaps and planned drawers

**Drawers.** Every picture is drawn at build time by `scripts/knowledge_draw.py`
(C10). The four drawers this course was waiting for, `gate`, `circuit`, `kmap`
and `wheel`, each merged in its own pull request (C9, C10). Lessons dl-01 to
dl-07 were built with the drawers below; dl-08 (comparators-and-alu) is still
planned (status "planned" in `scripts/knowledge_catalog/digital-logic.toml`), so
its entries are the drawers it is planned to use:

| Drawer | What it draws | Used by (as built; dl-08 planned) |
|---|---|---|
| `truth-table` | a truth table, every input row evaluated, columns held by `--expect`; `--steps` numbers its rows for the stepper | dl-03, dl-04, dl-05, dl-06, dl-07, dl-08 |
| `gate` | one gate symbol and its table from one gate expression, for the gates player | dl-03 |
| `circuit` | a few gates laid out from a small netlist (at most 6 inputs and 12 gates), evaluated by the same Python reference as the truth tables, with its table of rows | dl-04, dl-06, dl-07, dl-08 (static drawings); cft-01, cft-05 |
| `kmap` | a K-map from the same truth table data, every cell and group checked against the table; `--steps` and `--answer` for the stepper and the predict | dl-05 |
| `bits`, `bit-states` | a row of bits read unsigned, signed or hex, and a table of every pattern for the kit's bit register; `--answer read` marks the reading | dl-01, dl-02, dl-07, dl-08 |
| `wheel` | the n-bit number wheel, with both the unsigned and the signed reading, and an optional step | dl-02 |
| `wave`, `fsm` | waveforms and state machines | the next course (see its blueprint) |
| `folder` | regenerates every picture listed in a lesson's `run.toml`; `--check` fails on any drift | every lesson |

Still missing: no drawer this course needs. dl-03's worked example circuit is
not drawn yet; `circuit` can now draw it. The limits of the existing drawers
that the builders worked around (the `circuit` size cap, no `--answer` on
`circuit` or `wheel`, the `kmap` sum line's step, and the rest) are listed in
"Follow-ups for the drawers and kit" at the end of this file.

**Floating point.** The GATE EC syllabus lists floating-point numbers; this
course has no lesson and no Go deeper note on them. R1's scope is fixed at 8
lessons (C7), and a short floating-point note is the kind that ends up wrong.
The design-architect seat asks the chair to add a lesson "Fractions and
floating point" to "How a processor works" when that course's blueprint is
written, as a curriculum map change (C6). Until then the gap stays recorded
here and in the coverage table.

## Lab after gate G8 (not part of this course's release)

The curriculum map lists one lab for this course, a gates truth table and a full
adder run in a simulator. It waits for gate G8 and is not planned here.

## Proposed catalog file

To be applied to `scripts/knowledge_catalog/digital-logic.toml` after W0-1
merges. This block has not been validated by any committed check; it must be
validated when it is applied.

```toml
title = "Digital logic"
level = "S"
tagline = "From bits to a tiny ALU: numbers, gates, algebra and the blocks every chip is built from."
outcomes = "read and convert binary and hex, add signed numbers and spot overflow, turn a truth table into a simplified circuit, and trace how multiplexers, adders and a tiny ALU compute their outputs."

lessons = [
  {id = "dl-01", slug = "bits-binary-and-hex", title = "Bits, binary and hex", level = "S", status = "planned", tagline = "Eight switches, 256 patterns, and a shorter way to write them.", prerequisites = [], kit = ["bits", "stepper", "quiz"]},
  {id = "dl-02", slug = "twos-complement", title = "Negative numbers: two's complement", level = "S", status = "planned", tagline = "How the same bits hold negative numbers, and why carry is not overflow.", prerequisites = ["dl-01"], kit = ["bits", "stepper", "quiz"]},
  {id = "dl-03", slug = "gates-and-truth-tables", title = "Gates and truth tables", level = "S", status = "planned", tagline = "Six small rules, every input written down, and one gate that builds the rest.", prerequisites = ["dl-01"], kit = ["gates", "stepper", "quiz"]},
  {id = "dl-04", slug = "boolean-algebra", title = "Boolean algebra and De Morgan's laws", level = "S", status = "planned", tagline = "Algebra for 0 and 1, and the rule for breaking a bar.", prerequisites = ["dl-03"], kit = ["gates", "stepper", "quiz"]},
  {id = "dl-05", slug = "k-maps", title = "Simplifying with K-maps", level = "S", status = "planned", tagline = "A truth table folded so that neighbours differ by one input.", prerequisites = ["dl-04"], kit = ["stepper", "gates", "quiz"]},
  {id = "dl-06", slug = "multiplexers-and-decoders", title = "Multiplexers, decoders and encoders", level = "S", status = "planned", tagline = "Choosing one input, lighting one output, and naming the one that is on.", prerequisites = ["dl-01", "dl-03", "dl-04"], kit = ["gates", "bits", "stepper", "quiz"]},
  {id = "dl-07", slug = "adders", title = "Adders: half, full and ripple carry", level = "S", status = "planned", tagline = "Adding with gates, and why a wider adder is a slower one.", prerequisites = ["dl-01", "dl-03"], kit = ["gates", "bits", "stepper", "quiz"]},
  {id = "dl-08", slug = "comparators-and-alu", title = "Comparators and a tiny ALU", level = "S", status = "planned", tagline = "Comparing by subtracting, and one block that adds, subtracts, ANDs and ORs.", prerequisites = ["dl-02", "dl-06", "dl-07"], kit = ["bits", "stepper", "quiz"]},
]
```

## Follow-ups for the drawers and kit

Gaps the Wave 1 builders met, each recorded in the lesson's fact-check file.
None blocked a lesson; each was worked around as its row says.

- `kmap`: the sum line under a map has no step number, so under `--steps` it
  shows from step 1 while the group it reads appears later; giving it the
  last group's step would fix every map (dl-05).
- `circuit`: at most 6 inputs and 12 gates, and no stored per-step states, so
  a 4-bit ripple-carry adder or the tiny ALU cannot be drawn (dl-07, dl-08).
- `circuit`: no `--answer` option, so a page wraps the circuit's table in an
  answer mark of its own (dl-04).
- `circuit`: layout with several outputs: a fourth output crossed the picture
  with long wires (dl-04), and with four outputs two value labels along the
  bottom overlap (dl-08).
- `wheel`: no `--answer` option, so a wheel drawn with a step cannot sit in a
  predict moment without hiding the whole wheel (dl-02).
- `bits`: every box is labelled as a bit with a place weight and the row is
  read as a number, so status flags cannot be drawn as a row (dl-08).
- `bit-states`: marking the reading columns of the 256-row table as answers
  adds about 13 KB, so the page hides the whole fold instead (dl-01).
- Kit: no link from a stepper to a `gates` player, so a stepper's rows and a
  circuit's inputs cannot move together (dl-04).
- Kit: a `gates` player and a `bits` row cannot share buttons without a page
  script (dl-06).
