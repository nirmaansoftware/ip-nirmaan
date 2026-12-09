# State machines in RTL: course records

The course definition of done (council record 2026-12-07, C25) asks for a coherence pass, an accessibility run and a 360 px run. Under the founder's decision of 2026-12-07 (addendum item 4: each lesson is published when it passes its checks), this file records them for the course's first publish: all four lessons, fsm-01 to fsm-04, with the course page and the course notes. The publish is on branch site/publish-fsm-rtl-b (commit e116884b, base ee42a718). Because its diff with the five remaining lessons of Writing hardware in Verilog and SystemVerilog was over 180,000 bytes, those five go live in a second change, branch site/publish-rtl-b (commit 47e99084, made from e116884b). Both states were checked.

## Coherence pass
Read by: a read-only agent started by the agent session preparing the publish change (not a council seat review), 2026-12-09, from the plain text of each page's main element as built with all nine lessons of this publish live (the same site/ as commit 47e99084): course page, fsm-01 to fsm-04 in catalog order, course notes, with the blueprint (docs/knowledge-blueprints/state-machines-in-rtl.md), the catalog and the lessons it leans on (cft-08, cft-09, dl-05 and dl-06 read in full; rtl-01 to rtl-10 searched by term). The preparing session checked these quotes against the built pages before recording them: the Two-block style and Stop bit glossary entries (finding 1), "numbered 1 to 3 in its table" and "clock n is at 100 + 10n ns" (finding 2), the missing "Pick an answer" line on fsm-01, fsm-03 and fsm-04 (finding 6) and fsm-02's unlabelled question 6 (finding 5).
Result: passes with findings. No lesson text misleads and every number recomputed agrees. One should-fix-soon item (finding 1, public glossary text); everything else is a nit. Nothing blocks publishing, in the window between the two changes either (finding 13). None is fixed here: lesson text changes go in a lesson pull request (C21).

Findings:

1. Glossary and course notes: definitions that lean on their sentence's context. Rating: should fix soon (public glossary text; the same kind as finding 5 of the Verilog record, "Lint: Lint does neither.").
   - Two-block style: "This is two-block style: the state register in one always_ff block, ... in that block or, as here, in assign lines." "This is" and "as here" mean nothing outside fsm-01.
   - Stop bit: "Eight data bits follow, least significant first, then a stop bit: a 1 lasting one bit, ...". The entry starts in the middle of a description of the frame.
   - Weaker, nits: Bit period starts "With no clock wire, the receiver cannot see where one bit ends ..."; Registered output ends with the lesson's signal names, "found_q takes whether next is S1101 (a flip-flop fed by found would be a clock late)".
   - Fix in a lesson pull request: put each dfn in a sentence that stands alone.

2. "Clock n" means two things, and fsm-04 numbers one table against its own rule. Rating: nit.
   - In cft-09's Try it, fsm-01's Try it and fsm-03, "clock k" is a cycle: "found is 1 in clock 5", "the state becomes S1101 only at the edge that ends clock 5".
   - In fsm-04 it is an edge: "Clock 0 is the first rising edge to see it low, at 100 ns; clock n is at 100 + 10n ns".
   - fsm-04's false-start player then numbers the first edge that sees rx low as 1: "The player steps the run's edges at 1060, 1070 and 1080 ns, numbered 1 to 3 in its table". By the page's rule 1060 ns would be clock 0.
   - The four run tables also use four column conventions, each stated on its page: fsm-01 "one column per change", fsm-02 "the inputs that edge saw and the state it loaded", fsm-03 "one clock cycle", fsm-04 "the values just after each rising edge".

3. fsm-04 warm-up. Rating: nit. "From Registers, counters and shift registers: a 4-bit register shifts right at each edge, the new bit going into bit 3. From 0000 it takes in 1, then 0." cft-08 only shifts left into bit 0 ("each edge moves every bit one place left and puts IN in Q0"). The question states the direction, so it can be answered, but it is the mirror of cft-08 rather than recall; "the other way from that lesson" would help.

4. fsm-04's Before this line. Rating: nit. It names "Worked example: a sequence detector" (fsm-03), which nothing on the page uses; its recall question 6 is "From State encoding", and fsm-02 is not in the line. The one fsm-03 idea that applies (valid loads a register at the edge, a registered output) is not pointed to.

