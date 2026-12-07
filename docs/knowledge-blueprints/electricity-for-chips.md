# Blueprint: Electricity for chips

Course slug: `electricity-for-chips`. Track: How chips work, first course.
Level: A/S, per lesson. Lessons: 7. Release: Wave 2 (C23). G3 owner seat:
physical-design-engineer. Written 2026-12-07 by the blueprint writer (agent). Read by the owner seat
(physical-design-engineer, agent check) on 2026-12-07; its required changes
are applied.

The course defines, once, the electrical words later courses (Semiconductors
to Low power design) link to and never redefine (C14).

## Course outcomes

Catalog `outcomes` string (follows "You will be able to "): "compute currents,
voltages and resistances in small circuits, compute how much charge a
capacitor holds and how long a resistor takes to fill it, explain why longer
wires are slower and where a chip's heat comes from, and check whether a
digital signal is still read correctly when noise is added."

## Who it is for, and before this

For anyone (ec-01, 02, 03, 06): a class 10 student with school algebra. For
students (ec-04, 05, 07): the exponential curve, CV²f and margins. C5's form
throughout.

Before this: school arithmetic and powers of ten; `inside-a-chip` (live) is a
gentle start, not a prerequisite.

## Suggested order and prerequisite graph

The lesson order, ec-01 to ec-07. Each edge points to an earlier lesson:

```
ec-01 Charge, voltage and current     (none)
ec-02 Resistance and Ohm's law        <- ec-01
ec-03 Capacitors store charge         <- ec-01
ec-04 RC charging                     <- ec-02, ec-03
ec-05 Power and energy                <- ec-02, ec-04
ec-06 A signal is a voltage           <- ec-01
ec-07 Noise and margins               <- ec-04, ec-06
```

Warm-ups retrieve from a prerequisite; "two lessons back" follows the route
(C8). For ec-01 and ec-02 both retrieve from `inside-a-chip`. This is a
documented exception to C8, accepted at G3 on 2026-12-07: cfe-11 and cfe-12
hold dated facts and no objectives, and `inside-a-chip` already teaches
switches in a row and side by side and that current needs a loop with no gap.

## Total time

About 12 minutes per lesson, about 85 minutes in all, plus about 15 for the
whole-course check. Pages show the computed "About N minutes".

## Whole-course check (course page, 10 questions)

New numbers throughout; one label above: "teaching model, not a real process".

1. (ec-01) 0.25 A for 8 s: charge, and about how many electrons?
   Worked answer: 2 C; 2 / (1.6 x 10^-19) = 1.25 x 10^19.
2. (ec-01) 5 C through a 0.9 V supply: energy gained?
   Worked answer: E = QV = 4.5 J.
3. (ec-02) 0.9 V across 1.5 kΩ, then with 3 kΩ added in parallel: currents?
   Worked answer: 0.6 mA; 1.5 kΩ parallel 3 kΩ is 1 kΩ, so 0.9 mA.
4. (ec-02) A wire twice as long and twice as wide, same thickness?
   Worked answer: R = ρL/A; L and A both double: unchanged.
5. (ec-03) 8 fF charged to 0.75 V. Charge, in electrons?
   Worked answer: Q = CV = 6 fC, about 37,500 electrons.
6. (ec-04) 3 kΩ, 20 fF, a 0 to 1.0 V step: τ, v at 120 ps, time to 0.5 V?
   Worked answer: 60 ps; 1 - e^-2 = 0.865 V; τ ln 2 = 41.6 ps.
7. (ec-04) A wire's own RC is 12 ps. Made 2.5 times as long?
   Worked answer: R and C each grow 2.5 times: 6.25 x 12 = 75 ps.
8. (ec-05) α = 0.15, 3 fF, 0.9 V, 2 GHz: dynamic power, and at 0.6 V?
   Worked answer: αCV²f = 0.729 µW; 0.324 µW.
9. (ec-06) Line at 0.5 V; samples 0.31, 0.58, 0.49, 0.77 V: bits?
   Worked answer: 0, 1, 0, 1.
10. (ec-07) VOH 1.6, VIH 1.2, VIL 0.6, VOL 0.2 V: margins? A 0 at VOL picks
    up 0.45 V: read as 0?
    Worked answer: 0.4 V each; 0.65 V is above VIL: not certain.

## Coverage check against the GATE syllabus (planning only, never on pages)

Read 2026-12-07: GATE 2026 EC Sections 2 and 4; EE Sections 2, 3, 9 (G1, G2).

| Topic | Covered by |
|---|---|
| EE: voltage sources, R, C | ec-01 to ec-03 (current and dependent sources, L, M: gap) |
| EE: KCL, KVL | ec-02 |
| Node, mesh, superposition, Thevenin, Norton, reciprocity, maximum power | ec-04 Go deeper, Thevenin only (rest: gap) |
| EC: RC time domain; EE: DC transients | ec-04 (RL, RLC, Laplace: gap) |
| Phasors, AC, complex power, 2-port, wye-delta, resonance, three phase | gap |
| EE: capacitance of simple shapes, dielectric | ec-03 (Coulomb's law: gap) |
| EC: resistivity | ec-02 (mobility: Semiconductors) |
| Schmitt triggers | ec-07 Go deeper |
| A/D, D/A, sample and hold | gap (Analog and mixed signal) |

## Sources

Opened 2026-12-07, free, no login: HTML with WebFetch; PDFs (binary to
WebFetch) downloaded from the same URL and read with `pdftotext`.
Cited, never copied; no worked example uses a source's numbers except four
cited constants: copper's resistivity at 20 °C (K12: 1.678 x 10^-8 Ω·m, used
as 1.68 x 10^-8), the electron's charge (K1: about 1.6 x 10^-19 C) and the
plate capacitor constant 0.0885 pF per cm and air's relative permittivity 1.0006 (K13; the 0.0885 read from the formula image).

