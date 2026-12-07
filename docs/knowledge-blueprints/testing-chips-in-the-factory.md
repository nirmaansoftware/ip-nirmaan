# Blueprint: Testing chips in the factory

Course slug: `testing-chips-in-the-factory`. Track: Making chips. Level: For
anyone and For students, set per lesson. Planned lessons: 8. Wave 2 (council
record 2026-12-07, C23). Start with: `wafer-to-chip` (live, C4). Owner seat
for gate G3: dft-engineer. Written 2026-12-07 by the blueprint writer (agent)
from the curriculum map in the council record and the positions of the domain
and learner roles. Read by the owner seat (dft-engineer, agent check) on
2026-12-07; its required changes applied.

The course stays on the factory flow. Left to "Design for test: scan and ATPG": scan chains, ATPG with
D and D-bar, fault simulation, test coverage, at-speed test, compression. Left
to "Self-test, boundary scan and diagnosis": memory self-test and repair, logic
self-test, boundary scan, core wrappers, diagnosis. A lesson may name these in
one plain sentence; no prerequisite points to them (C6).

Truth lines carried (KNOWLEDGE_RULES section 2, dft-engineer trap list): a fault model is not a defect; fault coverage and test coverage
have different denominators; factory test assumes the design is correct and
finds build defects, not design bugs; hard bins are physical sort bins and soft
bins are failure codes; no yield, defect level or coverage figure for any named
company or process. Every number is a labelled teaching model or computed by
the page's own toy.

## Course outcomes

Catalog `outcomes` string (follows "You will be able to "): "explain how
factory test differs from verification, trace which input rows expose a
stuck-at fault, compute yield from a wafer map and from defect density and die
area, explain burn-in with the bathtub curve, sort tested chips into bins, and
compute a defect level and the yield of a stack of dies."

## Who it is for, and before this

For anyone (A): tcf-01, 03, 05, 06, counts and percentages only. For students
(S): tcf-02, 04, 07, 08, school algebra, e^x and powers. No A lesson needs an
S lesson first.

Before this: `wafer-to-chip` (live), the Start with lesson, and `inside-a-chip`
(live) for AND and OR in tcf-01. tcf-02 needs "Gates and truth tables" (dl-03). "Fabrication and packaging" comes earlier in the
suggested route but ships later (Wave 5), so no lesson depends on it.

## Suggested order and prerequisite graph

Course order tcf-01 to tcf-08. Each edge points to an earlier lesson:

```
tcf-01 Testing is not verification    <- cfe-01, cfe-06
tcf-02 Fault models                    <- tcf-01, dl-03
tcf-03 Wafer probe and the wafer map   <- tcf-01, cfe-06
tcf-04 Yield                           <- tcf-03
tcf-05 Final test, burn-in, bathtub    <- tcf-03
tcf-06 Binning                         <- tcf-03, tcf-05
tcf-07 Test quality                    <- tcf-02, tcf-04
tcf-08 Known good die                  <- tcf-04, tcf-07
```

Warm-ups retrieve from a direct or transitive
prerequisite. The "two lessons back" question follows the route (C8). For
tcf-01 and tcf-02 the route gives fab-03 and fab-04, which no lesson here
depends on and which ship in Wave 5. Both retrieve from `wafer-to-chip`, the
Start with lesson and a prerequisite of tcf-01, and stay so after fab-03 and
fab-04 go live: a documented exception to C8, read by the owner seat on
2026-12-07.

## Total time

About 12 minutes per lesson, about 95 minutes in all, plus about 15 minutes for
the whole-course check. Pages show the computed "About N minutes".

## Whole-course check (course page, 10 questions)

All numbers are a teaching model, not a real process; the course page says so
once. None repeats a lesson's numbers.

1. (tcf-01) Expected responses come from the design, which has a bug in row
   11. How many perfectly built copies fail the factory test because of it?
   Answer: none. Each copy matches the design, and the expected responses carry
   the bug. Verification should find it before the design is built, and checks
   on the first chips can also show it. The test run on every chip cannot.
2. (tcf-02) G = (A + B)·C with net A + B stuck at 1. Which rows ABC expose it?
   Answer: the faulty G is C; it differs only when C = 1 and A = B = 0: 001.
3. (tcf-03) 90 dies probed, 72 pass. Probe yield? Answer: 72 / 90 = 80%.
4. (tcf-04) D = 0.3 per cm², Poisson. Yield of 1 cm² and 3 cm² dies?
   Answer: e^(-0.3) = 0.741; e^(-0.9) = 0.407 = 0.741^3, not 0.741 / 3.
5. (tcf-04) The test program is made twice as long. Does yield rise?
   Answer: no; testing only sorts. Fixing the process raises yield, and repair
   with spare rows can save some memory dies.
6. (tcf-05) 20,000 parts hold 60 weak ones; burn-in fails 80% of them. How many
   weak parts ship? Answer: 48 removed, 12 ship; none was made stronger.
7. (tcf-06) 200 parts: 130 pass at 1.5 GHz, 50 more only at 1.2 GHz, 20 fail.
   Bins and parts sold? Answer: fast 130, slow 50, reject 20; 180 sold.
8. (tcf-07) Circuit F = AB + C (tcf-02), test set {110, 000}. Fault coverage?
   Answer: 110 detects A, B, n1 and F stuck at 0; 000 detects C, n1 and F
   stuck at 1: 7 of 10, 70%. Missed: A and B stuck at 1, C stuck at 0.