5. Recall labels. Rating: nit. fsm-02 question 6 ("A lint tool warns that next is not assigned on every path ...") is the blueprint's two-lessons-back question on rtl-10 but has no "From ..." label. The labels that exist vary: fsm-01 'From "Seeing your design":' (quoted, shortened), fsm-03 "From Coding a state machine:", fsm-04 "From State encoding:" (shortened).

6. Small copy differences. Rating: nit. fsm-01, fsm-03 and fsm-04 have no "Pick an answer and press Check" line; fsm-02 has it with a semicolon ("Pick an answer and press Check; nothing is counted or kept."). fsm-02 numbers its questions ("1. A state machine has 6 states ..."), the other three do not. fsm-02 writes "One-hot 2 x 4 = 8"; fsm-04 writes "8 + 16 × 9 = 152".

7. The same recall item many times. Rating: nit. "Flip-flops for N states in binary" appears five times on the route: cft-09 question 3 (6 states), rtl-02 question 5 (6 states), fsm-02 question 1 (6 states), the fsm-03 warm-up (5 states) and fsm-04 question 6 (5 states). fsm-03 question 6 ("the clock period is 10 ns, and an input changes 3 ns after a rising edge") repeats fsm-01 question 3 with the same numbers.

8. Overlap: glitch-free and registered outputs. Rating: nit. Explained in cft-09's Go deeper, fsm-01's Go deeper, fsm-02's Go deeper ("An output that must never glitch is better loaded into a flip-flop of its own") and fsm-03 stop 5, where registered output is defined. fsm-02's and fsm-03's explanations of why decoded state bits glitch make the same point; fsm-03 could point back to fsm-02. They do not contradict each other.

9. Labels for the default. Rating: nit. fsm-01 "The default line", fsm-02 "the default branch" and calls case items labels ("covers every pattern no label names"), while fsm-01's Go deeper and rtl-03 say item. fsm-01's next = state; is a default assignment in rtl-03's sense without being named so; rtl-03's Go deeper "this course uses 0" is now contradicted here as well as in rtl-10 (Verilog record finding 8).

10. "tick". Rating: nit. fsm-01's summary sentence says "the step changes only when the clock ticks", and the same page names an input tick ("each tick, a one-clock pulse from a timer, moves it on"). The page glosses it, but one word carries two meanings.

11. Terms used without a gloss. Rating: nit. fsm-02: "Its fsm pass skips a register marked with the attribute (* fsm_encoding = "none" *)": attribute, the (* *) syntax and "fsm pass" (a Yosys step) are not explained on the route. fsm-03's code "parameter bit OVERLAP = 1'b1": the bit type is not explained on any page read.

12. fsm-01's width rule. Rating: nit. "Style rules ask for logic and $clog2(N) bits (log2 of N, rounded up) for N names." fsm-02's one-hot copy has logic [3:0] for 4 names, right for one-hot, but fsm-01 does not say its rule is for binary.

13. The window between the two changes (fsm live with e116884b; rtl-01, rtl-02, rtl-06, rtl-07 and rtl-08 live with 47e99084). Rating: none if the second change follows, otherwise nit. No fsm page names rtl-01, rtl-06, rtl-07 or rtl-08 by title and no recall question comes from them. In the window, fsm-01's Before this shows "Modules, ports and hierarchy" as plain text with no link (the page glosses module in place); syntax only rtl-06 and rtl-07 explain is shown bare (4'b0001 in fsm-02; 1'b1 and the #( ) parameter list in fsm-03, which glosses parameter in prose; '0, W'(...), localparam and {rx, data[7:1]} in fsm-04's Go deeper source); netlist is glossed in place in fsm-02 ("a netlist of gates and flip-flops"). Nothing points to a missing page as "showed" or "next".

14. cft-09's pointer to this course. Rating: nit. cft-09's Go deeper on merging equivalent states ends "The course State machines in RTL writes them as code." The course is now live, but the name is not linked, and the course never merges states (the blueprint lists state minimisation as not covered). Read as "writes state machines as code" it is true.

15. Generator, not lesson text. Rating: nit, for knowledge_nav.py.
   - The Illegal state definition in the notes and glossary reads "there are 2^k - N of them", where the lesson renders 2<sup>k</sup>.
   - The notes header says "Lessons written before these sections show only their title and link here." with 4 of 4 lessons having the sections (the Verilog notes show the same).
   - fsm-04's end card reads "Back to the course State machines in RTL Every lesson in this course, on one page."; it is the only last lesson of a live course with no next course.
   - The notes breadcrumb is Home, Knowledge, State machines in RTL, Course notes; the lesson pages include Chip design. Other notes pages were not compared.

