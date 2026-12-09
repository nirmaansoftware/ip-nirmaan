# Writing hardware in Verilog and SystemVerilog: course records

The course definition of done (council record 2026-12-07, C25) asks for a coherence pass, an accessibility run and a 360 px run. Under the founder's decision of 2026-12-07 (addendum item 4: each lesson is published when it passes its checks), this course is published in parts. This file records the checks for its first five live lessons, rtl-03, rtl-04, rtl-05, rtl-09 and rtl-10, with the course page and the course notes, read and run on branch site/publish-rtl-a. rtl-01, rtl-02 and rtl-06 to rtl-08 stay planned; the checks below are to be repeated for each of them when it is published.

## Coherence pass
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

### Status of the findings

- Findings 2, 3 and 5 (should fix soon): open, for lesson pull requests on rtl-09 and rtl-10; finding 3 also closes when rtl-08 is live.
- Finding 4 (course-wide gap): open, closed as rtl-01, rtl-02 and rtl-06 go live.
- The nits are recorded for a later pass; none blocks publishing.

## Accessibility run

Run by: the same agent session, 2026-12-09, headless Chromium 151.0.7922.34 (Playwright 1.62.1), axe-core 4.14.1, against the working tree of site/publish-rtl-a described above, served locally on port 8941 from its site/ folder by a small Node static file server (the first runs used python3 -m http.server; see the 360 px run for why it was replaced).

Result: 0 axe violations on 7 pages in 28 runs; script checks: 0 role="button" on a non-button, 0 of 4 <svg role="img"> without an aria-label, 0 answer parts visible before the first step in 5 predict players (4 of them show SVG aria-labels listed for manual review), and non-native click targets exist: 6 SVG <g> on rtl-03, 11 on rtl-04, 18 on rtl-05 and 20 on rtl-09, mouse and touch shortcuts with no role or tabindex; axe left color-contrast undetermined ("needs review") on 187 nodes across the 7 pages at 1280 px light, so contrast on those nodes is not measured. Page errors across all runs: 0.

Method: 7 pages, each at 390x844 and 1280x800, light and dark (prefers-color-scheme; body background read back as rgb(241, 241, 236) light and rgb(14, 14, 15) dark), scripts on, 28 runs. Every <details> fold opened before axe ran, so fold content is checked; predict-mode answer parts stay hidden (no step taken), so axe does not check them. axe.run with runOnly tags wcag2a, wcag2aa, wcag21a, wcag21aa, axe.min.js injected with page.addScriptTag from the local npm install. The scripts are the Wave 1 runaxe.js and run360.js with a page list for this course (pages.js), plus serve.js and summarize.js; they and the raw results (out/verilog-and-systemverilog-axe.json, out/verilog-and-systemverilog-360.json) are kept outside the repository and not committed. The same axe run over the python server gave the same result (0 violations); its needs-review counts differed on two pages (rtl-09 390 px dark 77 nodes, rtl-10 390 px light 30), and the counts below are from the final run.

### axe-core results per page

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

### Control and label checks per page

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

## 360 px run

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