| Id | Source | Access | Licence |
|---|---|---|---|
| K1 | Tony R. Kuphaldt, Lessons in Electric Circuits, Vol. I (DC), ch. 1 "Basic Concepts of Electricity", https://www.ibiblio.org/kuphaldt/electricCircuits/DC/DC_1.html | free, no login | CC BY (footer) |
| K2 | Same book, ch. 2 "Ohm's Law", https://www.ibiblio.org/kuphaldt/electricCircuits/DC/DC_2.html | free, no login | CC BY |
| K5 | Same book, ch. 5 "Series and Parallel Circuits", https://www.ibiblio.org/kuphaldt/electricCircuits/DC/DC_5.html | free, no login | CC BY |
| K6 | Same book, ch. 6 "Divider Circuits and Kirchhoff's Laws", https://www.ibiblio.org/kuphaldt/electricCircuits/DC/DC_6.html | free, no login | CC BY |
| K12 | Same book, ch. 12 "Physics of Conductors and Insulators", https://www.ibiblio.org/kuphaldt/electricCircuits/DC/DC_12.html | free, no login | CC BY |
| K13 | Same book, ch. 13 "Capacitors", https://www.ibiblio.org/kuphaldt/electricCircuits/DC/DC_13.html | free, no login | CC BY |
| K16 | Same book, ch. 16 "RC and L/R Time Constants", https://www.ibiblio.org/kuphaldt/electricCircuits/DC/DC_16.html | free, no login; equations are images | CC BY |
| KD3 | Same author, Vol. IV (Digital), ch. 3 "Logic Gates", https://www.ibiblio.org/kuphaldt/electricCircuits/Digital/DIGI_3.html | free, no login | CC BY |
| A1 | MIT OCW 6.002 (Spring 2007), L1 "Introduction and lumped circuit abstraction", https://ocw.mit.edu/courses/6-002-circuits-and-electronics-spring-2007/f6ad70417c73f585b7ca065153d25d25_6002_l1.pdf | as A4 | as A4 |
| A2 | Same course, L2 "Basic circuit analysis method (KVL and KCL method)", https://ocw.mit.edu/courses/6-002-circuits-and-electronics-spring-2007/99b2a662083d1b1f487c55ea0f0d0220_6002_l2.pdf | as A4 | as A4 |
| A4 | MIT OCW 6.002 Circuits and Electronics (Spring 2007; Agarwal and Lang), L4 "The digital abstraction", https://ocw.mit.edu/courses/6-002-circuits-and-electronics-spring-2007/f648f9566bf6a6c85b52c43afedf2e20_6002_l4.pdf | free, no login; pdftotext | CC BY-NC-SA 4.0 (footer) |
| A12 | Same course, L12 "Capacitors and first-order systems", https://ocw.mit.edu/courses/6-002-circuits-and-electronics-spring-2007/84f4b553fc6a1ddd7007465041c4e213_6002_l12.pdf | as A4 | as A4 |
| A13 | Same course, L13 "Digital circuit speed", https://ocw.mit.edu/courses/6-002-circuits-and-electronics-spring-2007/93f7f25de3c5baf4c514b8add531fa3f_6002_l13.pdf | as A4 | as A4 |
| A22 | Same course, L22 "Energy and power", https://ocw.mit.edu/courses/6-002-circuits-and-electronics-spring-2007/62cc78db14ad37dede55c361711ba2ae_6002_l22.pdf | as A4 | as A4 |
| D14 | MIT OCW 6.012 Microelectronic Devices and Circuits (Fall 2005), L14, https://ocw.mit.edu/courses/6-012-microelectronic-devices-and-circuits-fall-2005/6bec6dd1b07b02a1a84098b78f068cc3_lec14.pdf | as A4 | CC BY-NC-SA 4.0 (course footer) |
| C11 | MIT OCW 6.884 Complex Digital Systems (Spring 2005; Asanovic, Arvind), L11 "Power", https://ocw.mit.edu/courses/6-884-complex-digital-systems-spring-2005/a5b7f72687b2d269fed647330d539f48_l11_power.pdf | as A4 | CC BY-NC-SA 4.0 (course footer) |
| M2 | MIT OCW 6.004 Computation Structures (Spring 2017), 2.1 Annotated Slides "The Digital Abstraction", https://ocw.mit.edu/courses/6-004-computation-structures-spring-2017/pages/c2/c2s1/ | free, no login | CC BY-NC-SA 4.0 |
| W1 | J. McNeill, "Bandwidth - risetime relationship" (handout), Worcester Polytechnic Institute, https://users.wpi.edu/~mcneill/handouts/BW-tr.pdf | free, no login; pdftotext | not stated |
| X8 | Cornell ECE 4740 Digital VLSI Design, Lecture 8 "Static power consumption and CMOS fabrication", https://ocw.ece.cornell.edu/files/2019/06/4740_lecture08-CMOS-fabrication.pdf | free, no login; pdftotext | not stated (site footer "Copyright © 2017") |
| X9 | Same course, Lecture 9 "Wire models", https://ocw.ece.cornell.edu/files/2019/06/4740_lecture09-wire-models.pdf | as X8 | as X8 |
| W-NM | Wikipedia, "Noise margin", https://en.wikipedia.org/w/index.php?title=Noise_margin&oldid=1375874997 | background only | CC BY-SA 4.0 |
| W-ELM | Wikipedia, "Elmore delay", https://en.wikipedia.org/w/index.php?title=Elmore_delay&oldid=1342554549 | background only | CC BY-SA 4.0 |
| G1 | GATE 2026 EC syllabus, https://gate2026.iitg.ac.in/doc/GATE2026_Syllabus/EC_2026_Syllabus.pdf | as A4 | coverage only |
| G2 | GATE 2026 EE syllabus, https://gate2026.iitg.ac.in/doc/GATE2026_Syllabus/EE_2026_Syllabus.pdf | as G1 | coverage only |