16. Blueprint only, no page affected. Rating: nit. fsm-02's Go deeper uses illegal patterns 0101 and 1010 where the blueprint says 0011 and 1100 (the page is consistent: 0101 is GO's bit plus WALK's bit). fsm-03 counts clocks 1 to 8 where the blueprint counts c0 to c7. fsm-01's Try it has one input sequence, not three stored runs; fsm-04 has one Try it run, with the false start in the stop 4 player. fsm-02 question 6's answer drops the blueprint's "(some tools stop with an error inside always_comb)". The blueprint says about 50 minutes; the course page computes 46. The blueprint's whole-course check is not on the course page (no course page on the site has one).

What checked clean:
- Numbers, recomputed by hand, all agree: fsm-01's 11-step run table, the whole run (go before 30 and from 90 ns, walk 50 to 70 ns), the Try it trace over 8 clocks and the five quiz answers; fsm-02's three-run edge table (binary 00, 01, 10, 11, 00; Gray 00, 01, 11, 10, 00; one-hot), bits flipped per round 6, 4 and 8, flip-flops 2, 2 and 4, illegal codes 0, 0 and 12, the 9-state and 6-state counts and the six quiz answers; fsm-03's picture run for both detectors, runs 1 to 3 state by state, the bench totals (7 finds overlapping, 5 not), the prefix rule on every arrow, the 4-state Mealy count, the warm-up and six quiz answers; fsm-04's RTL traced by hand (cnt, nbits, data 00 then 80 at clock 10), samples at 6 + 4k (stop at 480 ns), the byte trace 00, 80, 40, 20, 90, C8, 64, B2, the 16-clock rule (start 8, data 24 + 16k, stop 152), the false-start and bad-stop runs, 0.5 / 9.5 (about 5%), the warm-up and six quiz answers. Not recomputed: the Yosys log's encoding map and the netlist's behaviour from 0000 and 0101 (recorded tool output); no simulation was re-run.
- Terms: no term is defined twice across the live lessons (the generator refuses a duplicate, and the built glossary's entries have no duplicate names); the fsm pages define the blueprint's 12 terms; binary encoding, state encoding, next-state logic, Moore and Mealy link to cft-09, Gray code to dl-05, one-hot to dl-06, glitch to cft-05, metastability and setup time to cft-06, counter and shift register to cft-08. Glossed in place: module, latch, assign, $clog2, int, unique case, parameter, Verilator, FPGA, netlist, UART.
- One meaning per label: state, next and state register; Moore (fsm-01, fsm-03) and Mealy (fsm-04, done and bad_stop on its arrows), as cft-09 defines them; one-hot and Gray across dl-06, cft-09, rtl-02 and fsm-02; start bit, stop bit, bit period and oversampling. Every fsm snippet uses the Verilog course's reset style (always_ff @(posedge clk or negedge rst_n), if (!rst_n)) and its rule: <= in every always_ff, = in every always_comb.
- Links and pager: every in-text link and every Before this title targets a live page after this publish; Previous and Next run course page, fsm-01, fsm-02, fsm-03, fsm-04, course page; eyebrows read Lesson n of 4; the course page's Previous course is Writing hardware in Verilog and SystemVerilog, and rtl-10's Next course is this course. Recall sources are on the route and live (rtl-09, rtl-10 unlabelled, fsm-01, cft-08, fsm-02). 9 + 13 + 12 + 12 = 46 minutes, as the course page says. No fsm page names an unpublished course.
- Not checked: the drawings beyond their aria-labels, the players' behaviour, the sources, the full text of rtl-01, rtl-06, rtl-07, rtl-08 and rtl-10 and of the Digital logic lessons other than dl-05 and dl-06.

Difficulty ramp overall: fsm-01 is a gentle start, putting cft-09's machine and rtl-03 to rtl-05's blocks side by side. fsm-02 is the densest page (13 minutes: counting codes, flipped bits, illegal states, and a real Yosys log with a netlist Go deeper). fsm-03 eases off with one new idea, the longest-prefix rule. fsm-04 is the steepest: two counters, a shift register, a Mealy machine, sample arithmetic, the edge meaning of "clock n" (finding 2) and a Go deeper on metastability and drift; nothing before it prepares the half-bit counter. No lesson is out of order; fsm-04's dependence on fsm-03 is in name only (finding 4).

### Status of the findings

- Finding 1 (should fix soon): open, for lesson pull requests on fsm-01 and fsm-04.
- Finding 13: closes when site/publish-rtl-b merges after site/publish-fsm-rtl-b.
- Finding 15: open, for knowledge_nav.py (tools pull request).
- The other nits are recorded for a later pass; none blocks publishing.

## Accessibility run

Run by: the agent session preparing the publish change, 2026-12-09, headless Chromium 151.0.7922.34 (Playwright 1.62.1), axe-core 4.14.1, Node 26.5.0, served locally on port 8942 from the site/ folder by a Node static file server (listen backlog 511), stopped after each run. Two runs:

- Run A, fsm only: the working tree of site/publish-fsm-rtl-b with the four rows set live and the generator run, the same site/knowledge/ as commit e116884b (the launch list edit to site/README.md came after the run). 6 pages, 24 runs.
- Run B, final: the working tree of site/publish-rtl-b, the same site/knowledge/ as commit 47e99084 (all nine lessons of this publish live). The same 6 pages plus the 7 Verilog pages recorded in docs/knowledge-courses/verilog-and-systemverilog.md, 52 runs.

Result: 0 axe violations on the 6 pages in both runs; script checks: 0 role="button" on a non-button, 0 of 8 <svg role="img"> without an aria-label, 0 answer parts visible before the first step in 6 predict players (each shows an SVG aria-label, listed for manual review), and non-native click targets exist: 11 SVG <g> on fsm-01, 10 on fsm-02, 9 on fsm-03 and 11 on fsm-04, mouse and touch shortcuts with no role or tabindex; axe left color-contrast undetermined ("needs review") on 245 nodes across the 6 pages at 1280 px light in run A, so contrast on those nodes is not measured. Page errors across all runs: 0. Between the runs only fsm-01 changed (its Before this line links Modules, ports and hierarchy in run B: one more a with href, one more needs-review node).

Method: as in the Verilog record. Each page at 390x844 and 1280x800, light and dark (prefers-color-scheme; body background read back as rgb(241, 241, 236) light and rgb(14, 14, 15) dark), scripts on. Every <details> fold opened before axe ran; predict-mode answer parts stay hidden (no step taken), so axe does not check them. axe.run with runOnly tags wcag2a, wcag2aa, wcag21a, wcag21aa, axe.min.js injected with page.addScriptTag from the local npm install. The scripts (runaxe.js, run360.js, selftest360.js, serve.js, summarize.js, pages.js, the Verilog record's with a page list for this publish and port 8942) and the raw results (out/fsm-only-axe.json, out/fsm-only-360.json, out/fsm-rtl-axe.json, out/fsm-rtl-360.json) are kept outside the repository and not committed.

### axe-core results per page

Counts are from run A; run B's are the same except fsm-01.

**course** (/knowledge/state-machines-in-rtl/)

- Violations, 390-light, 390-dark, 1280-light, 1280-dark: none.
- Needs review (axe incomplete, not violations), all four: color-contrast, 8 nodes (background color could not be determined due to a background gradient: 7; content contains only non-text characters: 1).

**notes** (/knowledge/notes/state-machines-in-rtl/)

- Violations, all four: none.
- Needs review, all four: color-contrast, 8 nodes (background gradient: 7; only non-text characters: 1).

**fsm-01** (/knowledge/coding-a-state-machine/)

- Violations, all four: none.
- Needs review, 390-light and 390-dark: color-contrast, 70 nodes (background gradient: 21; element contains an image node: 23; overlapped by another element: 24; partially obscured by another element: 1; only non-text characters: 1). 1280-light and 1280-dark: 69 nodes (background gradient: 21; image node: 23; overlapped: 24; only non-text characters: 1). Run B: 71 and 70 (background gradient: 22).

**fsm-02** (/knowledge/state-encoding/)

- Violations, all four: none.
- Needs review, 390-light and 390-dark: color-contrast, 94 nodes (background gradient: 17; image node: 19; overlapped: 10; partially obscured: 17; content too short to tell if it is text: 30; only non-text characters: 1). 1280-light and 1280-dark: 47 nodes (background gradient: 17; image node: 19; overlapped: 10; only non-text characters: 1).

**fsm-03** (/knowledge/sequence-detector/)

- Violations, all four: none.
- Needs review, 390-light and 390-dark: color-contrast, 57 nodes (background gradient: 16; content too short: 16; overlapped: 5; partially obscured: 7; image node: 12; only non-text characters: 1). 1280-light and 1280-dark: 50 nodes (the same less the 7 partially obscured).

**fsm-04** (/knowledge/serial-receiver/)

- Violations, all four: none.
- Needs review, all four: color-contrast, 63 nodes (background gradient: 17; image node: 21; content too short: 13; overlapped: 11; only non-text characters: 1).

### Control and label checks per page

Checked by script in every run, before any step, with folds as loaded and again with every fold opened; the results were the same in all four size and color runs of each page. Pointer and key listeners were found by wrapping EventTarget.prototype.addEventListener before page scripts ran.

**course**

- Native controls: 2 button, 0 input, 55 a with href, 0 summary. Elements with role="button" that are not <button>: 0. onclick or onkey attributes: 0.
- Non-native elements with pointer or key listeners: div#menu.menu: click.
- <svg role="img">: 0. Predict-mode players: none.

**notes**

- Native controls: 2 button, 0 input, 65 a with href, 0 summary. role="button" on a non-button: 0. onclick or onkey attributes: 0.
- Non-native elements with pointer or key listeners: div#menu.menu: click.
- <svg role="img">: 0. Predict-mode players: none.

**fsm-01**

- Native controls: 11 button, 15 input, 80 a with href (81 in run B), 9 summary. role="button" on a non-button: 0. onclick or onkey attributes: 0.
- Non-native elements with pointer or key listeners: div#menu.menu: click; figure#cs-player.kfig: keydown; figure.kfig.ktry: keydown; and 11 SVG <g> click targets (g.kd-cycle), none with a role or tabindex.
- Non-native elements in the tab order: 4 div.kscroll[role=group] (one also .kit-hidden), deliberate scrollers with tabindex="0".
- <svg role="img">: 3; without a non-empty aria-label: 0.
- Predict-mode player figure#cs-player.kfig: 40 answer parts; visible before the first step: 0 with folds as loaded, 0 with folds opened.
  - Visible SVG aria-label, for manual review: "Waveform of the recorded run, 20 to 54 ns, one column per change from 20 to 52 ns. clk rises at 20, 30, 40 and 50 ns. req is 1 from 22 to 32 ns, tick from 42 to 52 ns. next, state and go are in the table below."
- Predict-mode player figure.kfig.ktry (Try it): 1 answer part; visible before the first step: 0 and 0.
  - Visible SVG aria-label, for manual review: "The crossing controller again, with the same states, outputs and arrows as the diagram above."

**fsm-02**

- Native controls: 17 button, 18 input, 82 a with href, 12 summary. role="button" on a non-button: 0. onclick or onkey attributes: 0.
- Non-native elements with pointer or key listeners: div#menu.menu: click; figure#se-player.kfig: keydown; div.kfig: keydown; and 10 SVG <g> click targets (g.kd-cycle), none with a role or tabindex.
- Non-native elements in the tab order: 3 div.kscroll[role=group] (one also .kwave) and 2 pre.kcode[role=group], deliberate scrollers with tabindex="0".
- <svg role="img">: 1; without a non-empty aria-label: 0.
- Predict-mode player figure#se-player.kfig: 37 answer parts; visible before the first step: 0 and 0.
  - Visible SVG aria-label, for manual review: "Waveform of the recorded run, one column per rising edge from 10 to 100 ns. req is 1 at the 30 ns edge, tick at 50, 70 and 90 ns. bin.state is 00, then 01 from 30 ns, 10 from 50, 11 from 70, 00 from 90; gray.state 00, 01, 11, 10, 00 at the same edges; in both, go is 1 until 30 ns and from 90 ns, walk from 50 to 70 ns. The one-hot run is in the table."

**fsm-03**

- Native controls: 12 button, 18 input, 78 a with href, 14 summary. role="button" on a non-button: 0. onclick or onkey attributes: 0.
- Non-native elements with pointer or key listeners: div#menu.menu: click; figure#sd-player.kfig: keydown; figure.kfig: keydown; and 9 SVG <g> click targets (g.kd-cycle), none with a role or tabindex.
- Non-native elements in the tab order: 6 div.kscroll[role=group] (one also .kit-hidden, one also .kwave) and 1 pre.kcode[role=group], deliberate scrollers with tabindex="0".
- <svg role="img">: 2; without a non-empty aria-label: 0.
- Predict-mode player figure#sd-player.kfig: 2 answer parts; visible before the first step: 0 and 0.
  - Visible SVG aria-label, for manual review: "State diagram of the overlapping 1101 detector, S0 first; found is 1 in S1101 only. On 1: S0 to S1, S1 to S11, S11 stays, S110 to S1101, S1101 to S11. On 0: S11 to S110, every other state to S0."

**fsm-04**

- Native controls: 12 button, 18 input, 83 a with href, 12 summary. role="button" on a non-button: 0. onclick or onkey attributes: 0.
- Non-native elements with pointer or key listeners: div#menu.menu: click; figure#sr-player.kfig: keydown; figure.kfig.ktry: keydown; and 11 SVG <g> click targets (g.kd-cycle), none with a role or tabindex.
- Non-native elements in the tab order: 3 div.kscroll[role=group] (one also .kit-hidden) and 1 pre.kcode[role=group], deliberate scrollers with tabindex="0".
- <svg role="img">: 2; without a non-empty aria-label: 0.
- Predict-mode player figure#sr-player.kfig: 27 answer parts; visible before the first step: 0 and 0.
  - Visible SVG aria-label, for manual review: "Waveform of the recorded run, clocks 0 to 10 (100 to 200 ns), one column per rising edge. rx is 0, then 1 from 172 ns. state is 1 at clocks 0 and 1, then 2. cnt counts 1, 0, then 3, 2, 1, 0 again and again. nbits and data are in the table below."
- Predict-mode player figure.kfig.ktry (Try it): 1 answer part; visible before the first step: 0 and 0.
  - Visible SVG aria-label, for manual review: "State diagram of the receiver, IDLE first. IDLE goes to START when rx is 0. At a sample point, START goes to DATA if rx is 0, else back to IDLE; DATA goes to STOP after the last bit; STOP goes to IDLE with done if rx is 1, else to WAIT_HIGH with bad_stop. WAIT_HIGH goes to IDLE when rx is 1. Otherwise each state stays."

Notes on the listeners, read from the earlier records and the kit code, not re-run here: div#menu.menu is the site menu panel; the figure and div keydown listeners are the kit players' arrow, Home and End keys; a g.kd-cycle click in kit/v1/wave.js calls the same show(k) that the native Back and Next buttons reach.

Not run: a keyboard pass (Tab order, focus indicators), a screen reader, high-contrast or forced-colors mode, zoom to 200 or 400 percent, reduced motion, tap target sizes.

## 360 px run

Run by: the same agent session, 2026-12-09, headless Chromium 151.0.7922.34 (Playwright 1.62.1), against the same two working trees as the accessibility run, served locally on port 8942 by the Node static file server.

Result: 6 pages, 18 page loads in run A and the same 18 again in run B (360x800: light scripts on, dark scripts on, light scripts off): 0 console errors or warnings, 0 page errors, 0 failed requests, 0 off-site requests, 0 loads with horizontal page overflow.

Method: as in the Verilog record (run360.js): every <details> fold opened before measuring, through the DevTools protocol, which also works with page scripts off. Overflow measured as document.documentElement.scrollWidth against clientWidth, and, because nirmaan.css sets overflow-x: clip on body, also by listing every rendered element whose box passes the viewport edge and is not inside an overflow-x auto or scroll box or another clipping box; selftest360.js, run on fsm-01 in run A's tree, found an injected 600 px box (scrollWidth 600, one element listed) and ignored a 900 px box inside .kscroll. Failed requests are requestfailed events plus responses with status 400 or more; off-site is any request whose host is not 127.0.0.1.

Per page, light scripts on, dark scripts on, light scripts off, in both runs: HTTP 200; console errors or warnings 0; page errors 0; failed requests 0; off-site requests 0; scrollWidth 360, clientWidth 360; elements past the viewport outside scrollers 0; all requests to 127.0.0.1.

- **course** (/knowledge/state-machines-in-rtl/): folds opened 0 of 0; requests 7, 7, 6.
- **notes** (/knowledge/notes/state-machines-in-rtl/): folds opened 0 of 0; requests 7, 7, 6.
- **fsm-01** (/knowledge/coding-a-state-machine/): folds opened 9 of 9; requests 16, 16, 11.
- **fsm-02** (/knowledge/state-encoding/): folds opened 12 of 12; requests 15, 15, 10.
- **fsm-03** (/knowledge/sequence-detector/): folds opened 14 of 14; requests 16, 16, 11.
- **fsm-04** (/knowledge/serial-receiver/): folds opened 12 of 12; requests 16, 16, 11.

Not run: real phones, text zoom, landscape, reduced motion, print.