9. (tcf-07) Y = 0.6, T = 0.95. Defect level? And at T = 0.99?
   Answer: 1 - 0.6^0.05 = 0.0252, about 25,200 per million; then 1 - 0.6^0.01
   = 0.0051, about 5,100.
10. (tcf-08) 8 dies per stack, each good with 0.95 untested or 0.995 after
    wafer test. Share of good stacks? Answer: 0.95^8 = 0.663; 0.995^8 = 0.961.

## Coverage check against the GATE syllabus (planning only, never on pages)

GATE 2026 EC syllabus (G1), all eight sections read 2026-12-07: no topic on
factory test, faults, yield, burn-in, binning or reliability. Supporting
topics only; no tags on pages (C29):

| Syllabus topic | Used by |
|---|---|
| EC 1: Poisson distribution | tcf-04 (yield as the chance of zero defects) |
| EC 1: binomial distribution, joint probability | tcf-08 (stack yield as a product) |
| EC 1: exponential distribution | tcf-05 Go deeper only |
| EC 5: logic gates | tcf-02 |

Checked instead against UMBC CMPE 418's 13 lectures (U-dir):

| Lecture topic | Covered by |
|---|---|
| Introduction: verification against test | tcf-01 |
| Test process and equipment | tcf-01, tcf-03, tcf-05, tcf-06 |
| Test economics: yield, defect level | tcf-04, tcf-07, tcf-08 |
| Defects and faults | tcf-02 |
| Fault equivalence, collapsing | Design for test (dft-05); tcf-02 notes three faults share one test |
| Testability measures, ATPG, scan | Design for test (dft-01, dft-04, dft-02) |
| Delay faults | Design for test (dft-06); tcf-02 Go deeper names them |

## Sources

All opened on 2026-12-07 with WebFetch, free, no login; PDF text read with
`pdftotext` from the same URL. Wikipedia revisions are pinned, background
only. Cited, never copied: no text, figure, example or problem is reused, and
no worked example uses a source's numbers.

| Id | Source | Access | Licence |
|---|---|---|---|
| U0 | UMBC CMPE 418 (Fall 2004) lecture "Introduction" (verification against test; yield loss; defect level), https://courses.cs.umbc.edu/undergraduate/CMPE418/Fall04/cpatel2/lectures/chap1_lect00_testintro.pdf | free, no login (csee.umbc.edu redirects here) | not stated |
| U1 | Same, "Test Process Overview" (ATE; probe card; wafer sort; package test; burn-in; speed binning), .../lectures/chap1_lect01_overview.pdf | free, no login | not stated |
| U3 | Same, "Test Economics" (Poisson and negative binomial yield; clustering; defect level; testing does not raise yield), .../lectures/chap3_lect03_economics.pdf | free, no login | not stated |
| U4 | Same, "Defect and Faults" (defect, fault, fault model; 2n stuck-at faults), .../lectures/chap4_lect04_defects_faults.pdf | free, no login | not stated |
| U5 | Same, "Faults" (bridging; delay faults), .../lectures/chap4_lect05_faults.pdf | free, no login | not stated |
| U-dir | Same, lecture list, https://courses.cs.umbc.edu/undergraduate/CMPE418/Fall04/cpatel2/lectures/ | free, no login | coverage check only |
| GT | Georgia Tech ECE 3060 lecture "Testing" (V. Mooney): detection; stuck-at and bridges; fault coverage; DL = 1 - Y^(1-d), https://mooney.gatech.edu/Courses/ECE3170/lectures/18test.pdf | free, no login | © Georgia Tech, no licence stated |
| N1 | NIST/SEMATECH e-Handbook, 8.1.2.4 "Bathtub curve", https://www.itl.nist.gov/div898/handbook/apr/section1/apr124.htm | free, no login | not stated |
| N2 | NIST/SEMATECH e-Handbook, 8.1.6.1 "Exponential", https://www.itl.nist.gov/div898/handbook/apr/section1/apr161.htm | free, no login | not stated |
| P1 | IEEE P1450.4 working group paper "STIL P1450.4 Binning" (2008-04-17): hard bins to prober or handler; many soft bins to one hard bin, https://grouper.ieee.org/groups/1450/dot4/docs_for_wg_meetings/P1450_binning_041708.pdf | free, no login; a working paper, not a standard | not stated |
| I1 | P. Tadayon, "Challenges and Opportunities in 3DIC Test", ERI Summit 2023 slides on darpa.mil, https://eri-summit.darpa.mil/docs/ERISummit2023/Slides/Day1/Tadayon_Pooya_Intel.pdf | free, no login; vendor talk, link and cite only | not stated |
| L6 | Our live lesson `wafer-to-chip` and `docs/knowledge-factcheck/wafer-to-chip.md` | ours | cited as `wafer-to-chip#<row>` |
| W-WT | Wikipedia "Wafer testing", https://en.wikipedia.org/w/index.php?title=Wafer_testing&oldid=1354441206 | background only | CC BY-SA 4.0 |
| W-SA | Wikipedia "Stuck-at fault", https://en.wikipedia.org/w/index.php?title=Stuck-at_fault&oldid=1343009092 | background only | CC BY-SA 4.0 |
| W-BI | Wikipedia "Burn-in", https://en.wikipedia.org/w/index.php?title=Burn-in&oldid=1366999314 | background only | CC BY-SA 4.0 |
| W-BT | Wikipedia "Bathtub curve", https://en.wikipedia.org/w/index.php?title=Bathtub_curve&oldid=1373535765 | background only | CC BY-SA 4.0 |
| W-PB | Wikipedia "Product binning", https://en.wikipedia.org/w/index.php?title=Product_binning&oldid=1372000573 | background only | CC BY-SA 4.0 |
| W-CH | Wikipedia "Chiplet", https://en.wikipedia.org/w/index.php?title=Chiplet&oldid=1382246450 | background only | CC BY-SA 4.0 |
| G1 | GATE 2026 EC syllabus, https://gate2026.iitg.ac.in/doc/GATE2026_Syllabus/EC_2026_Syllabus.pdf | free, no login | coverage check only, never on a page |