Chapters of one book count as one source, both for the 2 to 4 sources per row
and for "two independent sources per lesson" (C15). Kuphaldt Vol. I and Vol.
IV are one author.

Opened, not used: 6.002 L23; 6.004 3.1; Wikipedia "RC time constant" (oldid 1379216639).
Not cited: OpenStax College Physics 2e and University
Physics Vol. 2: opened 2026-12-07 and dropped. Each page states CC BY-NC-SA
4.0 and that the book may not be ingested into large language models or
generative AI offerings without OpenStax's prior written permission. Could not be opened: All About Circuits textbook pages (HTTP
403 to automated reading, not worked around; the same Kuphaldt text is cited
from ibiblio); 6.374 slides (the OCW page points off site); 6.012 Fall 2009
L16 (found by search, not opened).

Caution: D14 gives an ideal CMOS gate zero static power, and A22's static term is
a resistor-load gate's, not leakage. ec-05 cites C11 and X8 for leakage and static power,
and A22 only for CV² per cycle and CV²f.

## Lesson rows

### ec-01: Charge, voltage and current

- **Slug:** `charge-voltage-current`
- **Tagline:** What moves in a wire, what pushes it, and how fast it flows.
- **Level:** A. **Prerequisites:** none.
- **Objectives:**
  - O1 Compute a current from charge and time (I = Q/t), and charge from current and time.
  - O2 Compute the energy a charge gains or gives up across a voltage (E = QV).
  - O3 Predict the current at any point of a single closed loop, and its conventional direction.
- **Misconception:** "Current is used up as it goes round: less comes back
  than leaves." Fix: in one loop the current is the same everywhere; a
  resistor or lamp takes energy from the charge, not the charge (K1).
- **Warm-up:** none (lesson 1).
- **Central picture:** a 1.5 V source, a switch and a 500 Ω resistor, with
  meters before and after it and on the return wire. Predict: "the meter
  before reads 3 mA; the one after?" (3 mA). Second state: switch open.
- **Drawn by:** needs drawer: schematic.
- **Kit:** `stepper`, `quiz`.
- **Stops:**
  1. Charge and the coulomb: an electron carries 1.6 x 10^-19 C.
  2. Current is charge per second: the ampere.
  3. Conventional current runs + to -, against the electrons.
  4. Voltage is energy per charge between two points; ground is the shared zero.
  5. A closed loop, and the same current all the way round.
  6. A chip's supply voltage, VDD, and ground.
- **Worked example:** 3 mA for 2 s moves 6 mC, about 3.75 x 10^16 electrons;
  through 1.5 V they gain E = QV = 9 mJ.
- **Try it:** open and close the switch; step through the three meters, each reading the same current.
- **Check yourself:**
  1. (O1) 0.5 mA for 4 s. Charge? Answer: 2 mC.
  2. (O2) 3 C through 1.2 V. Energy? Answer: 3.6 J.
  3. (O3, misconception) The meter before a lamp reads 0.3 A. After it? Answer: 0.3 A.
  4. (O3) Electrons leave the - terminal. Conventional current? Answer: from +, round the loop, to -.
  5. (O2) X is 0.8 V and Y 0.3 V above ground. Voltage between them? Answer: 0.5 V.
  6. (two lessons back, exception: `inside-a-chip`) Two switches in a row: why is the lamp dark when either is off? Answer: an open switch is a gap; current needs a loop with no gap.
- **Terms:** electric charge, coulomb, current, ampere, conventional current, voltage, volt, ground, supply voltage (VDD).
- **Recorded run:** none.
- **Simplified model:** "Simplified model: ideal source and meters; wires with no resistance."
- **Go deeper:** drift: each electron moves slowly while the push travels along the wire almost at once (K1).
- **Sources:** K1, A1, A2, D14.
- **Passes:** check pass. No domain pass.

### ec-02: Resistance and Ohm's law

- **Slug:** `ohms-law`
- **Tagline:** The push, the flow, and what holds it back, wires included.
- **Level:** A. **Prerequisites:** ec-01.
- **Objectives:**
  - O1 Compute current, voltage or resistance with V = IR.
  - O2 Compute the resistance of series and parallel resistors, and the middle voltage of a divider.
  - O3 Explain with R = ρL/A why a longer or thinner wire has more resistance.
- **Misconception:** "A wire is a perfect conductor with no resistance." Fix:
  R = ρL/A; a chip wire is so thin that 1 mm of it can have hundreds of ohms.
- **Warm-up:** none (lesson 2).
- **Central picture:** 1.0 V across 1 kΩ (top) and 3 kΩ (bottom) in series,
  middle voltage and current labelled; a second drawing puts them in parallel.
  Predict: "the middle node's voltage?" (0.75 V).
- **Drawn by:** needs drawer: schematic.
- **Kit:** `stepper`, `quiz`.
- **Stops:**
  1. Resistance, the ohm, and Ohm's law for ohmic parts.
  2. Series: one current, resistances add, voltages add up to the supply (KVL).
  3. The voltage divider.
  4. Parallel: one voltage, currents add at a junction (KCL), total below the smallest.
  5. Resistivity: R = ρL/A.
- **Worked example:** series 4 kΩ, 0.25 mA, 0.75 V and 0.25 V. Parallel 750 Ω,
  1.33 mA. Copper wire 1 mm long, 0.1 µm by 0.2 µm: 1.68 x 10^-8 x 10^-3 /
  (2 x 10^-14) = 840 Ω (teaching model; bulk copper at 20 °C, K12).
