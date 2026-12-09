# Writing hardware in Verilog and SystemVerilog: course records

The course definition of done (council record 2026-12-07, C25) asks for a coherence pass, an accessibility run and a 360 px run. Under the founder's decision of 2026-12-07 (addendum item 4: each lesson is published when it passes its checks), this course is published in two parts. The first part made rtl-03, rtl-04, rtl-05, rtl-09 and rtl-10 live, with the course page and the course notes (branch site/publish-rtl-a, pull request #672); its checks are the "first part" sections at the end of this file. The second part is a separate publish change that follows this record: it sets rtl-01, rtl-02, rtl-06, rtl-07 and rtl-08 to live, after which all ten lessons are live. It is branch site/publish-rtl-b (commit 47e99084), made from site/publish-fsm-rtl-b (commit e116884b, which publishes State machines in RTL; that course's record is docs/knowledge-courses/state-machines-in-rtl.md, pull request #696). Until that change merges, the catalog on main still lists those five rows as planned. The "second part" sections below record the coherence pass over the ten lessons as a set and the runs on the five new lessons, the course page and the notes, all made on that branch's build, as the first part's were made before #672 merged.

## Coherence pass, second part: all ten lessons
Read by: a read-only agent started by the agent session preparing the publish change (not a council seat review), 2026-12-09, from the plain text of each page's main element as built with all ten lessons live (the same site/ as commit 47e99084): course page, rtl-01 to rtl-10 in catalog order, course notes, with the first part's findings 1 to 12 below, the blueprint (docs/knowledge-blueprints/verilog-and-systemverilog.md), the live prerequisite lessons of Digital logic and Clocks, and the hand-over to State machines in RTL. It checked dfn ids, the glossary range pages, quiz markup and code indentation in the built HTML, and ran some snippets with the local Icarus Verilog and Verilator 5.052 in a scratch folder. The preparing session checked these quotes against the built pages before recording them: the Lint, X and Net glossary entries (findings 5 and 13), rtl-01's In one minute sentence (finding 15), rtl-02's missing "Pick an answer" line (finding 11) and the "Lint clean." label on mixed.v (finding 17).
Result: passes with findings. No lesson text misleads and every number recomputed agrees. First-part findings 1, 2 and 3 are closed and finding 4 is mostly closed (the rest is a nit). Finding 5 stays open and should be fixed soon, and one new glossary item (finding 13) is rated the same. Everything else is a nit. Nothing blocks publishing. None is fixed here: lesson text changes go in a lesson pull request (C21).

First-part findings, re-checked:

1. Course-wide: lessons not live. Closed by the second part: in its build all ten rows are live; every Before this line links, and every link from the ten pages, the course page and the notes reaches a live page (checked by script). The text pointers now land on live pages (rtl-03 "an assign line (RTL is hardware, not a program)" and "X, the unknown value from Modules, ports and hierarchy", where rtl-02 now has the dfn for X; rtl-10 "what lint missed in 'What synthesis ignores'"). The outcomes clauses for rtl-02 and rtl-06 are now taught (finding 14 covers the rest of the outcomes sentence).

2. rtl-09 question 5, "From Parameters and generate: what is $clog2(20)?". Closed: rtl-07 is live, two back on the route, and teaches $clog2 in stop 3 and questions 3 and 4. A copy difference moves to finding 11.

3. rtl-09 warm-up, "Synthesis ignores # delays, as What synthesis ignores showed". Closed: rtl-08 is now rtl-09's Previous page and teaches # delays in its stop 2.

4. Terms used before the lesson that defines them. Mostly closed; the rest is a nit.
   - Closed: RTL (rtl-01's dfn "register-transfer level (RTL)"); module, ports, instance, net, top-level module and X (rtl-02's dfns, before rtl-03); `timescale (rtl-01: "only tells a simulator ... to count time in nanoseconds; it builds nothing", and rtl-02 again). rtl-01 and rtl-02 gloss what they borrow from later lessons: rtl-01 module ("a named piece of circuit") and always_ff ("always_ff marks lines that describe flip-flops"); rtl-02 lint ("a program that reads code for likely mistakes without running it").
   - Still open, nit: sized literals in rtl-03 (2'b00, "y = 1'b0;") and rtl-04 ("a <= 4'd3;") come before rtl-05's gloss and rtl-06's dfn; "style guide" in rtl-02 ("the style guides this lesson cites") and rtl-03's Go deeper ("The lowRISC style guide forbids X assignments") before rtl-04's gloss; rtl-02's Go deeper uses procedural block ("signals set inside procedural blocks with reg") before rtl-03 and "synthesizable code" before rtl-08's dfn of synthesizable subset; rtl-06's Go deeper "Testbenches use it" before rtl-09 defines testbench; rtl-08's mixed.v declares "input wire clk", "output reg q", and only rtl-02's Go deeper explains wire and reg. All read as plain English; none misleads.

5. "Lint: Lint does neither." Still open; should fix soon. Unchanged in the notes and in the public glossary (glossary/a-l). Fix in a lesson pull request on rtl-10.

6. count_none. Still open; nit. New, of the same kind: add8 is two add4 instances in rtl-02 ("An add8 built from two add4 holds 2 × 4 = 8 full adders") and rtl-04 question 5, but in rtl-06 "The module add8 adds two 8-bit unsigned numbers ... into the 9-bit sum9 and into the 8-bit sum8".

7. Verilator. Still open; nit. rtl-04 is still the only page that says "The lint of Verilator, a simulator"; rtl-02 says "Verilator, run as a lint tool with -Wall", rtl-03 and rtl-08 "Verilator's lint check", rtl-10 "the linter is Verilator with --lint-only". rtl-07 uses it as a simulator ("in both Icarus Verilog and Verilator"), so nothing is wrong.

8. Default assignments. Still open; nit; unchanged. "default" now also names rtl-07's parameter default ("gives it a default, 4") and `default_nettype, each clear in context. State machines in RTL's fsm-01 also uses next = state; as its default (that record's finding 9).

9. Present-tense pointers to unpublished courses. Still open; nit. Testbenches from zero and Clock domain crossing have no live lesson. rtl-04 and rtl-05 keep their pointers; the five new lessons add none.