U0 to U5 follow one textbook lineage; GT is a separate course and author.
GT writes "Fault = Defect", which the truth line rejects; lessons cite GT only
for detection, coverage and defect level.

Opened, not used: NASA NEPP 2015 "Burn-in of Microcircuits". Wikipedia has no
"Known good die" or "Wafer map" article.

Not opened, so not cited: Williams and Brown 1981 (paywalled; the relation is
cited from GT); Auburn ELEC 7250 (403); KIT, Cincinnati, NYCU, NCU and
Berkeley test slides (404); USPTO patents 4928002, 9229058, 12053806 (scans,
no text).

## Lesson rows

### tcf-01: Built right, or designed right? Testing is not verification

- **Slug:** `testing-is-not-verification`. **Level:** A. **Prerequisites:** cfe-01, cfe-06 (`inside-a-chip` for AND and OR; `wafer-to-chip`, the Start with lesson).
- **Tagline:** Verification checks the design once; test checks every chip that is built.
- **Objectives:**
  - O1 Explain what verification compares (design against specification) and what factory test compares (each built chip against the design).
  - O2 Predict whether a copy passes the factory test from its truth table and the design's.
  - O3 Compute the tester time for a batch of chips, against verification's one run on the design.
- **Misconception:** "The factory test finds mistakes in the design." Fix:
  expected responses come from the design, so a design bug sits in every copy
  and in the answers; good copies pass. Test finds build defects (U0, U1).
- **Warm-up:** none (lesson 1).
- **Central picture:** a four-row truth table with columns "asked for"
  (A AND B), "design" (A OR B, a bug), "copy 1" (A OR B) and "copy 2" (B: a broken
  wire holds input A at 0); bands show what verification and test each compare. Predict:
  "copy 1 matches the design in every row: does it do what was asked?" (no:
  rows 01 and 10).
- **Drawn by:** `truth-table` (four `--out` columns). **Kit:** `gates`, `stepper`, `quiz`.
- **Stops:** 1. Designed right, built right. 2. Verification: once, on the
  design (link `checking-a-chip`). 3. Patterns in, responses compared. 4. Every
  copy, every time. 5. A test is only as right as its design.
- **Worked example:** verification flags rows 01 and 10. Copy 1 passes all 4
  rows; copy 2 fails row 10. Teaching model: 10,000 copies at 0.5 s each is
  5,000 s, about 83 minutes of tester time.
- **Try it:** move copy 2's broken wire from A to B; row 01 now catches it.
- **Check yourself:**
  1. (O1, misconception) A design bug is in every copy. Does factory test catch it? Answer: no; the expected responses carry it.
  2. (O2) Design A AND B, a copy outputs A. Which row fails? Answer: 10.
  3. (O3) 2,000 chips at 3 s each? Answer: 6,000 s, 100 minutes.
  4. (O1) Which check runs on every chip made? Answer: factory test.
  5. (two back, `wafer-to-chip` stop 1) Which step checks chips still on the wafer? Answer: probe.
- **Terms:** manufacturing test (the factory test), defect (a flaw in a built chip; a design bug is not a defect, U4), test pattern, expected response, automatic test equipment (ATE).
- **Recorded run:** none. **Simplified model:** "one output, four rows; real tests apply far more patterns to far more pins."
- **Go deeper:** characterisation and shmoo plots (U1); detection, diagnosis, failure analysis (U0).
- **Sources:** U0, U1, GT. **Passes:** check pass with the dft-engineer trap list; no domain pass.

### tcf-02: How a defect looks to a tester: fault models

- **Slug:** `fault-models`. **Level:** S. **Prerequisites:** tcf-01, dl-03.
- **Tagline:** A real defect is messy; a fault model turns it into a wire stuck at 0 or 1.
- **Objectives:**
  - O1 Explain why tests target fault models, and why a fault model is not a defect.
  - O2 Trace which input rows expose a stuck-at fault by comparing good and faulty outputs.
  - O3 Compute the number of single stuck-at faults (two per line).
- **Misconception:** "A stuck-at fault is a wire that is physically stuck."
  Fix: it is a logical stand-in for many defects (shorts, opens); some act like
  one, some like a bridge, some like neither (U4, GT; truth line).
- **Warm-up:** none (lesson 2).
- **Central picture:** F = AB + C (AND into net n1, then OR with C) with a
  fault marker on one net, beside good and faulty columns; differing rows lit.
  Predict: "n1 stuck at 0: which rows expose it?" (only 110).
- **Drawn by:** needs drawer: `circuit --stuck` (extension, see Gaps);
  `truth-table` for the columns. Does not start until `circuit` and this
  extension merge.