- **Try it:** step between the series and parallel drawings; compare currents.
- **Check yourself:**
  1. (O1) 2 V across 500 Ω? Answer: 4 mA.
  2. (O1) 0.6 V drives 0.2 mA. Resistance? Answer: 3 kΩ.
  3. (O2) 2 kΩ in parallel with 2 kΩ? Answer: 1 kΩ.
  4. (O2) 2 kΩ over 2 kΩ on 1.2 V. Middle voltage? Answer: 0.6 V.
  5. (O3, misconception) A copper wire on a chip, 0.5 mm long and 0.1 µm by 0.2 µm. Is its resistance near 0 Ω? Answer: no, about 420 Ω.
  6. (two lessons back, exception: `inside-a-chip`) The OR lamp's two switches side by side: series or parallel? Answer: parallel.
- **Terms:** resistance, ohm, resistor, Ohm's law, series, parallel, voltage divider, Kirchhoff's voltage law, Kirchhoff's current law, resistivity.
- **Recorded run:** none.
- **Simplified model:** "Simplified model: ideal source, ohmic resistors, bulk copper at 20 °C."
- **Go deeper:** parts that do not obey Ohm's law (K2); resistivity rises with temperature (K12); the current divider (K6).
- **Sources:** K2, K5, K6, K12 (one book), A2.
- **Passes:** check pass. No domain pass.

### ec-03: Capacitors store charge

- **Slug:** `capacitors`
- **Tagline:** Two plates, a gap, and why voltage cannot jump.
- **Level:** A. **Prerequisites:** ec-01.
- **Objectives:**
  - O1 Compute the charge on a capacitor (Q = CV), and C from Q and V.
  - O2 Predict how capacitance changes with plate area, gap and insulator (C = κε0A/d).
  - O3 Explain why a wire and the inputs it drives must fill with charge before their voltage changes, and compute the time at a given current (Δt = CΔV/I).
- **Misconception:** "A capacitor's voltage can change instantly, like a
  switch." Fix: V = Q/C, and charge arrives only as current, so a change takes
  time: i = C dv/dt (K13, A12).
- **Warm-up:** from ec-01: "2 mA flows for 3 µs. Charge?" (6 nC).
- **Central picture:** a capacitor joined to 1.0 V through a switch, its
  charge labelled; beside it Q against V for 2 fF and 4 fF. Predict: "the
  voltage doubles: the charge?" (doubles).
- **Drawn by:** needs drawer: schematic; needs drawer: plot (`line`).
- **Kit:** `stepper`, `quiz`.
- **Stops:**
  1. Two conductors and an insulator, the dielectric.
  2. Q = CV and the farad; chips use femtofarads.
  3. Bigger plates, smaller gap, better insulator: more capacitance.
  4. Charge needs current, so voltage takes time: I = CΔV/Δt.
  5. Everything a gate's output drives is capacitance it must fill: the inputs of the next gates, the wire between, and a little at the gate's own output. Together they are the load capacitance (D14).
- **Worked example:** 2 fF at 1.0 V holds 2 fC, about 12,500 electrons
  (teaching model). Raising it 1.0 V in 20 ps needs 0.1 mA on average. Plates
  of 1 mm² with a 1 µm air gap: 0.0885 x 1.0006 x 0.01 / 10^-4 = 8.85 pF (K13);
  half the gap, twice the C.
- **Try it:** step plate area and gap (C computed by the drawer); watch C and Q.
- **Check yourself:**
  1. (O1) 5 fF at 0.8 V? Answer: 4 fC.
  2. (O1) 3 pC at 1.5 V. Capacitance? Answer: 2 pF.
  3. (O2) Area doubled, gap halved? Answer: four times the capacitance.
  4. (O3, misconception) A 10 fF wire must rise 1 V; the driver gives at most 0.1 mA. Shortest time? Answer: 100 ps.
  5. (O3) Why is a gate driving four inputs slower than one driving one? Answer: more load capacitance, same current.
  6. (two lessons back: ec-01) 4 mA for 5 s. Charge? Answer: 20 mC.
- **Terms:** capacitor, capacitance, farad, dielectric, load capacitance.
- **Recorded run:** none.
- **Simplified model:** "Simplified model: an ideal capacitor that never leaks, plates with no edge effects, and a gate's whole load drawn as one capacitor to ground."
- **Go deeper:** capacitors in series and parallel, leakage, working voltage (K13); a transistor's gate is a capacitor (A12).
- **Sources:** K13, A12, D14.
- **Passes:** check pass, reading stop 5 against the physical design trap list.

### ec-04: RC charging: why every wire is slow

- **Slug:** `rc-charging`
- **Tagline:** A resistor filling a capacitor: fast at first, then slower and slower.
- **Level:** S. **Prerequisites:** ec-02, ec-03.
- **Objectives:**
  - O1 Compute τ = RC and the capacitor voltage at any time from v = V(1 - e^(-t/RC)).
  - O2 Compute the time to reach a level: halfway at 0.69RC; 10% to 90% (the rise time) in 2.2RC.
  - O3 Explain why doubling a wire's length about quadruples the wire's own RC.
- **Misconception:** "The capacitor fills at a steady rate and is full after
  one time constant." Fix: the current falls as the voltage rises; 63% after
  τ, 99.3% after 5τ, and never quite all (K16, A13).
- **Warm-up:** from ec-02: "0.5 V across 2 kΩ. Current?" (0.25 mA).
- **Central picture:** v(t) for a 1.0 V step, 2 kΩ, 50 fF, marks at τ to 5τ
  and halfway, beside the circuit. Predict: "v at τ = 100 ps?" (0.63 V).