10. Overlap. Nit, no action; it has grown, all as retrieval. Truncation is retrieved in rtl-07's warm-up, rtl-08 question 5 and rtl-10's warm-up. rtl-08 question 3 ("initial count = 0; and no reset") and rtl-10 question 5 ("an ASIC design has initial q = 0;") are near twins. rtl-05 question 1 and rtl-07 question 5 both ask when a synchronous counter clears. rtl-04 question 5 repeats rtl-02's add8 example. rtl-10 re-teaches implicit nets and `default_nettype none ("One coding standard puts `default_nettype none first in every file") without naming rtl-02, which already called it "The cure is one line at the top of a file".

11. Small copy differences. Changed; nit. The Check yourself line has a full stop on rtl-01, 03, 04, 05, 06 and 10, a semicolon on rtl-07, 08 and 09, and rtl-02 has none. rtl-09 still writes "2 x 5 = 10 ns" and "16 < 20 <= 32 = 2 to the 5" where rtl-02, rtl-04 and rtl-07 use ×, ≤ and superscripts. rtl-07 alone numbers its questions. Recall prefixes are quoted on rtl-04, 05, 08 and 10, unquoted on rtl-03, 06, 07 and 09, and rtl-01 puts the source at the end ("(Registers, counters and shift registers)"). Lesson pointers vary: rtl-02 "(lesson 10, Lint and coding style)", rtl-06 "(lesson 10 of this course)", rtl-08 "(Lint and coding style)". rtl-06 has six questions; the others five.

12. Generator capitalisation. Still open; nit, for knowledge_nav.py. The notes and glossary still read "Always_comb block" and "Always_ff block", and the notes header still says "Lessons written before these sections show only their title and link here." with 10 of 10 lessons having the sections.

New findings:

13. Glossary and notes entries cut from their dfn sentence. Rating: should fix soon for X and Net (public glossary text); nit for the rest.
   - X: "Nothing drives cc2, so it holds no 0 or 1 (lesson 6, Widths, signedness and X, names what it holds), and fa2's sum shows X, printed x: the simulator's mark for a value it cannot know." The reader meets cc2 and fa2 before the definition.
   - Net: the entry carries three more sentences after the definition: "add4 declares three inner nets, logic c1, c2, c3;. c1 runs from fa0's cout to fa1's cin, ... a[0] picks one bit of a port, so fa0 sees only bit 0 of a and b." The sentence splitter in knowledge_nav.py looks for a capital or digit after a full stop, so sentences that start with a lower-case name stay joined; that reading of the cause is a guess, not tested.
   - Dangling context, nit: Hardware description language ("describes a circuit instead"), Simulation ("The first use is simulation"), Synthesis ("The second is synthesis"), Ports ("From outside it is a box"), Top-level module ("the root of that tree"), Sign extension ("It gets copies of its sign bit"), Parameter ("Its width is a parameter, N"), Elaboration ("for the chosen N"), X propagation ("This passing on of unknowns is X propagation."); and, already on first-part pages, Inferred latch ("It is an inferred latch"), Delay control and Nonblocking assignment.
   - Fix in lesson pull requests: put each dfn in a sentence that stands alone (or, for Net, a generator fix).

14. Course outcomes sentence. Rating: nit. "trace the hardware that a few lines of RTL describe, trace how module instances connect into a design, predict when code makes a latch or loses bits, choose blocking or nonblocking assignments and a reset style, and trace a first testbench's waveform and explain a lint report." Nothing names rtl-07 (parameters, generate) or rtl-08 (what simulates but is not built), nor rtl-06's signedness and X; "choose ... a reset style" is stronger than rtl-05's own outcomes. The sentence is the blueprint's, so the fix goes there and in the catalog.

15. rtl-01's In one minute is missing a verb. Rating: nit. "Each assign line describes a piece of logic, and each always_ff @(posedge clk) block flip-flops that copy at each rising edge." (needs "describes"); the notes print the same sentence.

16. Z and X between rtl-02 and rtl-06. Rating: nit. rtl-02 sends the learner to lesson 6 for what an undriven wire holds; rtl-06 names it ("Z (high impedance) is the value of a wire that nothing drives") but never says that a Z going into a gate comes out as X, so the learner is not told why the sum showed x, not z. The scratch run of the typo adder printed 1x01 and xx00, as on the page.

17. rtl-08's mixed.v is labelled "Lint clean.". Rating: nit. It is the lesson's flawed example (#3, initial, the incomplete always @(a)). The label follows the blueprint rule and the text says lint reported nothing, but elsewhere flawed snippets carry "Wrong on purpose", so the label can read as approval. Verilator 5.052 with -Wall -Wno-fatal printed no warning on mixed.v in the scratch run; the page names 5.053.

18. WIDTHEXPAND described two ways. Rating: nit. rtl-06: "lint does not report WIDTHEXPAND, its warning for a value made wider" (beside sign extension); rtl-10: "padded with zeros to more (zero extension)". Not wrong for rtl-10's unsigned case, but narrower.

19. Source dates for the lowRISC guide differ. Rating: nit. "last changed 25 November 2026" on rtl-02, 03, 04, 07, 08 and 10; "last changed 2 July 2026" on rtl-05; "undated" on rtl-06.

20. The blueprint's whole-course check (10 questions) is not on the course page. Rating: none, a note: no course page on the site has one.

Pager and hand-over: Previous and Next run course page, rtl-01 to rtl-10, then "Next course: State machines in RTL"; every eyebrow reads Lesson N of 10 in order. Every warm-up and recall question comes from earlier on the route (rtl-01 question 5 from cft-08; rtl-02 from cft-09; rtl-03 warm-up cft-02, question rtl-01; rtl-04 cft-08 and rtl-02; rtl-05 rtl-04 and rtl-03; rtl-06 dl-02 and dl-07; rtl-07 rtl-06 and rtl-05; rtl-08 rtl-05 and rtl-06; rtl-09 rtl-08 and rtl-07; rtl-10 rtl-06 and rtl-08; rtl-01 and rtl-02 have no warm-up, as the blueprint says). Before this lines match the catalog prerequisites, all linked. The State machines course page shows this course as its Previous course, and fsm-01's Before this links rtl-02 to rtl-05 and rtl-09, all live.

What checked clean:
- Numbers recomputed in the five new lessons, all agree: rtl-01's worked-example table at 15, 25 and 35 ns and question 5 (101, four edges, 001); rtl-02's add4 and add4_typo rows (1x01 with c3 = 1; xx00 with c3 = x; also simulated), 14 port bits, 6 cells × 4 = 24, 2 × 4 = 8 and 2 × 2 × 4 = 16, question 1 (1001 + 0111 gives 0000, cout 1), the warning positions 14:46 and 10:15 and add4_none line 15; rtl-06's 220, 256 to 0, 300 to 44, 180 + 90 to 14, 9'h12C = 300, -6 as 1111 1010, -118, -5 = 251, 261 = hex 0105, FFFB + 000A = 1 0005, the x_demo rows, d < n = 0 and question 6 (sign_mix, sign_fix, extend, x_demo and the comparison also simulated); rtl-07's port bits 7, 13, 19, 25 and 3N + 1 = 49, 8 + 3 = 11 adders, $clog2 of 1, 20, 48, 64, 65, 128 and 129 (0, 5, 6, 6, 7, 7, 8; also simulated), 45 + 30 to 001011 with cout 1 and [-1:0] as 2 bits; rtl-08's y1 changes at 3, 13, 23 and 33 ns, the four $display lines, the y2_rtl, y2_net and y2_comb table and 255 + 2 to 1. The course page's "About 124 minutes" equals 11 + 15 + 11 + 11 + 10 + 14 + 13 + 13 + 12 + 14. Not recomputed: Yosys cell and register counts (24 cells, the 7-bit register, mixed's $print cell, opt_reg), Verilator's ASCRANGE, WIDTHTRUNC and UNUSEDSIGNAL on pick, Icarus -Wall text, rtl-01's Yosys cell names.
- Terms: dfn counts per lesson 6, 8, 4, 4, 5, 9, 4, 5, 5, 4 (54, matching the notes); no dfn id used twice across the built lessons, and the generator refuses a term defined twice.
- One meaning per label, with Digital logic and Clocks: register (cft-08 and rtl-01), sign bit (dl-02, rtl-06), one-hot (dl-06, rtl-02), clock period and frequency (rtl-09 links cft-04), transparent and level-sensitive (cft-02, rtl-03), lint (glossed alike in rtl-02, 03, 04, 06 and 08, as rtl-10 defines it), X ("the simulator's mark for a value it cannot know" in rtl-02, rtl-04 and rtl-08), instance, sensitivity list. The asynchronous active-low rst_n is used in rtl-07, rtl-09 and rtl-10; # delays, $clog2, X-optimism and `default_nettype agree across pages. No page says coming soon, draft or planned.
- Not checked: the State machines lessons beyond fsm-01's head (that course's record covers them), the lessons against the blueprint row by row, the sources, the interactive behaviour.