- **Kit:** `gates`, `stepper`, `quiz`.
- **Stops:** 1. Defects: shorts, opens, extra or missing material. 2. A fault
  model. 3. Stuck-at 0 and 1, one at a time. 4. Detection: outputs differ.
  5. Two faults per line. 6. Bridges and opens, one line each.
- **Worked example:** 5 lines (A, B, C, n1, F), 10 faults. n1 stuck at 0 gives
  F = C: row 110 only. C stuck at 1 gives F = 1: rows 000, 010, 100. A, B and
  n1 stuck at 0 are exposed only by 110. Four patterns, for example {001, 010,
  100, 110}, detect all ten; no three do (exhaustive Python check).
- **Try it:** move the marker through all ten faults.
- **Check yourself:**
  1. (O1, misconception) Does "C stuck at 1" describe a real wire? Answer: no; it models any defect holding C at 1.
  2. (O2) A stuck at 1: which row exposes it? Answer: 010.
  3. (O3) Faults on 12 lines? Answer: 24.
  4. (O2) One row detecting A, B and n1 stuck at 0? Answer: 110.
  5. (two back, `wafer-to-chip` stop 6) Why are packed chips tested again, hot and cold? Answer: a chip must still work after it is packed, and chips in cars and planes must work in great heat and great cold.
- **Terms:** fault, fault model, stuck-at fault, single fault assumption, bridging fault.
- **Recorded run:** none; columns from the Python reference, exhaustive (C10). **Simplified model:** "one fault at a time, outputs change at once; real defects can act like several faults or none."
- **Go deeper:** wired-AND and wired-OR bridges (GT, U5); stuck-open needs two patterns (U5, W-SA); transition faults and fault collapsing named, left to Design for test.
- **Sources:** U4, GT, U5; W-SA background. **Passes:** check pass with the trap list (fault model is not a defect); no domain pass.

### tcf-03: Wafer probe and the wafer map

- **Slug:** `wafer-probe`. **Level:** A. **Prerequisites:** tcf-01, cfe-06.
- **Tagline:** Needles touch every die, and a map remembers which ones passed.
- **Objectives:**
  - O1 Trace how a prober steps a probe card die by die and records each result on a wafer map.
  - O2 Compute probe yield: passing dies over dies tested.
  - O3 Explain why a die that passes probe is tested again after packing.
- **Misconception:** "Wafer probe decides which chips are good enough to
  ship." Fix: probe decides which dies are worth packing. It tests a bare die,
  often under milder conditions than final test (fewer temperatures, lower
  speed), and some defects only show after packing, so every packed part is
  tested again (U1, I1, `wafer-to-chip`).
- **Warm-up:** from tcf-01: "Does factory test compare a chip with the design
  or with what was asked for?" (the design).
- **Central picture:** a teaching wafer of 60 whole dies (radius 5 units,
  1 x 1 dies, a die corner at the centre), 9 fixed failing dies, 5 on one edge
  arc; the stepper walks the probe card and fills the map. Predict: "the arc
  fails together: chance or process?" (a pattern points to the process).
- **Drawn by:** needs drawer: `wafer`. **Kit:** `stepper`, `quiz`.
- **Stops:** 1. A die. 2. Prober and probe card. 3. Pass or fail into the map.
  4. Probe yield. 5. Patterns tell the factory something. 6. What probe may
  miss.
- **Worked example:** 51 of 60 pass: 51 / 60 = 85%. Teaching wafer, not real data.
- **Try it:** show only failing dies and count edge against centre.
- **Check yourself:**
  1. (O2) 120 dies, 96 pass. Probe yield? Answer: 80%.
  2. (O1) What carries the needles? Answer: the probe card.
  3. (O3, misconception) A die passed probe. Can it be rejected later? Answer: yes. Final test sees the packed part and runs hot, cold and at full speed, so it can catch what probe missed.
  4. (O1) What does the map hold for each die? Answer: its place and whether it passed.
  5. (two back: tcf-01) A copy matches a buggy design. Does it pass factory test? Answer: yes.
- **Terms:** die, wafer probe, prober, probe card, wafer map, yield (the share of dies that are good; probe yield is the share that passed probe).
- **Recorded run:** none. **Simplified model:** "teaching wafer: 60 dies and failures we placed."
- **Go deeper:** scribe-line test structures (U1); ink dots before map files and die attach reading the map (W-WT, L6; decision 5); diagnosis left to the Self-test course.
- **Sources:** U1, U3, I1, L6; W-WT background. **Passes:** check pass with the trap list; no domain pass.

### tcf-04: Yield: why big chips fail more often

- **Slug:** `yield-and-die-size`. **Level:** S. **Prerequisites:** tcf-03.
- **Tagline:** The same specks of dust cost a big chip far more than a small one.
- **Objectives:**
  - O1 Compute yield from defect density and area with Y = e^(-AD).
  - O2 Predict the yield when die area is multiplied by k (Y becomes Y^k).
  - O3 Explain why clustered defects give a higher yield than evenly spread ones, and why testing does not raise yield.
- **Misconception:** "Yield is one fixed number for a factory." Fix: at one
  defect density, a bigger die more often holds a defect; four times the area
  raises the yield to the fourth power (U3).