- **Drawn by:** needs drawer: plot (`rc`, marks from the inverse); needs
  drawer: schematic.
- **Kit:** `stepper`, `quiz`.
- **Stops:**
  1. The first instant: the empty capacitor is at 0 V, so I = V/R.
  2. The curve: v = V(1 - e^(-t/RC)).
  3. The time constant: 63, 86, 95, 98 and 99.3% after 1 to 5 τ.
  4. Halfway (0.69RC) and the rise time, 10% to 90% (2.2RC; W1).
  5. Discharging is the mirror: 37% left after τ.
  6. A wire is an R and a C: twice as long doubles both, so the wire's own RC grows four times (X9).
- **Worked example:** τ = 2 kΩ x 50 fF = 100 ps (teaching model): 0.632 V at
  τ, halfway 69.3 ps, rise time 219.7 ps, first current 0.5 mA. The
  ec-02 wire (840 Ω) with 0.2 pF (teaching model, not a real process): RC
  168 ps; at 2 mm, 1680 Ω and 0.4 pF give 672 ps.
- **Try it:** step R through 1, 2, 4 kΩ; halfway moves 34.7, 69.3, 138.6 ps.
- **Check yourself:**
  1. (O1) 5 kΩ and 20 fF. τ? Answer: 100 ps.
  2. (O1, misconception) Charging to 1.0 V: full after one τ? Answer: no, 0.63 V; 0.95 V after 3τ.
  3. (O2) τ = 40 ps. Time to halfway? Answer: 27.7 ps.
  4. (O3) A wire's own RC is 30 ps. Length tripled, same width and thickness? Answer: 270 ps.
  5. (O1) Discharging from 1.0 V, τ = 1 ns: v at 1 ns? Answer: 0.37 V.
  6. (two lessons back: ec-02) A wire twice as long and half as wide. Resistance? Answer: four times.
- **Terms:** RC circuit, time constant, rise time (`<dfn>`: "the time a rising edge takes to go from 10% to 90% of its step").
- **Recorded run:** none.
- **Simplified model:** "Simplified model: one resistor and one capacitor and an instant step; only the wire's own R and C, with no driver resistance and no load at the far end. A real wire spreads its R and C along its length."
- **Go deeper:** a resistor network driving one capacitor reduces to one source and one resistor (Thevenin; K16, A13); time to any logic level from the RC solution (A13); a wire whose R and C are spread along it reaches halfway sooner than the lumped model says, about half the lumped figure (X9; W-ELM background only).
- **Sources:** K16, A13, W1, X9.
- **Note for the builder:** say "the time to reach halfway", never
  "propagation delay" (cft-05). A13's "t_r" (time to VOH) is a different
  measure; the fact-check file cites A13 only for the RC solution.
- **Passes:** check pass and a separate domain pass (timing: wire delay).

### ec-05: Power and energy: where the heat comes from

- **Slug:** `power-and-energy`
- **Tagline:** Every switch fills and empties a capacitor, and half the energy turns to heat each way.
- **Level:** S. **Prerequisites:** ec-02, ec-04.
- **Objectives:**
  - O1 Compute the power in a resistor (P = VI = I²R = V²/R) and energy from power and time.
  - O2 Compute the energy of one charge and discharge (CV²) and a node's dynamic power αCV²f.
  - O3 Explain dynamic and static power, and predict how each changes with voltage and switching rate.
- **Misconception:** "Halving the supply voltage halves the power." Fix:
  dynamic power goes with V²: half the voltage, a quarter of it (A22, C11).
- **Warm-up:** from ec-03 (via ec-04): "4 fF at 1.0 V: charge?" (4 fC).
- **Central picture:** C charged through R, emptied through a second R; while
  charging, energy from the source (to CV²), stored (to CV²/2), heat (to
  CV²/2). Predict: "R doubles: final heat?" (the same; it only takes longer).
- **Drawn by:** needs drawer: plot (`rc` energy quantities, states R and 2R);
  needs drawer: schematic.
- **Kit:** `stepper`, `quiz`.
- **Stops:**
  1. Power is energy per second: the watt and the joule.
  2. A resistor turns energy into heat: P = VI = I²R = V²/R.
  3. Filling a capacitor takes CV² from the supply; CV²/2 is stored.
  4. Emptying it turns the stored half into heat: each 0 to 1 to 0 costs CV².
  5. Dynamic power αCV²f: α the share of cycles with a charge, f cycles per second.
  6. Static power flows while nothing switches: transistors that are off still leak a little current (C11, X8).
- **Worked example:** 1.0 V across 2 kΩ: 0.5 mW; for an hour, 1.8 J. A 2 fF
  node at 1.0 V: 2 fJ per charge, 1 fJ heat charging, 1 fJ discharging. At
  α = 0.1, f = 1 GHz: 0.2 µW; 10^8 such nodes, 20 W; at 0.5 V, 5 W. Leakage
  of 10 nA per gate at 1.0 V for 10^8 gates: 1 W with no switching. Teaching
  model, not a real process.
- **Try it:** step V (1.0, 0.5 V) and f (1, 0.5 GHz); compare the power readout.
- **Check yourself:**
  1. (O1) 3 mA through 200 Ω? Answer: 1.8 mW.
  2. (O2) 5 fF, 0.8 V: energy per charge, heat while charging? Answer: 3.2 fJ, 1.6 fJ.
  3. (O3, misconception) Supply 1.2 V to 0.6 V, all else equal: dynamic power? Answer: a quarter.
  4. (O2) α = 0.2, 10 fF, 1 V, 500 MHz? Answer: 1 µW.
  5. (O3) Nothing switches. What power remains? Answer: static power (leakage).
  6. (two lessons back: ec-03) 6 fF at 0.5 V. Charge? Answer: 3 fC.