Difficulty ramp overall: rtl-01 (11 minutes, 6 terms) is a gentle start. rtl-02 (15 minutes, 8 terms) is dense for a second lesson (hierarchy, implicit nets, X, three Verilator warnings, `default_nettype), but defines every term in place, and rtl-03 to rtl-05 build on each other one step at a time. The steepest step is rtl-05 (10 minutes, 5 terms) to rtl-06 (14 minutes, 9 terms, six questions, three recorded modules). rtl-07 is number-heavy but self-contained, rtl-08 leans only on rtl-03 and rtl-05, and rtl-09 and rtl-10 now read as the course's tools, with every borrowed idea taught earlier on the route.

### Status of the findings, second part

- First-part findings 1, 2 and 3: closed.
- Finding 4: closed for RTL, module, port, instance, net and `timescale; the rest is a nit.
- Finding 5 and new finding 13 (X and Net): open, should fix soon, for lesson pull requests on rtl-10 and rtl-02 (Net possibly a knowledge_nav.py fix).
- Findings 6 to 12 and 14 to 19: open nits; 12 and the generator part of 13 are for knowledge_nav.py. Finding 20 is a note.
- Nothing blocks publishing.

## Accessibility run, second part

Run by: the agent session preparing the publish change, 2026-12-09, headless Chromium 151.0.7922.34 (Playwright 1.62.1), axe-core 4.14.1, Node 26.5.0, against the working tree of site/publish-rtl-b with the five rows set live and the generator run (the same site/knowledge/ as commit 47e99084; the launch list edit to site/README.md came after the run), served locally on port 8942 from its site/ folder by a Node static file server (listen backlog 511), stopped after the run. The same run covered the six State machines pages, recorded in that course's record.

Result: 0 axe violations on 7 pages (rtl-01, rtl-02, rtl-06, rtl-07, rtl-08, the course page and the notes) in 28 runs; script checks: 0 role="button" on a non-button, 0 of 11 <svg role="img"> without an aria-label, 0 answer parts visible before the first step in 5 predict players (3 of them show SVG aria-labels listed for manual review), and non-native click targets exist: 6 SVG <g> on rtl-06 and 4 on rtl-08, mouse and touch shortcuts with no role or tabindex; axe left color-contrast undetermined ("needs review") on 252 nodes across the 7 pages at 1280 px light, so contrast on those nodes is not measured. Page errors across all runs: 0. The first-part lessons rtl-03, rtl-04, rtl-05, rtl-09 and rtl-10 were not re-run: in this change they differ only in their generated links.

Method: as in the first part (below): each page at 390x844 and 1280x800, light and dark (body background read back as rgb(241, 241, 236) light and rgb(14, 14, 15) dark), scripts on; every <details> fold opened before axe ran; predict-mode answer parts stay hidden, so axe does not check them; runOnly tags wcag2a, wcag2aa, wcag21a, wcag21aa. The scripts are the first part's with a page list for this publish and port 8942; they and the raw results (out/fsm-rtl-axe.json, out/fsm-rtl-360.json) are kept outside the repository and not committed.

### axe-core results per page, second part

**course** (/knowledge/verilog-and-systemverilog/)

- Violations, 390-light, 390-dark, 1280-light, 1280-dark: none.
- Needs review (axe incomplete, not violations), all four: color-contrast, 8 nodes (background color could not be determined due to a background gradient: 7; content contains only non-text characters: 1).

**notes** (/knowledge/notes/verilog-and-systemverilog/)

- Violations, all four: none.
- Needs review, all four: color-contrast, 8 nodes (background gradient: 7; only non-text characters: 1).

**rtl-01** (/knowledge/rtl-is-hardware/)

- Violations, all four: none.
- Needs review, all four: color-contrast, 41 nodes (background gradient: 19; content too short to tell if it is text: 18; overlapped by another element: 1; element contains an image node: 2; only non-text characters: 1).

**rtl-02** (/knowledge/modules-and-ports/)

- Violations, all four: none.
- Needs review, all four: color-contrast, 31 nodes (background gradient: 17; image node: 5; content too short: 8; only non-text characters: 1).

**rtl-06** (/knowledge/widths-signedness-and-x/)

- Violations, all four: none.
- Needs review, 390-light and 390-dark: color-contrast, 74 nodes (background gradient: 19; partially obscured by another element: 9; content too short: 17; overlapped: 9; image node: 19; only non-text characters: 1). 1280-light and 1280-dark: 60 nodes (background gradient: 19; content too short: 12; overlapped: 9; image node: 19; only non-text characters: 1).

**rtl-07** (/knowledge/parameters-and-generate/)

- Violations, all four: none.
- Needs review, 390-light and 390-dark: color-contrast, 85 nodes (background gradient: 18; partially obscured: 17; content too short: 27; image node: 22; only non-text characters: 1). 1280-light and 1280-dark: 67 nodes (background gradient: 18; image node: 22; content too short: 26; only non-text characters: 1).

**rtl-08** (/knowledge/what-synthesis-ignores/)

- Violations, all four: none.
- Needs review, 390-light and 390-dark: color-contrast, 43 nodes (background gradient: 19; content too short: 8; image node: 13; partially obscured: 2; only non-text characters: 1). 1280-light and 1280-dark: 37 nodes (background gradient: 19; content too short: 4; image node: 13; only non-text characters: 1).

### Control and label checks per page, second part

Checked by script in every run, before any step, with folds as loaded and again with every fold opened; the results were the same in all four size and color runs of each page.

**course**

- Native controls: 2 button, 0 input, 61 a with href, 0 summary. role="button" on a non-button: 0. onclick or onkey attributes: 0.
- Non-native elements with pointer or key listeners: div#menu.menu: click.
- <svg role="img">: 0. Predict-mode players: none.

**notes**

- Native controls: 2 button, 0 input, 113 a with href, 0 summary. role="button" on a non-button: 0. onclick or onkey attributes: 0.
- Non-native elements with pointer or key listeners: div#menu.menu: click.
- <svg role="img">: 0. Predict-mode players: none.

**rtl-01**

- Native controls: 18 button, 15 input, 84 a with href, 9 summary. role="button" on a non-button: 0. onclick or onkey attributes: 0.
- Non-native elements with pointer or key listeners: div#menu.menu: click; div#parts-steps.panel.kpic: keydown; div.panel.kpic: keydown.
- Non-native elements in the tab order: 1 pre.kcode[role=group] and 2 div.kscroll[role=group], deliberate scrollers with tabindex="0".
- <svg role="img">: 1; without a non-empty aria-label: 0.
- Predict-mode player div#parts-steps.panel.kpic: 1 answer part; visible before the first step: 0 with folds as loaded, 0 with folds opened.
  - Visible SVG aria-label, for manual review: "The parts the three lines describe. a and b feed an XOR gate whose output is s. s goes to input 1 of a 2-to-1 multiplexer and c to its input 0; sel chooses, and the multiplexer drives y. y goes to the D input of a flip-flop clocked by clk, whose output is q. Shown with a = 1, b = 1, c = 0, sel = 1 and clk = 1: s = 0, y = 0 and q = 0."

**rtl-02**

- Native controls: 18 button, 15 input, 83 a with href, 11 summary. role="button" on a non-button: 0. onclick or onkey attributes: 0.
- Non-native elements with pointer or key listeners: div#menu.menu: click; div#add4-player.panel.kpic: keydown.
- Non-native elements in the tab order: 2 div.kscroll[role=group] (one .kwide, one .kit-hidden), 3 pre.kcode[role=group] and 4 pre.kout[role=group], deliberate scrollers with tabindex="0".
- <svg role="img">: 2; without a non-empty aria-label: 0.
- Predict-mode player div#add4-player.panel.kpic: 3 answer parts; visible before the first step: 0 and 0. No SVG inside.

**rtl-06**

- Native controls: 16 button, 18 input, 84 a with href, 14 summary. role="button" on a non-button: 0. onclick or onkey attributes: 0.
- Non-native elements with pointer or key listeners: div#menu.menu: click; figure#addw-player.kfig: keydown; figure.kfig: keydown; and 6 SVG <g> click targets (g.kd-cycle), none with a role or tabindex.
- Non-native elements in the tab order: 6 div.kcode[role=group] and 4 div.kscroll[role=group] (two also .kwave), deliberate scrollers with tabindex="0".
- <svg role="img">: 3; without a non-empty aria-label: 0.
- Predict-mode player figure#addw-player.kfig: 6 answer parts; visible before the first step: 0 and 0.
  - Visible SVG aria-label, for manual review: "Waveform of the recorded run of add8, 0 to 30 ns, in decimal. a is 200 throughout; b is 20, then 56 from 10 ns, then 100 from 20 ns; sum9 is 220, 256 and 300. The 8-bit sum8 is in the table below."

**rtl-07**

- Native controls: 16 button, 15 input, 81 a with href, 14 summary. role="button" on a non-button: 0. onclick or onkey attributes: 0.
- Non-native elements with pointer or key listeners: div#menu.menu: click; div#el-player.panel.kpic: keydown.
- Non-native elements in the tab order: 5 pre.kcode[role=group] and 1 div.kscroll[role=group], deliberate scrollers with tabindex="0".
- <svg role="img">: 3; without a non-empty aria-label: 0.
- Predict-mode player div#el-player.panel.kpic: 2 answer parts; visible before the first step: 0 and 0. No SVG inside.

**rtl-08**

- Native controls: 17 button, 15 input, 83 a with href, 13 summary. role="button" on a non-button: 0. onclick or onkey attributes: 0.
- Non-native elements with pointer or key listeners: div#menu.menu: click; figure.kfig: keydown; div#sx.panel.kpic: keydown; and 4 SVG <g> click targets (g.kd-cycle), none with a role or tabindex.
- Non-native elements in the tab order: 3 pre.kcode[role=group] and 4 div.kscroll[role=group] (two also .kwave), deliberate scrollers with tabindex="0".
- <svg role="img">: 2; without a non-empty aria-label: 0.
- Predict-mode player div#sx.panel.kpic: 5 answer parts; visible before the first step: 0 and 0.
  - Visible SVG aria-label, for manual review: "Waveform of the recorded run, 0 to 40 ns. a is 1, falls at 20 ns and rises at 30 ns; b is 0 and rises at 10 ns. The rows y2_rtl and y2_net are told in the last item of the list below."

The listeners are the same kinds as in the first part (see the note there).

Not run: a keyboard pass (Tab order, focus indicators), a screen reader, high-contrast or forced-colors mode, zoom to 200 or 400 percent, reduced motion, tap target sizes.

## 360 px run, second part

Run by: the same agent session, 2026-12-09, headless Chromium 151.0.7922.34 (Playwright 1.62.1), against the same working tree, served locally on port 8942 by the Node static file server.

Result: 7 pages, 21 page loads (360x800: light scripts on, dark scripts on, light scripts off): 0 console errors or warnings, 0 page errors, 0 failed requests, 0 off-site requests, 0 loads with horizontal page overflow. Method as in the first part (run360.js); selftest360.js was run on fsm-01 in the State machines run (recorded there) and found an injected 600 px box while ignoring a 900 px box inside .kscroll.

Per page, light scripts on, dark scripts on, light scripts off: HTTP 200; console errors or warnings 0; page errors 0; failed requests 0; off-site requests 0; scrollWidth 360, clientWidth 360; elements past the viewport outside scrollers 0; all requests to 127.0.0.1.

- **course** (/knowledge/verilog-and-systemverilog/): folds opened 0 of 0; requests 7, 7, 6.
- **notes** (/knowledge/notes/verilog-and-systemverilog/): folds opened 0 of 0; requests 7, 7, 6.
- **rtl-01** (/knowledge/rtl-is-hardware/): folds opened 9 of 9; requests 13, 13, 9.
- **rtl-02** (/knowledge/modules-and-ports/): folds opened 11 of 11; requests 15, 15, 10.
- **rtl-06** (/knowledge/widths-signedness-and-x/): folds opened 14 of 14; requests 16, 16, 11.
- **rtl-07** (/knowledge/parameters-and-generate/): folds opened 14 of 14; requests 15, 15, 10.
- **rtl-08** (/knowledge/what-synthesis-ignores/): folds opened 13 of 13; requests 15, 15, 10.

Not run: real phones, text zoom, landscape, reduced motion, print.

## Coherence pass, first part
Read by: an agent session preparing the publish change (not a council seat review), 2026-12-09, from branch site/publish-rtl-a (base 489068a4, with the five rows set live and the generator run; changes staged, git tree d3cc2303, not yet committed when read): course page, course notes, then rtl-03, rtl-04, rtl-05, rtl-09 and rtl-10 in catalog order, with the blueprint (docs/knowledge-blueprints/verilog-and-systemverilog.md) rows for all ten lessons.
Result: passes with findings. No lesson text misleads and no numbers disagree. Three should-fix-soon items (findings 2, 3 and 5) and one course-wide gap (finding 4) that the planned lessons close when they go live; everything else is a nit. None is fixed here: lesson text changes go in a lesson pull request (C21).

Findings:

1. Course-wide: five of the ten lessons are not live. Rating: none under the per-lesson decision; the course page lists them as coming soon. Each live page reads without them except where findings 2 to 4 say otherwise. Where the pages lean on them:
   - Before this lines name non-live lessons as plain text, with no link: rtl-03 (Modules, ports and hierarchy), rtl-09 (What synthesis ignores), rtl-10 (Modules, ports and hierarchy; Widths, signedness and X; What synthesis ignores). knowledge_nav.py links each once it is live.
   - Recall questions from non-live lessons: Check yourself question 5 of rtl-03 (From RTL is hardware, not a program), rtl-04 (From "Modules, ports and hierarchy"), rtl-09 (From Parameters and generate, finding 2) and rtl-10 (From "What synthesis ignores"); the warm-ups of rtl-09 (rtl-08, finding 3) and rtl-10 (rtl-06). In rtl-03, rtl-04 and rtl-10 each option's explanation carries the idea, so the questions still teach.
   - Text pointing into non-live lessons: rtl-03 stop 1 "an assign line (RTL is hardware, not a program)"; rtl-03 Go deeper "X, the unknown value from Modules, ports and hierarchy"; rtl-10 Go deeper "what lint missed in 'What synthesis ignores'".
   - Pager: rtl-03's Previous is the course page; rtl-05's Next is rtl-09; rtl-10's Next is the course page. The eyebrow keeps the planned numbering (Lesson 9 of 10 after Lesson 5 of 10), as C20 intends.
   - The course page's outcomes sentence (catalog `outcomes`) promises "trace how module instances connect into a design" (rtl-02) and "predict when code ... loses bits" (rtl-06), which no live lesson teaches yet. Rating: nit while the page says 5 of 10 lessons live.

2. rtl-09, Check yourself question 5. Rating: should fix soon. "From Parameters and generate: what is $clog2(20)?" No live page mentions $clog2, so a learner cannot have met it; the explanations ("the base-2 log rounded up") teach it only after a guess. rtl-07's page merged as a draft (pull request #660) after this branch's base and is not live. Fix: ask a question from an earlier live lesson on the route (rtl-04, two back, or rtl-05, one back), or publish rtl-07 first.

3. rtl-09, warm-up. Rating: should fix soon, or closed when rtl-08 is live. "Synthesis ignores # delays, as What synthesis ignores showed" tells the learner a lesson showed them something; the pager brings them here straight from rtl-05, and that lesson is not on the site. The answer itself stands on its own.

4. Terms owned by planned lessons, used on live pages without a definition. Rating: a gap, closed when rtl-01, rtl-02 and rtl-06 go live; nothing misleads.
   - RTL is never expanded on a live page: rtl-03 "RTL uses a procedural block", rtl-09 "The DUT is ordinary RTL", and the course outcomes "a few lines of RTL". rtl-01 owns register-transfer level.
   - module and port (rtl-02) are used on every page, and rtl-09's definition of testbench rests on "a module with no ports". The code shows what they are; no page says it.
   - instance (rtl-04 question 5 "an instance is not a call", rtl-09 "the module instance it sits in") and net (rtl-09 "the same net seen from two levels"; rtl-10 "a 1-bit implicit net", glossed by its context) are rtl-02's.
   - Sized literals: 2'b00 and 1'b0 in rtl-03 and 4'd3 in rtl-04 come before rtl-05 glosses 4'd0 as "0 and 1 written as 4-bit decimal numbers"; the 'b (binary) form is never explained on a live page. rtl-06 owns sized literal.
   - `timescale is in every snippet of rtl-03 and rtl-04 with no word on it; rtl-05 and rtl-09 explain it.
   - Glossed in place, and fine: continuous assignment (rtl-03), X (rtl-04, rtl-05), lint before rtl-10 defines it (rtl-03, rtl-04), synthesis (rtl-10 "turns the code into gates"), truncation and zero extension (rtl-10), # delays, initial and system tasks by example (rtl-09).

5. rtl-10, the Lint definition in the glossary and notes. Rating: should fix soon (public glossary text). The dfn sits in the sentence "Lint does neither.", so the generated glossary and the course notes read "Lint: Lint does neither." Fix in a lesson pull request: put the dfn in the sentence that says what lint does ("A lint tool reads the code as written ...").

6. The label count_none. Rating: nit. In rtl-05 count_none is the counter with no reset. In rtl-10 the Icarus Verilog error shown under the style guide stop reads "count_none.sv:12: error: Net lsat is not defined", where count_none.sv is the `default_nettype none file. Two files of the same name do different things in two lessons a learner reads close together.

7. Verilator. Rating: nit. rtl-04 says "The lint of Verilator, a simulator". rtl-10 sets "A simulator runs your code" against lint, with Icarus Verilog as the simulator and Verilator as the linter; rtl-03 says "Verilator's lint check". Not wrong (Verilator does both), but one description would read more easily.

8. Default assignments. Rating: nit. rtl-03's Go deeper says of the default value "this course uses 0", while rtl-10's count10.sv uses next = count; as its default and calls Run 3's fix "give every output a default value first". rtl-03 also says "The value of a default assignment is a choice", so nothing contradicts, but "this course uses 0" is not true of count10.sv, and rtl-10 says "default value" for what rtl-03 defines as a default assignment.

9. Present tense pointers to courses that are not published. Rating: nit (the same as the Clocks record's finding 8). rtl-04 "The course Testbenches from zero takes this apart"; rtl-05 "The course Testbenches from zero takes this further in 'X and Z in simulation'" and "a topic of the course Clock domain crossing, in its lesson Reset crossings and the reset synchronizer". rtl-09 gets it right: "Testbenches from zero, a later course".

10. Overlap. Rating: nit, no action. The rule "<= in always_ff, = in always_comb, never both in one block" is taught in rtl-04 stop 6 and stated again in rtl-10 stops 3 and 4, which name rtl-04: retrieval, not repetition. The reset style choice (one university guide asks for synchronous resets only, this course uses asynchronous active-low rst_n) appears in rtl-05 stop 6 and rtl-10 stop 4 with the same content.

11. Small copy differences. Rating: nit. rtl-09's Check yourself line reads "Pick an answer and press Check; nothing is counted or kept." where the other four have a full stop. rtl-09 writes "2 x 5 = 10 ns" and "2 x 4 = 8 ns"; rtl-04 writes "2 × 4 = 8".

12. Generator, not lesson text. Rating: nit, for knowledge_nav.py. The notes and glossary capitalise the first letter of a code keyword: "Always_comb block", "Always_ff block".

What checked clean:
- Numbers: every table, worked example and quiz answer recomputed agrees. These are rtl-03's run (0 to 50 ns) and both Try it runs; rtl-04's shift registers with <= and = (x at 5 ns for q2, 1 at 15 ns for q2b) and the swap (5 and 3, or 5 and 5); rtl-05's three counters (q_async 0 at 2 and 48 ns, q_sync 0 at 5 and 55 ns, q_none x throughout); rtl-09's bench times (#12, three edges to 35 ns, #7 to 42, #20 to 62, #18 to 80), the wrap at 165 ns, the #4 clock (period 8 ns, edges 4 and 12 ns) and $clog2(20) = 5; rtl-10's warning line numbers against the snippets as printed (lines 9, 11, 14, 18 and 19 of count_planted.sv; line 15 of count10.sv), 0111 + 0001 into three bits, and the count10 printout.
- One meaning per label: lint (glossed in rtl-03 and rtl-04 as rtl-10 defines it), style guide (rtl-04's gloss and rtl-10's dfn), procedural block, sensitivity list (defined in rtl-04, used in rtl-05 and rtl-10), inferred latch, BLKSEQ as a style warning off unless -Wall (rtl-04 and rtl-10), and the course's reset style (asynchronous, active-low rst_n, stated in rtl-05 and used by rtl-09's counter and rtl-10's count10.sv).
- Terms: the five pages define 22 terms with dfn; a script over every live lesson found no term defined in two lessons.
- Links and pager: Before this lines link only live lessons; Previous and Next run course page, rtl-03, rtl-04, rtl-05, rtl-09, rtl-10, course page; cft-09's Next course now points to this course, whose page shows Clocks, flip-flops and timing as the previous course. No page says "coming soon", "draft" or "not merged" about another lesson.

Difficulty ramp overall: rtl-03 to rtl-05 are consecutive and gentle, each building on the last (procedural blocks, then always_ff, then resets in always_ff). The step from rtl-05 to rtl-09 skips the three trap lessons; rtl-09 mostly stands alone (findings 2 and 3 aside), and rtl-10 glosses what it borrows from rtl-06 and rtl-08 (truncation, zero extension, the missing sensitivity list).

### Status of the findings, first part

- Findings 2, 3 and 5 (should fix soon): open, for lesson pull requests on rtl-09 and rtl-10; finding 3 also closes when rtl-08 is live.
- Finding 4 (course-wide gap): open, closed as rtl-01, rtl-02 and rtl-06 go live.
- The nits are recorded for a later pass; none blocks publishing.

## Accessibility run, first part

Run by: the same agent session, 2026-12-09, headless Chromium 151.0.7922.34 (Playwright 1.62.1), axe-core 4.14.1, against the working tree of site/publish-rtl-a described above, served locally on port 8941 from its site/ folder by a small Node static file server (the first runs used python3 -m http.server; see the 360 px run for why it was replaced).

Result: 0 axe violations on 7 pages in 28 runs; script checks: 0 role="button" on a non-button, 0 of 4 <svg role="img"> without an aria-label, 0 answer parts visible before the first step in 5 predict players (4 of them show SVG aria-labels listed for manual review), and non-native click targets exist: 6 SVG <g> on rtl-03, 11 on rtl-04, 18 on rtl-05 and 20 on rtl-09, mouse and touch shortcuts with no role or tabindex; axe left color-contrast undetermined ("needs review") on 187 nodes across the 7 pages at 1280 px light, so contrast on those nodes is not measured. Page errors across all runs: 0.

Method: 7 pages, each at 390x844 and 1280x800, light and dark (prefers-color-scheme; body background read back as rgb(241, 241, 236) light and rgb(14, 14, 15) dark), scripts on, 28 runs. Every <details> fold opened before axe ran, so fold content is checked; predict-mode answer parts stay hidden (no step taken), so axe does not check them. axe.run with runOnly tags wcag2a, wcag2aa, wcag21a, wcag21aa, axe.min.js injected with page.addScriptTag from the local npm install. The scripts are the Wave 1 runaxe.js and run360.js with a page list for this course (pages.js), plus serve.js and summarize.js; they and the raw results (out/verilog-and-systemverilog-axe.json, out/verilog-and-systemverilog-360.json) are kept outside the repository and not committed. The same axe run over the python server gave the same result (0 violations); its needs-review counts differed on two pages (rtl-09 390 px dark 77 nodes, rtl-10 390 px light 30), and the counts below are from the final run.

### axe-core results per page, first part

**course** (/knowledge/verilog-and-systemverilog/)

- Violations, 390-light, 390-dark, 1280-light, 1280-dark: none.
- Needs review (axe incomplete, not violations), all four: color-contrast, 8 nodes (background color could not be determined due to a background gradient: 7; content contains only non-text characters: 1).

**notes** (/knowledge/notes/verilog-and-systemverilog/)

- Violations, 390-light, 390-dark, 1280-light, 1280-dark: none.
- Needs review, all four: color-contrast, 8 nodes (background gradient: 7; only non-text characters: 1).

**rtl-03** (/knowledge/accidental-latch/)

- Violations, 390-light, 390-dark, 1280-light, 1280-dark: none.
- Needs review, all four: color-contrast, 34 nodes (background gradient: 18; element contains an image node: 8; overlapped by another element: 5; content too short to tell if it is text: 2; only non-text characters: 1).

**rtl-04** (/knowledge/blocking-and-nonblocking/)

- Violations, 390-light, 390-dark, 1280-light, 1280-dark: none.
- Needs review, all four: color-contrast, 35 nodes (background gradient: 18; element contains an image node: 15; content too short: 1; only non-text characters: 1).

**rtl-05** (/knowledge/resets/)

- Violations, 390-light, 390-dark, 1280-light, 1280-dark: none.
- Needs review, 390-light and 390-dark: color-contrast, 41 nodes (background gradient: 17; element contains an image node: 21; overlapped by another element: 1; partially obscured by another element: 1; only non-text characters: 1). 1280-light and 1280-dark: 39 nodes (background gradient: 17; image node: 21; only non-text characters: 1).

**rtl-09** (/knowledge/seeing-your-design/)

- Violations, 390-light, 390-dark, 1280-light, 1280-dark: none.
- Needs review, 390-light and 390-dark: color-contrast, 49 nodes (background gradient: 20; element contains an image node: 24; partially obscured by another element: 4; only non-text characters: 1). 1280-light and 1280-dark: 45 nodes (background gradient: 20; image node: 24; only non-text characters: 1).

**rtl-10** (/knowledge/lint-and-coding-style/)

- Violations, 390-light, 390-dark, 1280-light, 1280-dark: none.
- Needs review, 390-light and 390-dark: color-contrast, 29 nodes (background gradient: 17; partially obscured by another element: 10; partially overlaps other elements: 1; only non-text characters: 1). 1280-light and 1280-dark: 18 nodes (background gradient: 17; only non-text characters: 1).

### Control and label checks per page, first part

Checked by script in every run, before any step, with folds as loaded and again with every fold opened; the results were the same in all four size and color runs of each page. Pointer and key listeners were found by wrapping EventTarget.prototype.addEventListener before page scripts ran.

**course**

- Native controls: 2 button, 0 input, 56 a with href, 0 summary. Elements with role="button" that are not <button>: 0. onclick or onkey attributes: 0.
- Non-native elements with pointer or key listeners: div#menu.menu: click.
- <svg role="img">: 0. Predict-mode players: none.

**notes**

- Native controls: 2 button, 0 input, 76 a with href, 0 summary. Elements with role="button" that are not <button>: 0. onclick or onkey attributes: 0.
- Non-native elements with pointer or key listeners: div#menu.menu: click.
- <svg role="img">: 0. Predict-mode players: none.

**rtl-03**

- Native controls: 9 button, 15 input, 83 a with href, 10 summary. Elements with role="button" that are not <button>: 0. onclick or onkey attributes: 0.
- Non-native elements with pointer or key listeners: div#menu.menu: click; figure#uw-player.kfig: keydown; and 6 SVG <g> click targets (g.kd-cycle), none with a role or tabindex.
- Non-native elements in the tab order: 5 div.kscroll[role=group] (one also .kwave), deliberate scrollers with tabindex="0".
- <svg role="img">: 1; without a non-empty aria-label: 0.
- Predict-mode player figure#uw-player.kfig: 17 answer parts; visible before the first step: 0 with folds as loaded, 0 with folds opened.
  - Visible SVG aria-label inside the player before the first step, for manual review (does it give away the answer?): "Waveform of the recorded run, 0 to 60 ns. op is 00, 01, 10, 11, 11 and 00 from 0, 10, 20, 30, 40 and 50 ns; a and b change with it. The outputs y_latch and y_fixed are in the table below."

**rtl-04**

- Native controls: 20 button, 15 input, 81 a with href, 10 summary. Elements with role="button" that are not <button>: 0. onclick or onkey attributes: 0.
- Non-native elements with pointer or key listeners: div#menu.menu: click; figure#bnw-player.kfig: keydown; div.panel.kpic: keydown; and 11 SVG <g> click targets (g.kd-cycle), none with a role or tabindex.
- Non-native elements in the tab order: 3 pre.kcode[role=group] and 2 div.kscroll[role=group], deliberate scrollers with tabindex="0".
- <svg role="img">: 1; without a non-empty aria-label: 0.
- Predict-mode player figure#bnw-player.kfig: 27 answer parts; visible before the first step: 0 with folds as loaded, 0 with folds opened.
  - Visible SVG aria-label, for manual review: "Waveform of the recorded run, 0 to 40 ns. clk rises at 5, 15, 25 and 35 ns; d is 1 from 12 to 22 ns. q1 and q1b are the first stages; the second stages, q2 and q2b, are in the table below."

**rtl-05**

- Native controls: 9 button, 15 input, 82 a with href, 11 summary. Elements with role="button" that are not <button>: 0. onclick or onkey attributes: 0.
- Non-native elements with pointer or key listeners: div#menu.menu: click; figure#rsw-player.kfig: keydown; and 18 SVG <g> click targets (g.kd-cycle), none with a role or tabindex.
- Non-native elements in the tab order: 5 div.kscroll[role=group], deliberate scrollers with tabindex="0".
- <svg role="img">: 1; without a non-empty aria-label: 0.
- Predict-mode player figure#rsw-player.kfig: 61 answer parts; visible before the first step: 0 with folds as loaded, 0 with folds opened.
  - Visible SVG aria-label, for manual review: "Waveform of the recorded run, 0 to 68 ns. clk rises at 5, 15, 25 ns and every 10 ns after. rst_n is low from 2 to 12 ns and from 48 to 62 ns. The three counters are in the table below."

**rtl-09**

- Native controls: 16 button, 15 input, 82 a with href, 12 summary. Elements with role="button" that are not <button>: 0. onclick or onkey attributes: 0.
- Non-native elements with pointer or key listeners: div#menu.menu: click; figure#cw-player.kfig: keydown; div.kfig: keydown; and 20 SVG <g> click targets (g.kd-cycle), none with a role or tabindex.
- Non-native elements in the tab order: 3 div.kscroll[role=group] (one also .kwave) and 5 pre.kcode[role=group], deliberate scrollers with tabindex="0".
- <svg role="img">: 1; without a non-empty aria-label: 0.
- Predict-mode player figure#cw-player.kfig: 23 answer parts; visible before the first step: 0 with folds as loaded, 0 with folds opened.
  - Visible SVG aria-label, for manual review: "Waveform of the recorded run, 0 to 80 ns. clk rises at 5, 15, 25, 35, 45, 55, 65 and 75 ns. rst_n and en rise at 12 ns; en is 0 from 42 to 62 ns. count is in the table below."

**rtl-10**

- Native controls: 15 button, 15 input, 80 a with href, 12 summary. Elements with role="button" that are not <button>: 0. onclick or onkey attributes: 0.
- Non-native elements with pointer or key listeners: div#menu.menu: click; div#lint-run.panel.kpic: keydown.
- Non-native elements in the tab order: 9 div.kscroll[role=group], deliberate scrollers with tabindex="0".
- <svg role="img">: 0.
- Predict-mode player div#lint-run.panel.kpic: 2 answer parts; visible before the first step: 0 with folds as loaded, 0 with folds opened. No SVG inside.

Notes on the listeners, read from the Clocks record and the kit code, not re-run here: div#menu.menu is the site menu panel; the figure and div keydown listeners are the kit players' arrow, Home and End keys; a g.kd-cycle click in kit/v1/wave.js calls the same show(k) that the native Back and Next buttons reach.

Not run: a keyboard pass (Tab order, focus indicators), a screen reader, high-contrast or forced-colors mode, zoom to 200 or 400 percent, reduced motion, tap target sizes.

## 360 px run, first part

Run by: the same agent session, 2026-12-09, headless Chromium 151.0.7922.34 (Playwright 1.62.1), against the same working tree, served locally on port 8941.

Result: 7 pages, 21 page loads (360x800: light scripts on, dark scripts on, light scripts off): 0 console errors or warnings, 0 page errors, 0 failed requests, 0 off-site requests, 0 loads with horizontal page overflow.

Method: as in the Clocks record (run360.js): every <details> fold opened before measuring, through the DevTools protocol, which also works with page scripts off. Overflow measured as document.documentElement.scrollWidth against clientWidth, and, because nirmaan.css sets overflow-x: clip on body, also by listing every rendered element whose box passes the viewport edge and is not inside an overflow-x auto or scroll box or another clipping box; selftest360.js, run on rtl-03, found an injected 600 px box (scrollWidth 600, one element listed) and ignored a 900 px box inside .kscroll. Failed requests are requestfailed events plus responses with status 400 or more; off-site is any request whose host is not 127.0.0.1.

Server note: two earlier runs against python3 -m http.server had net::ERR_CONNECTION_RESET on local requests (kit files such as wave.css and quiz.js, and one prefetch), 4 failures in 3 of 21 loads and then 6 in 5 loads, on different pages each time, with a console error for each. With a Node static server (listen backlog 511) the run above had none. The resets are read as the local test server dropping connections, not as a page fault; that reading is not proven beyond the clean third run.

**course** (/knowledge/verilog-and-systemverilog/)

- light scripts on, dark scripts on, light scripts off: HTTP 200; console errors or warnings 0; page errors 0; failed requests 0; off-site requests 0; scrollWidth 360, clientWidth 360; elements past the viewport outside scrollers 0; folds opened 0 of 0; requests 7, 7, 6, all to 127.0.0.1.

**notes** (/knowledge/notes/verilog-and-systemverilog/)

- light scripts on, dark scripts on, light scripts off: HTTP 200; console errors or warnings 0; page errors 0; failed requests 0; off-site requests 0; scrollWidth 360, clientWidth 360; elements past the viewport outside scrollers 0; folds opened 0 of 0; requests 7, 7, 6, all to 127.0.0.1.

**rtl-03** (/knowledge/accidental-latch/)

- light scripts on, dark scripts on, light scripts off: HTTP 200; console errors or warnings 0; page errors 0; failed requests 0; off-site requests 0; scrollWidth 360, clientWidth 360; elements past the viewport outside scrollers 0; folds opened 10 of 10; requests 14, 14, 10, all to 127.0.0.1.

**rtl-04** (/knowledge/blocking-and-nonblocking/)

- light scripts on, dark scripts on, light scripts off: HTTP 200; console errors or warnings 0; page errors 0; failed requests 0; off-site requests 0; scrollWidth 360, clientWidth 360; elements past the viewport outside scrollers 0; folds opened 10 of 10; requests 15, 15, 10, all to 127.0.0.1.

**rtl-05** (/knowledge/resets/)

- light scripts on, dark scripts on, light scripts off: HTTP 200; console errors or warnings 0; page errors 0; failed requests 0; off-site requests 0; scrollWidth 360, clientWidth 360; elements past the viewport outside scrollers 0; folds opened 11 of 11; requests 14, 14, 10, all to 127.0.0.1.

**rtl-09** (/knowledge/seeing-your-design/)

- light scripts on, dark scripts on, light scripts off: HTTP 200; console errors or warnings 0; page errors 0; failed requests 0; off-site requests 0; scrollWidth 360, clientWidth 360; elements past the viewport outside scrollers 0; folds opened 12 of 12; requests 15, 15, 10, all to 127.0.0.1.

**rtl-10** (/knowledge/lint-and-coding-style/)

- light scripts on, dark scripts on, light scripts off: HTTP 200; console errors or warnings 0; page errors 0; failed requests 0; off-site requests 0; scrollWidth 360, clientWidth 360; elements past the viewport outside scrollers 0; folds opened 12 of 12; requests 13, 13, 9, all to 127.0.0.1.

Not run: real phones, text zoom, landscape, reduced motion, print.