- **Warm-up:** from tcf-03: "200 dies, 150 pass. Probe yield?" (75%).
- **Central picture:** the tcf-03 wafer with 9 defect points, one at the
  centre of each of tcf-03's failing dies (lower-left corners (3,-3), (3,-2),
  (3,-1), (3,0), (3,1), (-3,2), (-1,-1), (1,3), (-4,-1)), cut into 60 dies of
  1 x 1 and into 12 of 2 x 2; a die with any defect is bad; the curve
  Y = e^(-AD) beside. Predict: "is the good share lower for big dies?" (yes:
  51 of 60, 85%, against 7 of 12, 58%; 0.85^4 = 0.52).
- **Drawn by:** needs drawer: `wafer`; needs drawer: `curve` (`poisson-yield`). **Kit:** `stepper`, `quiz`.
- **Stops:** 1. Defect density. 2. Good means no defect. 3. Y = e^(-AD).
  4. Area times k, yield to the power k. 5. Defects cluster. 6. Testing sorts;
  fixing the process raises yield, and repair with spare rows can save some
  memory dies (Self-test, boundary scan and diagnosis; U3).
- **Worked example:** teaching model, D = 0.2 per cm²: 1 cm² gives e^(-0.2) =
  0.819; 4 cm² gives e^(-0.8) = 0.449 = 0.819^4, not 0.819 / 4.
- **Try it:** step area through 0.5, 1, 2, 4 cm² (stored 0.905, 0.819, 0.670, 0.449).
- **Check yourself:**
  1. (O1) D = 0.5 per cm², A = 2 cm²? Answer: e^(-1) = 0.368.
  2. (O2, misconception) Yield 0.9, die made twice as large? Answer: 0.81.
  3. (O3) Why do clustered defects give higher yield? Answer: they share dies, leaving more dies with none.
  4. (O3) Does a longer test raise yield? Answer: no; it sorts.
  5. (two back: tcf-02) Faults on 7 lines? Answer: 14.
- **Terms:** defect density, yield model, defect clustering.
- **Recorded run:** none; points from the Python reference. **Simplified model:** "defects land independently and evenly, and any defect kills a die; real defects cluster, and some do no harm."
- **Go deeper:** negative binomial Y = (1 + AD/α)^(-α) (U3): A = 4, D = 0.2, α = 2 gives 0.510 against 0.449.
- **Sources:** U3, GT, U0. **Passes:** check pass; no domain pass.

### tcf-05: Final test, burn-in and the bathtub curve

- **Slug:** `final-test-and-burn-in`. **Level:** A. **Prerequisites:** tcf-03.
- **Tagline:** Packed chips are tested again, and weak ones are made to fail early.
- **Objectives:**
  - O1 Explain what final test adds after probe: the package, heat and cold, full speed.
  - O2 Trace the three parts of the bathtub curve and where burn-in acts.
  - O3 Compute how many weak parts ship when burn-in removes a given share.
- **Misconception:** "Burn-in makes chips stronger." Fix: it is a screen. Weak
  parts fail in the factory and are removed. Survivors are not made stronger,
  and a burn-in that runs too long uses up part of their life (U1, W-BI).
- **Warm-up:** from tcf-03: "Which dies does packing take?" (those the map marks as passing).
- **Central picture:** failure rate against time: early failure, useful life,
  wear-out; the stepper shades the burn-in hours. Predict: "after burn-in,
  where does a customer's chip start?" (on the flat part).
- **Drawn by:** needs drawer: `curve` (`bathtub`), labelled "Drawn to explain;
  teaching model, not measured data". **Kit:** `stepper`, `quiz`.
- **Stops:** 1. Handler, socket, tester. 2. Hot, cold, full speed. 3. Failure
  rate over a life. 4. The bathtub. 5. Burn-in: heat and raised voltage.
  6. Its price.
- **Worked example:** teaching model: 10,000 parts, 40 weak (a weak part is
  one that would fail early in use); burn-in fails 90% of them: 36 removed,
  4 ship. Without burn-in, all 40 reach customers.
- **Try it:** step three stored burn-in lengths; watch the shading and the count shipped.
- **Check yourself:**
  1. (O2) Where is the failure rate flat? Answer: useful life (N1 calls it the intrinsic failure period).
  2. (O3) 5,000 parts, 20 weak, 75% removed. Weak parts shipped? Answer: 5.
  3. (O2, misconception) Is a survivor stronger than before? Answer: no; the weak were removed, and the survivors gained nothing.
  4. (O1) Name one thing final test checks that probe does not. Answer: the packed part (also right: a temperature or a speed probe did not use).
  5. (two back: tcf-03) 80 dies, 68 pass. Probe yield? Answer: 85%.
- **Terms:** final test, handler, failure rate, bathtub curve, infant mortality, wear-out, burn-in.
- **Recorded run:** none. **Simplified model:** the "Drawn to explain" label above.
- **Go deeper:** constant failure rate and the exponential distribution (N2); short and long burn-in (U1), with no burn-in hours given.
- **Sources:** U1, N1, N2, L6; W-BT, W-BI background. **Passes:** check pass; no domain pass.

### tcf-06: Binning: hard bins, soft bins, speed bins

- **Slug:** `binning`. **Level:** A. **Prerequisites:** tcf-03, tcf-05.
- **Tagline:** One design, one wafer, several products: sorting chips by what they can do.
- **Objectives:**
  - O1 Explain a soft bin (why a part passed or failed) against a hard bin (where it physically goes).
  - O2 Trace test results into soft bins, then hard bins.
  - O3 Compute speed bin counts from the frequencies parts pass.