- **Terms:** power, watt, energy, joule, dynamic power ("power drawn because signals switch, mostly to charge and discharge capacitance"), static power ("power drawn while nothing switches"), activity factor ("the share of cycles in which a node charges from 0 to 1"), leakage ("the small current that still flows through a transistor that is off").
- **Recorded run:** none.
- **Simplified model:** "Simplified model: full charge and discharge, no current through both switches at once, leakage one fixed number."
- **Go deeper:** short-circuit current and other leakage paths, named only; leakage rises steeply with temperature (C11, X8); cutting power: less switching, capacitance, voltage or rate (C11).
- **Sources:** K2, A22, C11, X8.
- **Note for the builder:** C11 counts transitions per cycle at ½CV² each;
  α here counts 0 to 1 charges at CV² each. They agree (the fact-check file
  shows it). CMOS circuits and Low power design link to this convention and do
  not restate α another way.
- **Passes:** check pass and a separate domain pass (device: static power and leakage).

### ec-06: A signal is a voltage: analog and digital

- **Slug:** `analog-and-digital`
- **Tagline:** One wire, one voltage, and two ways to read it.
- **Level:** A. **Prerequisites:** ec-01.
- **Objectives:**
  - O1 Explain how a voltage that changes in time carries information on one wire.
  - O2 Predict the bit a receiver reads, given one dividing line at half the supply.
  - O3 Explain why a digital value survives many copies while an analog value gathers error at each.
- **Misconception:** "A 1 is exactly the supply voltage and a 0 exactly 0 V."
  Fix: each bit is a range; on a 1.0 V chip, 0.94 V and 0.88 V are both 1
  (KD3, A4).
- **Warm-up:** from ec-01: "A wire is at 0.8 V. Measured from which point?"
  (ground).
- **Central picture:** a slowly changing voltage over 0 to 1.0 V, a dashed
  line at 0.5 V, and the bit read at each sample. Predict: "the marked sample
  is 0.62 V: the bit?" (1). Second view: an analog 0.40 V copied through five
  stages adding 0.03 V each, beside a digital chain that starts at the same
  0.40 V.
- **Drawn by:** needs drawer: plot (`sines`, `read`, `steps`).
- **Kit:** `stepper`, `quiz`.
- **Stops:**
  1. Information on a wire: a voltage that changes in time.
  2. Analog: every voltage means something.
  3. Digital: two ranges, read as 0 and 1.
  4. Copying: analog errors add up; digital stages send fresh levels.
  5. Many wires carry a number, one bit each.
- **Worked example:** line 0.5 V; 0.12, 0.47, 0.53, 0.91 V read 0, 0, 1, 1.
  The analog 0.40 V ends at 0.55 V after five copies, now above the line. The
  first digital stage receives 0.40 + 0.03 = 0.43 V, reads 0 and sends 0 V;
  each later stage receives 0.03 V, reads 0 and sends 0 V again, so no error
  builds up.
- **Try it:** step the five copies; the analog value drifts, the digital one does not.
- **Check yourself:**
  1. (O2) 0.71 V, line at 0.5 V? Answer: 1.
  2. (O2, misconception) An output sits at 0.94 V on a 1.0 V chip. A 1? Answer: yes; a 1 is a range.
  3. (O3) Analog 0.20 V, four copies adding 0.05 V each; a digital 0? Answer: 0.40 V; still 0.
  4. (O1) A sensor's output rises from 0.30 to 0.36 V. What changed? Answer: the measured quantity.
  5. (O3) Why does a digital copy not drift? Answer: each stage sends a fresh full level.
  6. (two lessons back: ec-04) 4 kΩ and 25 fF. τ? Answer: 100 ps.
- **Terms:** signal, analog signal, digital signal, logic level.
- **Recorded run:** none.
- **Simplified model:** "Simplified model: one dividing line at half the supply; real inputs have a band between."
- **Go deeper:** one line fails near the line, so real logic uses two (A4, M2); analog-to-digital converters (named only).
- **Sources:** A4, M2, KD3.
- **Passes:** check pass. No domain pass.

### ec-07: Noise, and why digital uses margins

- **Slug:** `noise-margins`
- **Tagline:** Senders promise more than receivers need, and the gap absorbs the noise.
- **Level:** S. **Prerequisites:** ec-04, ec-06.
- **Objectives:**
  - O1 Compute the high and low noise margins from VOH, VIH, VIL and VOL.
  - O2 Predict whether a signal with added noise is still read correctly.
  - O3 Explain why outputs have tighter limits than inputs, and compute how long a slow RC edge spends in the forbidden zone.
- **Misconception:** "Any voltage above half the supply is a safe 1." Fix:
  between VIL and VIH no bit is certain; safety is the margin between what a
  sender promises and a receiver needs (A4, M2, KD3).
- **Warm-up:** from ec-06: "One dividing line at 0.5 V: how is 0.48 V read?"
  (0, only just).
- **Central picture:** a 0 to 1.0 V axis with VOL = 0.1, VOH = 0.9, VIL =
  0.35, VIH = 0.65 V and the forbidden zone, beside a noisy 0, 1, 0. Predict:
  "a 1 at 0.9 V dips 0.2 V: still a 1?" (yes, 0.7 V). A second state, 0.3 V
  of noise, dips into the forbidden zone.
- **Drawn by:** needs drawer: plot (`steps`, `sines`, `sum`, bands, `read`;
  `rc` for the slow edge).
- **Kit:** `stepper`, `quiz`.
- **Stops:**
  1. Noise: unwanted voltage from a neighbouring wire or a supply dip (M2).
  2. Input limits VIL and VIH, and the forbidden zone between.
  3. Tighter output limits VOL and VOH.
  4. Noise margins: NMH = VOH - VIH, NML = VIL - VOL.
  5. A slow edge spends time in the forbidden zone.
