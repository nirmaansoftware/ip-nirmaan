# Digital logic: course records

The course definition of done (council record 2026-12-07, C25) asks for a coherence pass, an accessibility run and a 360 px run before the course is published. This file records them for Digital logic, read and run on branch site/publish-dl (publish pull request #639).

## Coherence pass
Read by: product-lead seat (agent), 2026-12-08, the course in order from branch site/publish-dl at commit 9aaa51c3.
Result: passes with findings (none blocks publishing; two should be fixed soon).

Read: the course page, then dl-01 to dl-08 in catalog order as text, each lesson's blueprint row in docs/knowledge-blueprints/digital-logic.md, and "What is inside a chip?" (Chips for everyone, the course before this one, linked from dl-03). The terms each lesson defines match the blueprint's words table exactly, and each is defined once. The arithmetic in every worked example, table and quiz answer that I checked is right, and the ranges, definitions and flag rules agree from lesson to lesson.

Findings:

- dl-08, should fix soon. The main text relies on a rule that dl-02 teaches only in a Go deeper box. dl-08 stop 4 says "The result overflowed exactly when the carry into the top column differs from the carry out of it.", and the picture's step 3 uses the same rule ("V = 1, since the carry into the top column (0) differs from the carry out (1)"). The main text of dl-02 explains overflow only by signs ("two positives give a negative, or two negatives give a positive"). The carry rule is only in "For engineers Go deeper: overflow from the carries". dl-08's top-column table shows that the rule holds, so a learner is not lost. But a learner who skipped dl-02's Go deeper meets a new rule with no reason given. Fix: add a short clause pointing back to dl-02's Go deeper, or one sentence linking it to the sign rule (adding A and B', two numbers of the same sign give a result of the other sign).

- dl-07, should fix soon. The label c1 means two different signals on one page. Stop 3 says "The first adds a and b: h = a XOR b, c1 = a AND b", and the Go deeper repeats "a AND b (c1 in the full adder) is generate". The drawing in stop 4 then labels the carry from stage 0 into stage 1 as c1 ("its carry c1 into stage 1") and names the half-adder carries g0 and t0, which the text never uses. A learner reading the two drawings one after the other could take the stage carry for the first half adder's carry.

- dl-07, nit. The two drawings face opposite ways. The central picture says "stage 0 on the right" and stop 5 says the carry "comes from the stage to its right". The stop 4 drawing puts "stage 0 on the left". The caption says so in words, so a learner is not misled, but one direction throughout would read more easily.

- dl-02, dl-07, dl-08, nit (overlap). Subtracting with an adder is taught three times at about the same depth. dl-02 stop 6 and its Go deeper ("inverts each bit of B on its way into the same adder and supplies the extra one by starting the rightmost column with a carry of 1"), dl-07 stop 6 ("NOT gates invert B, and the 1 comes in as the carry in of stage 0") and dl-08 stop 2 ("NOT gates invert B (B'), and the 1 goes in as the carry in of the bottom column"). They do not contradict each other. dl-08 marks its version as a recap ("The adder of the last lesson also subtracts") and goes on to the zero flag, so it works as a recall. dl-08 stop 2 could shorten its first two sentences to a pointer back to dl-07.

- dl-02 and dl-07, nit (overlap, acceptable). Both teach column-by-column binary addition: dl-02 stop 1 ("1 + 1 = 10, so write 0 and carry 1") and dl-07 stop 1, "One binary column". This is justified because dl-07's prerequisites are dl-01 and dl-03, not dl-02. The wording and numbers agree. No change needed.

- dl-01, nit (notation). dl-01 sets a rule: "In this course a bit pattern is written in groups of four, as in 1011 0110, and called bits; any other plain number, such as 182, is decimal." Later lessons write short patterns as plain numbers: dl-05 "Column 10 is the fourth", dl-06 "S1S0 = 10", dl-02 and dl-07 "1 + 1 = 10", dl-08 "(110 + 101 + 1 = 1100)". A label (AB =, S1S0 =) or a statement always makes the base clear, and dl-04 says it outright ("one plus one is two, written 10"), so a misreading is unlikely. Fix: widen dl-01's sentence so that short patterns named by their inputs also count as bits.

- dl-01, dl-07, nit (terms before their stop). These lessons put the picture first, so the picture uses a few terms before the stop that defines them. dl-01's picture says "An 8-bit register" and "The register below starts at 1011 0110" before stop 1 glosses register. dl-07's picture says "added by four full adders, stage 0 on the right" and "carry in 0" before stops 3 and 4 define full adder, carry in and stage. The step text carries the arithmetic, so the picture still makes sense. A short gloss in each picture would close the gap.

- dl-02, nit (term from a later lesson). The Go deeper "overflow from the carries" says "An adder does not compare signs after the fact". Adder is defined only in dl-07. The plain meaning is enough, and the sentence is in a Go deeper box.

- Terms glossed in place, not gaps. dl-08 stop 1 glosses XNOR ("An XNOR gate outputs 1 when its two inputs are the same"), which dl-03 defines only in a Go deeper box. dl-04's Go deeper glosses consensus term, which the next course defines in "Delay and glitches". dl-01's picture caption glosses unsigned ("Unsigned is a plain count from 0"). The lessons gloss nibble, word, maxterm, product of sums, implicant, generate and propagate, and lookup table where they first appear. dl-05 and dl-06 each repeat the · + ' notation in one sentence for a learner who arrives directly. dl-08 uses "borrow" in its plain school sense, after deriving C. CMOS, p-type and n-type appear only in dl-03's Go deeper, which links to "What is inside a chip?", and that lesson describes them the same way.

- dl-05, dl-02, dl-08, nit (typography). The multiplication sign varies: "2 x 2 x 2" in dl-05's warm-up, "2 × 2 × 2" in dl-03. Negation is written "A + (-B)" with a hyphen in dl-02 and "A + (−B)" with a minus sign in dl-08. dl-02's "Words in this lesson" list capitalises "Two's complement" and "Overflow", while every other list is in lower case.

- Cross-references, no finding. Every reference I checked points at the right place: "as in the last lesson" (dl-02 to dl-01); "is the next lesson" (dl-01 to dl-02); "(previous lesson)" (dl-05 to dl-04); "The adder of the last lesson" (dl-08 to dl-07); "(stop 3)" (dl-06); "columns R and S of the table in "De Morgan's two laws"" (dl-04); "column Y in the NAND-only table" (dl-03); "row 10 of the table above" (dl-06); "row 11 of the table" (dl-08). Every "Before this" line matches the catalog prerequisites, and every two-lessons-back question points two lessons back. dl-04's ""Delay and glitches", in the course after this one" (cft-05, planned) and dl-01's "a later course builds one from flip-flops" (cft-08) are plain text, not links. They claim nothing about availability and are correct as of this commit. The course page's "Previous course: Chips for everyone" is right, because Electricity for chips has no lessons built yet. No page says "not merged yet", "coming later" or anything similar about a lesson that now exists.

Difficulty ramp: steady and in order. dl-02 is a clear step up from dl-01 but teaches everything it needs. dl-03 starts a new, gentler strand. dl-04 to dl-07 rise evenly. dl-08 is the steepest, since it combines dl-02, dl-06 and dl-07 with four flags and two comparison rules. Earlier lessons prepare it, except for the overflow-by-carries rule in the first finding.

### Status of the findings

- dl-08 overflow rule and dl-07 label c1 (both should fix soon): fixed in pull request #642, merged 2026-12-08.
- The nits are recorded for a later pass; none blocks publishing.

## Accessibility run

Run by: site-engineer seat (agent), 2026-12-08, headless Chromium 151.0.7922.34 (Playwright 1.62.1), axe-core 4.14.1, against site/publish-dl at commit 9aaa51c3, served locally (python3 -m http.server --bind 127.0.0.1 8771 from the worktree's site/ folder).

Result: 1 axe violation rule (scrollable-region-focusable) on 3 of 10 pages (dl-06, dl-07, dl-08), in 6 of 40 runs (390-light, 390-dark only); script checks: 0 role="button" on a non-button, 0 of 29 <svg role="img"> without an aria-label, 0 answer parts visible before the first step in 8 predict players (3 of them show SVG aria-labels listed for manual review), and non-native click targets exist: 17 SVG <g> on dl-05, mouse and touch shortcuts with no role or tabindex whose states the native Back and Next buttons also reach; keyboard pass found no failures; axe left color-contrast undetermined ("needs review") on 636 nodes across the 10 pages at 1280 px light, so contrast on those nodes is not measured.

Method: 10 pages, each at 390x844 and 1280x800, light and dark (prefers-color-scheme; body background read back as rgb(241, 241, 236) light and rgb(14, 14, 15) dark), scripts on, 40 runs. Every <details> fold opened before axe ran, so fold content is checked; predict-mode answer parts stay hidden (no step taken), so axe does not check them. axe.run with runOnly tags wcag2a, wcag2aa, wcag21a, wcag21aa, axe.min.js injected with page.addScriptTag from the local npm install. Page errors across all runs: 0. Scripts: runaxe.js (axe and the control, label and predict checks), keyboard.js (keyboard pass), probe-scrollers.js and probe-summaries.js (context for findings), pages.js (page list), gen.js (writes this file); raw results in out/digital-logic-axe.json and out/keyboard.json (the scripts and raw results are kept outside the repository and not committed).

### axe-core results per page

**course** (/knowledge/digital-logic/)

- Violations, 390-light, 390-dark, 1280-light, 1280-dark: none.
- Needs review (axe incomplete, not violations), 390-light, 390-dark, 1280-light, 1280-dark: color-contrast, 8 nodes (background color could not be determined due to a background gradient: 7; content contains only non-text characters: 1).

**notes** (/knowledge/notes/digital-logic/)

- Violations, 390-light, 390-dark, 1280-light, 1280-dark: none.
- Needs review (axe incomplete, not violations), 390-light, 390-dark, 1280-light, 1280-dark: color-contrast, 8 nodes (background color could not be determined due to a background gradient: 7; content contains only non-text characters: 1).

**dl-01** (/knowledge/bits-binary-and-hex/)

- Violations, 390-light, 390-dark, 1280-light, 1280-dark: none.
- Needs review (axe incomplete, not violations), 390-light, 390-dark, 1280-light, 1280-dark: color-contrast, 41 nodes (background color could not be determined due to a background gradient: 14; content is too short to determine if it is actual text content: 14; background color could not be determined because element contains an image node: 12; content contains only non-text characters: 1).

**dl-02** (/knowledge/twos-complement/)

- Violations, 390-light, 390-dark, 1280-light, 1280-dark: none.
- Needs review (axe incomplete, not violations), 390-light, 390-dark, 1280-light, 1280-dark: color-contrast, 139 nodes (background color could not be determined due to a background gradient: 16; background color could not be determined because it is overlapped by another element: 67; content is too short to determine if it is actual text content: 43; background color could not be determined because element contains an image node: 12; content contains only non-text characters: 1).

**dl-03** (/knowledge/gates-and-truth-tables/)

- Violations, 390-light, 390-dark, 1280-light, 1280-dark: none.
- Needs review (axe incomplete, not violations), 390-light, 390-dark, 1280-light, 1280-dark: color-contrast, 40 nodes (background color could not be determined due to a background gradient: 14; content is too short to determine if it is actual text content: 25; content contains only non-text characters: 1).

**dl-04** (/knowledge/boolean-algebra/)

- Violations, 390-light, 390-dark, 1280-light, 1280-dark: none.
- Needs review (axe incomplete, not violations), 390-light, 390-dark, 1280-light, 1280-dark: color-contrast, 29 nodes (background color could not be determined due to a background gradient: 14; content is too short to determine if it is actual text content: 12; background color could not be determined because it is overlapped by another element: 2; content contains only non-text characters: 1).

**dl-05** (/knowledge/k-maps/)

- Violations, 390-light, 390-dark, 1280-light, 1280-dark: none.
- Needs review (axe incomplete, not violations), 390-light, 390-dark, 1280-light, 1280-dark: color-contrast, 143 nodes (background color could not be determined due to a background gradient: 14; content is too short to determine if it is actual text content: 74; background color could not be determined because it is overlapped by another element: 36; background color could not be determined because element contains an image node: 18; content contains only non-text characters: 1).

**dl-06** (/knowledge/multiplexers-and-decoders/)

- Violations, 390-light, 390-dark: scrollable-region-focusable (impact serious), 1 node, example target .kscroll (<div class="kscroll">...), axe says: Element should have focusable content; Element should be focusable.
- Violations, 1280-light, 1280-dark: none.
- The node, from probe-scrollers.js at 390 px: the div.kscroll around table#enc-table (the 4-to-2 encoder table) inside a fold under "Encoders, and the priority encoder" (stop-4); content 432 px wide in a 349 px box, tabindex not set, nothing focusable inside.
- Needs review (axe incomplete, not violations), 390-light, 390-dark: color-contrast, 96 nodes (background color could not be determined due to a background gradient: 17; background color could not be determined because element contains an image node: 14; background color could not be determined because it is overlapped by another element: 4; content is too short to determine if it is actual text content: 58; background color could not be determined because it's partially obscured by another element: 2; content contains only non-text characters: 1).
- Needs review (axe incomplete, not violations), 1280-light, 1280-dark: color-contrast, 61 nodes (background color could not be determined due to a background gradient: 17; background color could not be determined because element contains an image node: 14; background color could not be determined because it is overlapped by another element: 4; content is too short to determine if it is actual text content: 25; content contains only non-text characters: 1).

**dl-07** (/knowledge/adders/)

- Violations, 390-light, 390-dark: scrollable-region-focusable (impact serious), 1 node, example target .kchain (<div class="kchain">...), axe says: Element should have focusable content; Element should be focusable.
- Violations, 1280-light, 1280-dark: none.
- The node, from probe-scrollers.js at 390 px: div.kchain around svg#rc2 (the ripple-carry chain) under "The ripple-carry adder" (stop-4); content 576 px wide in a 349 px box, tabindex not set, nothing focusable inside.
- Needs review (axe incomplete, not violations), 390-light, 390-dark, 1280-light, 1280-dark: color-contrast, 76 nodes (background color could not be determined due to a background gradient: 16; content is too short to determine if it is actual text content: 35; background color could not be determined because element contains an image node: 15; background color could not be determined because it is overlapped by another element: 9; content contains only non-text characters: 1).

**dl-08** (/knowledge/comparators-and-alu/)

- Violations, 390-light, 390-dark: scrollable-region-focusable (impact serious), 1 node, example target .kwide (<div class="kfig kwide">...), axe says: Element should have focusable content; Element should be focusable.
- Violations, 1280-light, 1280-dark: none.
- The node, from probe-scrollers.js at 390 px: div.kfig.kwide around svg#top under "Signed: the sign, corrected by overflow" (stop-4); content 576 px wide in a 349 px box, tabindex not set, nothing focusable inside. The same probe found one more non-focusable scroller that axe did not check because it is a hidden predict answer part: the div.kscroll around table#alu-table in player #alu, 316 px of content in a 315 px box, so it scrolls by 1 px once shown.
- Needs review (axe incomplete, not violations), 390-light, 390-dark, 1280-light, 1280-dark: color-contrast, 91 nodes (background color could not be determined due to a background gradient: 17; background color could not be determined because element contains an image node: 23; content is too short to determine if it is actual text content: 48; background color could not be determined because it is overlapped by another element: 2; content contains only non-text characters: 1).

### Control and label checks per page

Checked by script in every run, before any step, with folds as loaded and again with every fold opened; the results were the same in all four size and color runs of each page. Pointer and key listeners were found by wrapping EventTarget.prototype.addEventListener before page scripts ran.

**course**

- Native controls: 2 button, 0 input, 59 a with href, 0 summary. Elements with role="button" that are not <button>: 0. onclick or onkey attributes: 0.
- Non-native elements with pointer or key listeners: div#menu.menu: click.
- <svg role="img">: 0; without a non-empty aria-label: 0.
- Predict-mode players: none on this page.

**notes**

- Native controls: 2 button, 0 input, 103 a with href, 0 summary. Elements with role="button" that are not <button>: 0. onclick or onkey attributes: 0.
- Non-native elements with pointer or key listeners: div#menu.menu: click.
- <svg role="img">: 0; without a non-empty aria-label: 0.
- Predict-mode players: none on this page.

**dl-01**

- Native controls: 21 button, 15 input, 73 a with href, 10 summary. Elements with role="button" that are not <button>: 0. onclick or onkey attributes: 0.
- Non-native elements with pointer or key listeners: div#menu.menu: click; div#read-b6.kread: keydown.
- <svg role="img">: 1; without a non-empty aria-label: 0.
- Predict-mode player div#read-b6.kread: 3 answer parts (data-kit-answer); visible before the first step: 0 with folds as loaded, 0 with folds opened.
  - Visible SVG aria-labels inside the player before the first step: none.

**dl-02**

- Native controls: 17 button, 15 input, 74 a with href, 11 summary. Elements with role="button" that are not <button>: 0. onclick or onkey attributes: 0.
- Non-native elements with pointer or key listeners: div#menu.menu: click; div#six-three.panel.kpic: keydown.
- <svg role="img">: 3; without a non-empty aria-label: 0.
- Predict-mode player div#six-three.panel.kpic: 1 answer part (data-kit-answer); visible before the first step: 0 with folds as loaded, 0 with folds opened.
  - Visible SVG aria-labels inside the player before the first step, for manual review (does any give away the answer?): "A 4-bit number wheel: the 16 patterns 0000 to 1111 round a circle, each with its unsigned value, 0 to 15, and its signed value, -8 to 7. 0110, where 6 + 3 starts, is marked. One cut marks the unsigned wrap from 1111 to 0000, the other the signed wrap from 0111 to 1000"

**dl-03**

- Native controls: 25 button, 18 input, 78 a with href, 14 summary. Elements with role="button" that are not <button>: 0. onclick or onkey attributes: 0.
- Non-native elements with pointer or key listeners: div#menu.menu: click; div#gate-switch.kswitch: keydown.
- <svg role="img">: 5; without a non-empty aria-label: 0.
- Predict-mode player div#gate-switch.kswitch: 2 answer parts (data-kit-answer); visible before the first step: 0 with folds as loaded, 0 with folds opened.
  - Visible SVG aria-labels inside the player before the first step: none.

**dl-04**

- Native controls: 16 button, 18 input, 76 a with href, 13 summary. Elements with role="button" that are not <button>: 0. onclick or onkey attributes: 0.
- Non-native elements with pointer or key listeners: div#menu.menu: click; div#dm-steps.kdm: keydown.
- Non-native elements in the tab order: div.kscroll[role=region] (deliberate scrollers with tabindex="0").
- <svg role="img">: 1; without a non-empty aria-label: 0.
- Predict-mode player div#dm-steps.kdm: 2 answer parts (data-kit-answer); visible before the first step: 0 with folds as loaded, 0 with folds opened.
  - Visible SVG aria-labels inside the player before the first step: none.

**dl-05**

- Native controls: 12 button, 15 input, 72 a with href, 10 summary. Elements with role="button" that are not <button>: 0. onclick or onkey attributes: 0.
- Non-native elements with pointer or key listeners: div#menu.menu: click; div#fold.panel.kpic: keydown; and 17 SVG <g> click targets (g.kd-tt-row, g.kd-km-cell, g.kd-km-group), none with a role or tabindex.
- <svg role="img">: 4; without a non-empty aria-label: 0.
- Predict-mode player div#fold.panel.kpic: 3 answer parts (data-kit-answer); visible before the first step: 0 with folds as loaded, 0 with folds opened.
  - Visible SVG aria-labels inside the player before the first step, for manual review (does any give away the answer?): "Truth table of F(A, B, C), rows 0 to 7: F is 1, 0, 1, 0, 1, 0, 1, 0."; "K-map of F(A, B, C): rows A = 0 and 1, columns BC in Gray order 00, 01, 11, 10. Both rows read 1, 0, 0, 1."

**dl-06**

- Native controls: 22 button, 15 input, 82 a with href, 16 summary. Elements with role="button" that are not <button>: 0. onclick or onkey attributes: 0.
- Non-native elements with pointer or key listeners: div#menu.menu: click; div#mux-steps.kpic: keydown.
- <svg role="img">: 3; without a non-empty aria-label: 0.
- Predict-mode player div#mux-steps.kpic: 2 answer parts (data-kit-answer); visible before the first step: 0 with folds as loaded, 0 with folds opened.
  - Visible SVG aria-labels inside the player before the first step: none.

**dl-07**

- Native controls: 20 button, 15 input, 76 a with href, 11 summary. Elements with role="button" that are not <button>: 0. onclick or onkey attributes: 0.
- Non-native elements with pointer or key listeners: div#menu.menu: click; div#ripple.panel.kpic: keydown.
- <svg role="img">: 7; without a non-empty aria-label: 0.
- Predict-mode player div#ripple.panel.kpic: 5 answer parts (data-kit-answer); visible before the first step: 0 with folds as loaded, 0 with folds opened.
  - Visible SVG aria-labels inside the player before the first step: none.

**dl-08**

- Native controls: 18 button, 18 input, 81 a with href, 14 summary. Elements with role="button" that are not <button>: 0. onclick or onkey attributes: 0.
- Non-native elements with pointer or key listeners: div#menu.menu: click; div#alu.panel.kpic: keydown.
- <svg role="img">: 5; without a non-empty aria-label: 0.
- Predict-mode player div#alu.panel.kpic: 5 answer parts (data-kit-answer); visible before the first step: 0 with folds as loaded, 0 with folds opened.
  - Visible SVG aria-labels inside the player before the first step, for manual review (does any give away the answer?): "A = 1000"; "B = 0111"

Notes on the listeners, read from the code and not run: div#menu.menu is the site menu panel (site.js closes the menu when a link inside it is clicked); the div and figure keydown listeners are the kit players' arrow, Home and End keys, which act when focus is inside the player. The SVG <g> click targets are mouse and touch shortcuts: in kit/v1/wave.js a .kd-cycle click calls show(k), and in kit/v1/stepper.js a data-kit-at part click calls show(Number(p.dataset.kitAt)); Back and Next call the same show(at - 1) and show(at + 1), so every state a click reaches is also reachable from the native buttons.

### Keyboard pass

- dl-01 (/knowledge/bits-binary-and-hex/), 1280 px light, folds as loaded: Tab from the top until focus wrapped, 79 tab stops, first stop a.skip-link ("Skip to content"). :focus-visible matched on every stop (0 without); stops with no outline and no box-shadow: 0; indicator seen: outline solid 2px rgb(46, 67, 245) or outline solid 3px rgb(46, 67, 245). Buttons: 21 on the page, 19 of 19 visible enabled buttons reached, 0 missed; not reachable by design: disabled "Back" (the player's Back at step 0), hidden "Menu" (the mobile menu button, hidden at 1280 px).
- dl-01 (/knowledge/bits-binary-and-hex/), 1280 px light, all folds opened: Tab from the top until focus wrapped, 93 tab stops, first stop a.skip-link ("Skip to content"). :focus-visible matched on every stop (0 without); stops with no outline and no box-shadow: 0; indicator seen: outline solid 2px rgb(46, 67, 245) or outline solid 3px rgb(46, 67, 245). Buttons: 21 on the page, 19 of 19 visible enabled buttons reached, 0 missed; not reachable by design: disabled "Back" (the player's Back at step 0), hidden "Menu" (the mobile menu button, hidden at 1280 px).
- dl-01 (/knowledge/bits-binary-and-hex/), 390 px light, folds as loaded: Tab from the top until focus wrapped, 72 tab stops, first stop a.skip-link ("Skip to content"). :focus-visible matched on every stop (0 without); stops with no outline and no box-shadow: 0; indicator seen: outline solid 2px rgb(46, 67, 245) or outline solid 3px rgb(46, 67, 245). Buttons: 21 on the page, 20 of 20 visible enabled buttons reached, 0 missed; not reachable by design: disabled "Back" (the player's Back at step 0), hidden none.
- dl-01 (/knowledge/bits-binary-and-hex/), 390 px light, all folds opened: Tab from the top until focus wrapped, 86 tab stops, first stop a.skip-link ("Skip to content"). :focus-visible matched on every stop (0 without); stops with no outline and no box-shadow: 0; indicator seen: outline solid 2px rgb(46, 67, 245) or outline solid 3px rgb(46, 67, 245). Buttons: 21 on the page, 20 of 20 visible enabled buttons reached, 0 missed; not reachable by design: disabled "Back" (the player's Back at step 0), hidden none.

Summaries not reached in the keyboard pass were all not rendered at the time: the predict-held answer folds (kit-hidden until the first step) and the quiz "Show the answer" folds (kit-reveal, hidden until a question is checked), per probe-summaries.js. Radio inputs count as one tab stop per question group. The pass did not press Next or answer the quiz, so buttons that appear only after a step or a check were not tabbed to. Not run: a screen reader, high-contrast or forced-colors mode, zoom to 200 or 400 percent, dark-mode focus colors.

## 360 px run

Run by: site-engineer seat (agent), 2026-12-08, headless Chromium 151.0.7922.34 (Playwright 1.62.1), axe-core 4.14.1, against site/publish-dl at commit 9aaa51c3, served locally (python3 -m http.server --bind 127.0.0.1 8771 from the worktree's site/ folder).

Result: 10 pages, 30 page loads (360x800: light scripts on, dark scripts on, light scripts off): 0 console errors or warnings, 0 page errors, 0 failed requests, 0 off-site requests, 0 loads with horizontal page overflow.

Method: every <details> fold opened before measuring (through the DevTools protocol, which also works with page scripts off). Overflow measured as document.documentElement.scrollWidth against clientWidth, and, because nirmaan.css sets overflow-x: clip on body, also by listing every rendered element whose box passes the viewport edge and is not inside an overflow-x auto or scroll box (like .kscroll) or another clipping box; selftest360.js checked that this finds an injected 600 px box (scrollWidth 600, one element listed) and ignores a 900 px box inside .kscroll. Failed requests are requestfailed events plus responses with status 400 or more; off-site is any request whose host is not 127.0.0.1. Script: run360.js; raw results in out/digital-logic-360.json (the scripts and raw results are kept outside the repository and not committed).

**course** (/knowledge/digital-logic/)

- light scripts on, dark scripts on, light scripts off: HTTP 200; console errors or warnings 0; page errors 0; failed requests 0; off-site requests 0; scrollWidth 360, clientWidth 360; elements past the viewport outside scrollers 0; folds opened 0 of 0; requests 7, 7, 6, all to 127.0.0.1.

**notes** (/knowledge/notes/digital-logic/)

- light scripts on, dark scripts on, light scripts off: HTTP 200; console errors or warnings 0; page errors 0; failed requests 0; off-site requests 0; scrollWidth 360, clientWidth 360; elements past the viewport outside scrollers 0; folds opened 0 of 0; requests 7, 7, 6, all to 127.0.0.1.

**dl-01** (/knowledge/bits-binary-and-hex/)

- light scripts on, dark scripts on, light scripts off: HTTP 200; console errors or warnings 0; page errors 0; failed requests 0; off-site requests 0; scrollWidth 360, clientWidth 360; elements past the viewport outside scrollers 0; folds opened 10 of 10; requests 15, 15, 10, all to 127.0.0.1.

**dl-02** (/knowledge/twos-complement/)

- light scripts on, dark scripts on, light scripts off: HTTP 200; console errors or warnings 0; page errors 0; failed requests 0; off-site requests 0; scrollWidth 360, clientWidth 360; elements past the viewport outside scrollers 0; folds opened 11 of 11; requests 15, 15, 10, all to 127.0.0.1.

**dl-03** (/knowledge/gates-and-truth-tables/)

- light scripts on, dark scripts on, light scripts off: HTTP 200; console errors or warnings 0; page errors 0; failed requests 0; off-site requests 0; scrollWidth 360, clientWidth 360; elements past the viewport outside scrollers 0; folds opened 14 of 14; requests 15, 15, 10, all to 127.0.0.1.

**dl-04** (/knowledge/boolean-algebra/)

- light scripts on, dark scripts on, light scripts off: HTTP 200; console errors or warnings 0; page errors 0; failed requests 0; off-site requests 0; scrollWidth 360, clientWidth 360; elements past the viewport outside scrollers 0; folds opened 13 of 13; requests 15, 15, 10, all to 127.0.0.1.

**dl-05** (/knowledge/k-maps/)

- light scripts on, dark scripts on, light scripts off: HTTP 200; console errors or warnings 0; page errors 0; failed requests 0; off-site requests 0; scrollWidth 360, clientWidth 360; elements past the viewport outside scrollers 0; folds opened 10 of 10; requests 15, 15, 10, all to 127.0.0.1.

**dl-06** (/knowledge/multiplexers-and-decoders/)

- light scripts on, dark scripts on, light scripts off: HTTP 200; console errors or warnings 0; page errors 0; failed requests 0; off-site requests 0; scrollWidth 360, clientWidth 360; elements past the viewport outside scrollers 0; folds opened 16 of 16; requests 17, 17, 11, all to 127.0.0.1.

**dl-07** (/knowledge/adders/)

- light scripts on, dark scripts on, light scripts off: HTTP 200; console errors or warnings 0; page errors 0; failed requests 0; off-site requests 0; scrollWidth 360, clientWidth 360; elements past the viewport outside scrollers 0; folds opened 11 of 11; requests 17, 17, 11, all to 127.0.0.1.

**dl-08** (/knowledge/comparators-and-alu/)

- light scripts on, dark scripts on, light scripts off: HTTP 200; console errors or warnings 0; page errors 0; failed requests 0; off-site requests 0; scrollWidth 360, clientWidth 360; elements past the viewport outside scrollers 0; folds opened 14 of 14; requests 15, 15, 10, all to 127.0.0.1.

Not run: real phones, text zoom, landscape, reduced motion, print.

## Accessibility re-run after the fix

2026-12-08: the scroll boxes axe flagged, dl-06 (encoder table), dl-07 (ripple-carry chain) and dl-08 (top-column figure, and the hidden ALU results box), were given tabindex="0", role="group" and a short aria-label, as the passing boxes have (commit 1e9b0986 on site/publish-dl). axe-core 4.14.1 re-run with the same script on the same 10 pages, 40 runs (390 px and 1280 px, light and dark): no violations. The color-contrast items axe left undetermined are unchanged.

After #641 and #642 merged and main was merged into the publish branch (site/publish-dl at 64cfbc24), the same axe run was repeated on every page: no violations.