- **Misconception:** "Chips from one wafer that are sold as a fast and a slow
  model must be two different designs." Fix: they are one design from one
  wafer; the speed each part passed at final test decides its bin and its model
  name (U1, W-PB).
- **Warm-up:** from tcf-05: "What does burn-in remove?" (weak parts).
- **Central picture:** the tcf-03 wafer map coloured by probe soft bin
  ("continuity", "leakage", "function", "pass"), each die's hard bin being the
  code the prober records. Beside it, the final test table for the 51 packed
  parts: soft bins "passed fast" and "passed slow" go to the hard bins (handler
  trays) "fast" and "slow", and every failure soft bin goes to "reject".
  Predict: "three failure soft bins map to one hard bin: how many reject
  trays?" (one).
- **Drawn by:** needs drawer: `wafer` (bin colours); the table is plain HTML. **Kit:** `stepper`, `quiz`.
- **Stops:** 1. A bin. 2. Soft bins: the reason ("continuity": a pin is
  shorted or open; "leakage": a current meant to be tiny is too large; U1). 3. Hard bins: the tray or
  prober code. 4. Speed bins: fast first, then slower. 5. One die, several products.
- **Worked example:** teaching model: 9 failures as 2 continuity, 3 leakage,
  4 function, all to "reject"; of 51 passing, 36 pass at 2.0 GHz ("fast"),
  15 only at 1.6 GHz ("slow").
- **Try it:** switch the fast bin's test frequency between two stored settings.
- **Check yourself:**
  1. (O1) A part fails leakage. Soft or hard bin? Answer: soft; its hard bin is reject.
  2. (O3) 300 parts: 210 fast, 60 slow only, 30 fail. Sold? Answer: 270.
  3. (O3, misconception) Two parts from one wafer are sold as a fast and a slow model. Two designs? Answer: no; one design, sorted by the speed each passed.
  4. (O2) Can two failure reasons share a hard bin? Answer: yes.
  5. (two back: tcf-04) Bigger die, same defect density: yield up or down? Answer: down.
- **Terms:** bin, soft bin, hard bin, speed bin.
- **Recorded run:** none. **Simplified model:** "two speeds and five reasons; real programs have many more bins."
- **Go deeper:** reprobe bins (P1); selling a part with a block switched off (W-PB, W-WT); the slowest path sets top speed (link `critical-path`).
- **Sources:** P1, U1, L6; W-PB background. **Passes:** check pass with the trap list (hard and soft kept apart); no domain pass.

### tcf-07: Test quality: coverage, escapes and defect level

- **Slug:** `test-quality`. **Level:** S. **Prerequisites:** tcf-02, tcf-04.
- **Tagline:** Why 99% fault coverage does not mean 99% of bad chips are caught.
- **Objectives:**
  - O1 Compute fault coverage: faults detected over all faults in the fault list.
  - O2 Compute defect level DL = 1 - Y^(1-T), in parts per million.
  - O3 Explain why coverage alone does not say how many bad chips ship.
- **Misconception:** "A coverage number tells you how many bad chips get
  through." Fix: coverage counts listed faults, not defects; escapes also
  depend on yield, and unmodelled defects escape at any coverage (U0, GT).
- **Warm-up:** from tcf-02: "Rows exposing C stuck at 1 in F = AB + C?" (000, 010, 100).
- **Central picture:** defect level against fault coverage for one yield,
  marked at 90, 99, 99.9%; the stepper switches yield 0.5, 0.8, 0.9. Predict:
  "99% coverage, yield 0.9 to 0.5: more escapes or fewer?" (more: 1,053 to
  6,908 per million).
- **Drawn by:** needs drawer: `curve` (`defect-level`); needs drawer:
  `truth-table --mark ROWS` (rows of the test set marked) for tcf-02's circuit. **Kit:** `stepper`, `quiz`.
- **Stops:** 1. Fault coverage. Here the list is all ten single stuck-at
  faults of tcf-02's circuit, none merged; another list (for example with
  equivalent faults merged) gives another percentage for the same patterns.
  2. Test escapes. 3. Defect level per million. 4. DL = 1 - Y^(1-T). Y is the
  share of chips with no defect; a test only estimates it: escapes pass, and a
  test may also fail a good chip (U3). 5. A model: faults are not defects.
  6. Yield loss.
- **Worked example:** test set {110, 010} on tcf-02's circuit detects 8 of 10,
  80% (B stuck at 1, C stuck at 0 missed). Teaching model, Y = 0.8: T = 0.9
  gives 1 - 0.8^0.1 = 0.0221, about 22,070 per million; T = 0.99, 2,229;
  T = 0.999, 223.
- **Try it:** add pattern 100 (coverage 90%), then step the yield at 99%.
- **Check yourself:**
  1. (O1) 380 of 400 listed faults detected? Answer: 95%.
  2. (O2) Y = 0.9, T = 0.95? Answer: 1 - 0.9^0.05 = 0.0053, about 5,250 per million.
  3. (O3, misconception) Two products at 99% coverage: same share of bad chips shipped? Answer: not necessarily; yields and unmodelled defects differ.
  4. (O3) Does 100% fault coverage mean no bad chip ships? Answer: no. The formula gives zero at T = 1 only because it treats fault coverage as the chance of catching a defect. A defect that acts like no listed fault still escapes.
  5. (two back: tcf-05) Where on the bathtub does burn-in act? Answer: the early failure part.