- **Worked example:** teaching model, 1.0 V: NMH = NML = 0.25 V. A 0 sent at
  0.1 V with a 0.2 V bump: 0.3 V, below VIL, still 0. An RC edge with
  τ = 100 ps crosses 0.35 V at 43.1 ps and 0.65 V at 105.0 ps: 61.9 ps in the
  forbidden zone.
- **Try it:** step the noise through 0.1, 0.2, 0.3 V; watch samples turn "not certain".
- **Check yourself:**
  1. (O1) VOH = 1.1, VIH = 0.8, VIL = 0.4, VOL = 0.15 V. Margins? Answer: NMH 0.3 V, NML 0.25 V.
  2. (O2) Same levels: a 0 at 0.15 V picks up 0.3 V. Read as 0? Answer: not certain (0.45 V > VIL).
  3. (O2, misconception) In the worked model, is 0.55 V a valid 1? Answer: no; below VIH, in the forbidden zone.
  4. (O3) Why must VOH sit above VIH? Answer: else the high margin is zero or less.
  5. (O3) τ = 200 ps, worked levels. Time in the forbidden zone? Answer: 123.8 ps.
  6. (two lessons back: ec-05) 4 fF at 1.0 V: supply energy per charge? Answer: 4 fJ.
- **Terms:** noise; noise margin ("how much noise a bit can pick up and still be read right (NMH = VOH - VIH, NML = VIL - VOL)"); VIL ("the highest input voltage a receiver is sure to read as 0"); VIH ("the lowest input voltage a receiver is sure to read as 1"); VOL ("the highest voltage a sender puts out for a 0"); VOH ("the lowest voltage a sender puts out for a 1"); forbidden zone ("the inputs between VIL and VIH, read as neither bit for certain").
- **Recorded run:** none; the noise is a fixed sum of sines.
- **Simplified model:** "Simplified model: fixed levels and a chosen noise shape. Real levels depend on circuit, supply and temperature."
- **Go deeper:** gain above 1 in the forbidden zone restores levels (M2); the static discipline (A4); Schmitt triggers (KD3); faster edges couple more noise into neighbours (A13).
- **Sources:** A4, M2, KD3, A13. W-NM for background.
- **Passes:** check pass and a separate domain pass (device: logic levels and noise margins, which CMOS circuits and Static timing analysis reuse; timing: an edge's time in the forbidden zone).

## Words defined in this course

Defined once, in the lesson listed (C14); none clashes with another blueprint.

| Lesson | Terms |
|---|---|
| ec-01 | electric charge, coulomb, current, ampere, conventional current, voltage, volt, ground, supply voltage (VDD) |
| ec-02 | resistance, ohm, resistor, Ohm's law, series, parallel, voltage divider, Kirchhoff's voltage law, Kirchhoff's current law, resistivity |
| ec-03 | capacitor, capacitance, farad, dielectric, load capacitance |
| ec-04 | RC circuit, time constant, rise time |
| ec-05 | power, watt, energy, joule, dynamic power, static power, activity factor, leakage |
| ec-06 | signal, analog signal, digital signal, logic level |
| ec-07 | noise, noise margin, VIL, VIH, VOL, VOH, forbidden zone |

Owned elsewhere, used here in plain words: propagation delay (cft-05), clock
frequency (cft-04), bit (dl-01), threshold voltage (The MOSFET), slew (Cells
and libraries), crosstalk (Routing and signal integrity). CMOS circuits takes a
different slug for its noise-margin lesson (not `noise-margins`), shows how
VIL and VIH are found on the inverter's curve, and links to ec-07 without a
new definition.

## Questions settled at G3 (physical-design-engineer, 2026-12-07)

1. Track: How chips work.
2. ec-01, ec-02 two lessons back: `inside-a-chip`, a documented C8 exception.
3. OpenStax dropped; claims re-sourced; the electron volt cut.
4. Static power: C11 and X8; never A22 or D14.
5. This course owns `noise-margins`, noise margin, dynamic and static power, leakage, activity factor, rise time, load capacitance.
6. Distributed wire: kept in ec-04 Go deeper, from X9, "about half the lumped figure".
7. Levels: A for ec-01, 02, 03, 06; S for ec-04, 05, 07.
8. Teaching numbers (2 fF, 1.0 V, 840 Ω, 0.2 pF, 10 nA) stay, labelled; no PDK figures.

## Gaps and planned drawers

**Drawers.** No lesson starts until its drawers merge (C9, C10). Two new
`knowledge_draw.py` subcommands in the `folder` / `[[picture]]` flow:
`schematic` (ec-01 to ec-05, one pull request) and `plot` (ec-03 to ec-07, two
pull requests: `rc`, `line`, `steps`, bands, marks and states first, which
unblocks ec-03 to ec-05; then `sines`, `sum`, `read` for ec-06, ec-07).

**Registries.** `schematic` part kinds are a table of kind to (symbol drawer,
optional solver stamp); `solve = false` draws and labels without solving, so
later courses add diode, nmos and pmos kinds in their own pull requests. `plot` models are a table of name to (evaluate,
optional inverse, parameter list); a `[[mark]]` that solves for y needs a
model with an inverse (`rc`, `line`). A test per drawer adds a kind or model
without editing the core. The first pull requests ship only those listed.

**`schematic`: a small circuit, solved at build time.**
- Input: `--schematic FILE.toml --id --label [--format svg|html] [-o]` (not
  `--netlist`, which `circuit` uses for gates). Nodes on a coarse grid
  (`[[node]] name, x, y`, one named ground); parts (`[[part]] kind, a, b,
  value, label`): `source` (V), `resistor` (Ω), `capacitor` (F, optional
  stored voltage; or `kappa`, `area` in m² and `gap` in m instead of `value`,
  and the drawer computes C = kappa x 8.85 x 10^-12 x area / gap, K13),
  `switch`, `ammeter`, `voltmeter`, `wire`. `[[state]]` overrides switch
  positions and part values only, one stored state each; states never change
  topology: a different circuit is its own `[[picture]]`, and the stepper
  steps between drawings. `show` picks labels: node voltages, currents as
  conventional arrows, powers, charges.
- Layout and solving: a part joins two nodes on one row or column (else
  rejected); a `wire` may bend once; 0 Ω parts (closed switch, ammeter, wire)
  merge their nodes before modified nodal analysis; TOML values are read as
  decimal strings into `fractions.Fraction`; open switches and voltmeters are
  open; a capacitor is open, or a source at its stored voltage. Q = CV.
  Rejects floating nodes, loops of sources and more than 12 nodes. No colours;
  shapes carry `kd-*` classes.
- Outputs: svg, standard symbols, SI values to 3 significant figures, one
  group per state (`<id>-s<n>`); html, the same values as a table.
- Tests: known vectors (divider, parallel pair, series chain, the ec-01 and
  ec-02 examples, the 840 Ω wire); kappa 1, 1 mm², 1 µm gives 8.85 pF, half
  the gap twice the C; KCL at every node; source power equals resistor power;
  `folder --check`.

**`plot`: curves computed from an equation, never hand-drawn.**
- Input: `--spec FILE.toml --id --label [--format svg|html] [-o]`. Axes
  (quantity, unit, min, max, tick), `[[series]]` (a model and its
  parameters), `[[band]]`, `[[hline]]`, `[[vline]]`, `[[mark]]` (an x to
  evaluate or a y to solve for), `[[state]]` overrides.
- Models, evaluated in Python, none random: `rc` (v0, vf, r, c, t0; quantity
  `voltage`, `current`, `supply-energy`, `stored-energy` or `heat`):
  v = vf + (v0 - vf)e^(-(t - t0)/rc), inverse t = t0 + rc ln((v0 - vf)/(v - vf)),
  i = (vf - v0)/r e^(-(t - t0)/rc), supply energy vf·c·(v - v0), stored
  ½c(v² - v0²), heat their difference; `line`; `steps` (ideal levels);
  `sines` (offset plus amplitude, period, phase terms); `sum` of two series;
  `read` (samples at given x): with VIL and VIH, v <= VIL gives 0, v >= VIH
  gives 1, between gives "not certain"; with one line, v >= line gives 1;
  drawn as a row under the plot.
- Outputs: svg polyline from a fixed sample count (default 241), coordinates
  to 0.1 px, SI labels, caption "Drawn to explain; not a simulation run";
  html, a table of marks and `read` samples; one group per state.
- Tests: `rc` at τ is 1 - e^-1 of the step (1e-9 relative); inverse
  round-trips; τ ln 2 and τ ln 9; a full charge ends at c·vf², ½c·vf², ½c·vf²;
  all three `read` boundaries; ec-04 and ec-07 numbers; `folder --check`.
- Log y axis: later, not in the first pull request.

**Syllabus gaps.** Network theorems, node and mesh methods, RL and RLC, AC:
not covered; adding them is a curriculum map change (C6).

## Proposed catalog file

To be applied to `scripts/knowledge_catalog/electricity-for-chips.toml` after
W0-1 merges. Not validated by any committed check; validate when applied.

```toml
title = "Electricity for chips"
level = "A/S"
tagline = "Charge, voltage, resistors and capacitors: the electricity under every gate, wire and watt."
outcomes = "compute currents, voltages and resistances in small circuits, compute how much charge a capacitor holds and how long a resistor takes to fill it, explain why longer wires are slower and where a chip's heat comes from, and check whether a digital signal is still read correctly when noise is added."

lessons = [
  {id = "ec-01", slug = "charge-voltage-current", title = "Charge, voltage and current", level = "A", status = "planned", tagline = "What moves in a wire, what pushes it, and how fast it flows.", prerequisites = [], kit = ["stepper", "quiz"]},
  {id = "ec-02", slug = "ohms-law", title = "Resistance and Ohm's law", level = "A", status = "planned", tagline = "The push, the flow, and what holds it back, wires included.", prerequisites = ["ec-01"], kit = ["stepper", "quiz"]},
  {id = "ec-03", slug = "capacitors", title = "Capacitors store charge", level = "A", status = "planned", tagline = "Two plates, a gap, and why voltage cannot jump.", prerequisites = ["ec-01"], kit = ["stepper", "quiz"]},
  {id = "ec-04", slug = "rc-charging", title = "RC charging: why every wire is slow", level = "S", status = "planned", tagline = "A resistor filling a capacitor: fast at first, then slower and slower.", prerequisites = ["ec-02", "ec-03"], kit = ["stepper", "quiz"]},
  {id = "ec-05", slug = "power-and-energy", title = "Power and energy: where the heat comes from", level = "S", status = "planned", tagline = "Every switch fills and empties a capacitor, and half the energy turns to heat each way.", prerequisites = ["ec-02", "ec-04"], kit = ["stepper", "quiz"]},
  {id = "ec-06", slug = "analog-and-digital", title = "A signal is a voltage: analog and digital", level = "A", status = "planned", tagline = "One wire, one voltage, and two ways to read it.", prerequisites = ["ec-01"], kit = ["stepper", "quiz"]},
  {id = "ec-07", slug = "noise-margins", title = "Noise, and why digital uses margins", level = "S", status = "planned", tagline = "Senders promise more than receivers need, and the gap absorbs the noise.", prerequisites = ["ec-04", "ec-06"], kit = ["stepper", "quiz"]},
]
```