- **Terms:** fault coverage, test escape, defect level, yield loss. Yield loss
  is the share of good chips a test rejects (U0), never 1 - Y. "Test coverage"
  gets one main-body sentence: it leaves faults proven untestable out of the
  denominator, so it can differ from fault coverage. On this circuit every
  fault is testable, so the two are equal here. dft-05 defines it and shows a
  circuit where they differ.
- **Recorded run:** none; counts from the Python reference. **Simplified model:** "treats fault coverage as the chance of catching a defect, defects as independent; real escape rates come from returned parts."
- **Go deeper:** the clustered form 1 - ((β + TAf) / (β + Af))^β, where f is fault density (faults per unit area), not tcf-04's defect density D (U3); why measured defect levels are hard to get (U3).
- **Sources:** GT, U0, U3. **Passes:** check pass with the trap list (fault model, denominators); no domain pass.

### tcf-08: Known good die: testing chiplets before stacking

- **Slug:** `known-good-die`. **Level:** S. **Prerequisites:** tcf-04, tcf-07.
- **Tagline:** One bad die spoils a whole stack, so every die is tested first.
- **Objectives:**
  - O1 Compute stack yield as the product of the dies' chances of being good.
  - O2 Compute the good dies lost in bad stacks, untested and after wafer test.
  - O3 Explain why a known good die is a probability, not a promise.
- **Misconception:** "Test the finished stack once at the end." Fix: one bad
  die fails the stack and takes its good dies with it, so dies are tested
  before stacking (I1, W-CH).
- **Warm-up:** from tcf-04: "Yield 0.8, die three times larger?" (0.512).
- **Central picture:** four dies picked from the teaching wafer and stacked,
  untested and known good, with y^n beside. Predict: "four dies at 0.9: stack
  good more or less than 70% of the time?" (less: 0.656).
- **Drawn by:** needs drawer: `wafer`; needs drawer: `curve` (`stack-yield`). **Kit:** `stepper`, `quiz`.
- **Stops:** 1. Chiplets and stacks. 2. Stack yield: multiply (the same
  rule holds for dies side by side in one package). 3. Good dies
  lost with a bad one. 4. Test before stacking. 5. Known good is not certain:
  escapes, and probe is not package test.
- **Worked example:** teaching model, 100 stacks of 4. At 0.9: 0.9^4 = 0.656,
  34.4 stacks fail, 360 - 262.4 = 97.6 good dies lost. At 0.99: 0.961, 3.9
  fail, 396 - 384.2 = 11.8 lost.
- **Try it:** step height 2, 4, 8 and die quality 0.9, 0.99; read stored yields.
- **Check yourself:**
  1. (O1) Three dies at 0.92? Answer: 0.779.
  2. (O2) 100 stacks of 2 at 0.9: good dies lost? Answer: 180 - 162 = 18.
  3. (O3, misconception) Why not test only the finished stack? Answer: a bad stack takes its good dies with it.
  4. (O3) A die passed wafer test. Certainly good? Answer: no; escapes happen and conditions differ.
  5. (two back: tcf-06) What decides the fast or slow bin? Answer: the speed passed at test.
- **Terms:** chiplet (defined here although fab-04 comes earlier in the route; fab-04 links here and does not redefine it; definition as in W-CH and `wafer-to-chip#28`), die stack, stack yield, known good die.
- **Recorded run:** none. **Simplified model:** "dies fail independently, bonding never fails, a stack with a bad die is scrapped whole."
- **Go deeper:** a known good stack test step (I1); access to each die left to the Self-test course.
- **Sources:** I1, U3; W-WT, W-CH background. **Passes:** check pass with the trap list; no domain pass.

## Words defined in this course

| Lesson | Terms |
|---|---|
| tcf-01 | manufacturing test, defect, test pattern, expected response, automatic test equipment (ATE) |
| tcf-02 | fault, fault model, stuck-at fault, single fault assumption, bridging fault |
| tcf-03 | die, wafer probe, prober, probe card, wafer map, yield |
| tcf-04 | defect density, yield model, defect clustering |
| tcf-05 | final test, handler, failure rate, bathtub curve, infant mortality, wear-out, burn-in |
| tcf-06 | bin, soft bin, hard bin, speed bin |
| tcf-07 | fault coverage, test escape, defect level, yield loss |
| tcf-08 | chiplet, die stack, stack yield, known good die |

Not defined here: verification (Checking courses), test coverage (dft-05),
transition fault (dft-06), critical path (cft-07). fab-04 uses chiplet, die
stack and known good die from tcf-08.

## Decisions of the owner seat (dft-engineer, agent check, 2026-12-07)

1. tcf-07 owns "fault coverage"; dft-05 defines "test coverage" and "untestable fault" and links back.
2. "Chiplet" is defined in tcf-08; fab-04 links here.
3. tcf-01 and tcf-02 retrieve two lessons back from `wafer-to-chip`, permanently.
4. Levels kept: A for tcf-01, 03, 05, 06; S for tcf-02, 04, 07, 08.
5. "Die attach reads the wafer map" stays in Go deeper (W-WT, `wafer-to-chip#3`); the check pass seeks a second source.
6. P1 alone is enough for hard and soft bins.
7. I1 is link and cite only (stack yield, a known-good-stack step, wafer against package test); no company or product name on a page, and its stacked-chiplet details are not probe facts.

## Gaps and planned drawers

Pictures are drawn at build time by `scripts/knowledge_draw.py` (C10). Two new
drawers and two options, each in its own pull request (C9, C10); a lesson
needing one waits for it. tcf-01 can start now.

| Drawer | Lessons | Status |
|---|---|---|
| `wafer` | tcf-03, tcf-04, tcf-06, tcf-08 | new |
| `curve` | tcf-04, tcf-05, tcf-07, tcf-08 | new |
| `circuit --stuck` | tcf-02, later Design for test | extension of `circuit` (not merged: local branch `site/draw-circuit` in the w08-circuit worktree, no pull request on 2026-12-07) |
| `truth-table --mark` | tcf-07 | option on an existing drawer; test: marked rows equal the given list; may land in the `circuit --stuck` pull request |

`wafer`: inputs: radius, die width and height, grid offset (default a die
corner at the centre), an explicit list of defect points (x, y) or a fixed seed
and count shown on the page, optional per-die bins with colours and a
soft-to-hard map. Computes: whole dies (all four corners inside the circle or on it:
x^2 + y^2 <= r^2, in exact arithmetic), dies
holding a defect, each die's bin, counts and yield per bin. Writes an SVG (one
rect per die with id and `data-bin`, defect dots, legend) and, with `--format
html`, a table of counts. Test: counts against an independent loop; the
teaching wafer pinned (radius 5: 60 dies of 1 x 1, 12 of 2 x 2).

`curve`: inputs: a model, its parameters, x range, steps, marked x values.
Models: `poisson-yield` e^(-AD); `negbin-yield` (1 + AD/α)^(-α);
`defect-level` 1 - Y^(1-T); `stack-yield` y^n at whole n; `bathtub` (falling,
constant and rising parts summed, always labelled "Drawn to explain"). Computes
points in Python; writes an SVG polyline, markers and a table of marked
values. Test: every stored value equals the closed form to 1e-9.

`circuit --stuck NET=0|1`: draws a fault marker on the net, evaluates the
faulty column with the same reference, and marks differing rows in the HTML
table. Test: all ten tcf-02 faults against an exhaustive reference.

Kit: the Wave 2 "wafer grid" component (C11) does not exist; `stepper` over
stored states is used meanwhile. Syllabus: GATE EC does not cover factory test.

## Proposed catalog file

For `scripts/knowledge_catalog/testing-chips-in-the-factory.toml`. Not
validated by a committed check; validate when applied.

```toml
title = "Testing chips in the factory"
level = "A/S"
start_with = "wafer-to-chip"
tagline = "How every chip is checked after it is made: probe, yield, burn-in, binning and stacking."
outcomes = "explain how factory test differs from verification, trace which input rows expose a stuck-at fault, compute yield from a wafer map and from defect density and die area, explain burn-in with the bathtub curve, sort tested chips into bins, and compute a defect level and the yield of a stack of dies."

lessons = [
  {id = "tcf-01", slug = "testing-is-not-verification", title = "Built right, or designed right? Testing is not verification", level = "A", status = "planned", tagline = "Verification checks the design once; test checks every chip that is built.", prerequisites = ["cfe-01", "cfe-06"], kit = ["gates", "stepper", "quiz"]},
  {id = "tcf-02", slug = "fault-models", title = "How a defect looks to a tester: fault models", level = "S", status = "planned", tagline = "A real defect is messy; a fault model turns it into a wire stuck at 0 or 1.", prerequisites = ["tcf-01", "dl-03"], kit = ["gates", "stepper", "quiz"]},
  {id = "tcf-03", slug = "wafer-probe", title = "Wafer probe and the wafer map", level = "A", status = "planned", tagline = "Needles touch every die, and a map remembers which ones passed.", prerequisites = ["tcf-01", "cfe-06"], kit = ["stepper", "quiz"]},
  {id = "tcf-04", slug = "yield-and-die-size", title = "Yield: why big chips fail more often", level = "S", status = "planned", tagline = "The same specks of dust cost a big chip far more than a small one.", prerequisites = ["tcf-03"], kit = ["stepper", "quiz"]},
  {id = "tcf-05", slug = "final-test-and-burn-in", title = "Final test, burn-in and the bathtub curve", level = "A", status = "planned", tagline = "Packed chips are tested again, and weak ones are made to fail early.", prerequisites = ["tcf-03"], kit = ["stepper", "quiz"]},
  {id = "tcf-06", slug = "binning", title = "Binning: hard bins, soft bins, speed bins", level = "A", status = "planned", tagline = "One design, one wafer, several products: sorting chips by what they can do.", prerequisites = ["tcf-03", "tcf-05"], kit = ["stepper", "quiz"]},
  {id = "tcf-07", slug = "test-quality", title = "Test quality: coverage, escapes and defect level", level = "S", status = "planned", tagline = "Why 99% fault coverage does not mean 99% of bad chips are caught.", prerequisites = ["tcf-02", "tcf-04"], kit = ["stepper", "quiz"]},
  {id = "tcf-08", slug = "known-good-die", title = "Known good die: testing chiplets before stacking", level = "S", status = "planned", tagline = "One bad die spoils a whole stack, so every die is tested first.", prerequisites = ["tcf-04", "tcf-07"], kit = ["stepper", "quiz"]},
]
```
