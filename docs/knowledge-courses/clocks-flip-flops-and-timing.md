# Clocks, flip-flops and timing: course records

The course definition of done (council record 2026-12-07, C25) asks for a coherence pass, an accessibility run and a 360 px run before the course is published. This file records them for Clocks, flip-flops and timing, read and run on branch site/publish-cft (publish pull request #640).

## Coherence pass
Read by: product-lead seat (agent), 2026-12-08, the course in order from branch site/publish-cft at commit 33874b1c: course page, then cft-01 to cft-09 in catalog order, with each lesson's blueprint row and the Digital logic lessons it relies on (read from site/publish-dl).
Result: passes with findings. No lesson text misleads; one publish-order condition (Digital logic live first, or in the same change) and one should-fix-soon item. Everything else is a nit.

Findings:

1. Course-wide: depends on Digital logic, which is not live on this branch. Rating: blocks publishing if this course goes live before Digital logic; otherwise none. All eight dl lessons are status planned here, and their pages are built noindex. The pages lean on them:
   - cft-01 says "Every circuit in Digital logic was combinational logic".
   - The Before this lines of cft-01, cft-05, cft-07 and cft-08 name "Gates and truth tables", "Boolean algebra and De Morgan's laws", "Adders: half, full and ripple carry", "Bits, binary and hex" and "Multiplexers, decoders and encoders" as plain text with no link.
   - The recall questions in cft-01 (From "Adders: half, full and ripple carry") and cft-02 (From "Comparators and a tiny ALU") test lessons the learner cannot open.
   - cft-05's Go deeper cites "Simplifying with K-maps".
   - The course page's previous-course card reads "Previous course Chips for everyone", and cft-01 has no Previous link.

   A learner arriving now would meet a prerequisite course that is not on the site. The text needs no edit: knowledge_nav.py links a prerequisite once it is live, and the previous-course card follows the route. The fix is the order: merge site/publish-dl first, or together with this course, then rebuild this branch's pages so the links and the Digital logic card appear.

2. cft-08, Check yourself question 6. Rating: should fix soon. The page asks: From "The clock": a register is clocked at 250 MHz. How long is it from one rising edge to the next?
   - The blueprint row's question 6 is the two-lessons-back question on cft-06: a direct wire, shortest clock-to-q 0.2 ns, hold 0.05 ns, skew 0.1 ns.
   - The blueprint's order section gives that question as the reason cft-08 sits after the timing lessons. As built, cft-08 retrieves cft-04 instead. Nothing else in its main body needs cft-04 to cft-07, so the stated reason for its place no longer holds on the page.
   - 250 MHz to 4 ns is also the third time the learner meets that item (cft-04 worked example, cft-05 warm-up).
   - Fix: restore the blueprint's hold question, which also exercises cft-08's own Go deeper "what keeps a shift register from racing", or record why it changed.
   - The same question writes "250 x 10^6"; every other lesson writes × and a superscript.

3. cft-07, stop "Hold does not limit the frequency". Rating: nit. It teaches again, at cft-06's depth, that the period is not in the hold check, and that "a slower clock never fixes a hold failure: the fix is to add delay to the fast path (or to reduce the skew)". The lesson's own warm-up has just asked the same thing. The only new idea is the last sentence, "So the maximum frequency comes from the setup side alone". The stop could shrink to that sentence and a pointer to cft-06.

4. cft-04, cft-06 and cft-07, Go deeper on skew of unknown sign. Rating: nit. Nearly the same sentence appears three times:
   - cft-04: "When the sign of the skew cannot be predicted, its effect is to make the receiving flip-flop's setup and hold times look longer".
   - cft-06: "When the sign of the skew is not known, each check takes the worse case, so the capturing flip-flop's setup and hold times both look longer".
   - cft-07: "When the sign of the skew cannot be predicted, its effect is to make the capturing flip-flop's setup and hold times look longer".

   cft-04 also says receiving where the later lessons say capturing. Keep the sentence in cft-06, point to it from cft-04 and cft-07, and use capturing throughout.

5. cft-04 against cft-07 and cft-06: how much the period must cover. Rating: nit.
   - cft-04 stop 2 says "the logic always has one whole period, whatever the duty cycle". cft-07 then corrects, as "A common mistake", the idea that "the period only has to cover the logic delay". cft-04 could say that the path has one whole period.
   - cft-04 stop 4 says "the period must be longer than" the sum, while cft-07 writes "T ≥ clock-to-q + logic delay + setup time".
   - cft-06 treats zero slack as a pass ("0.03 ns more delay brings the slack to 0", "At least 0.10 ns of buffers is needed").

   cft-04 could say at least.

6. cft-07, Go deeper "faster adders, and throughput against latency". Rating: nit. Its carry-select and carry-lookahead half repeats dl-07's Go deeper "faster adders" at the same depth, with no pointer back:
   - dl-07: "roughly halves the wait for about 50% more circuitry", generate and propagate, a tree, log N.
   - cft-07: "for about half again as much circuitry it roughly halves the adder's delay", generate and propagate, a tree, "the logarithm of the width".

   The throughput against latency half is new. Point back to dl-07 for the adders and keep that half.

7. cft-05 and cft-07, the same recall question twice. Rating: nit. cft-05 question 2 asks about paths through "2, 3 and 5 gates of 1 ns each". cft-07 question 5 asks the same with the same numbers, only for the contamination delay alone. cft-06's warm-up uses 2, 3 and 4. Retrieval is the point, but new numbers in cft-07 would make it a real check.

8. cft-09, Go deeper "merging equivalent states". Rating: nit. It ends "The course State machines in RTL writes them as code." That course exists only as a catalog list of lesson titles, with no slugs and no status. The present tense points at something a learner cannot find, and the name is not linked. Say it is a later course, or drop the sentence until the course ships.

9. cft-07, jitter. Rating: nit. Jitter is explained only in cft-04's Go deeper ("Clock jitter is a different thing: the clock's own wobble away from a perfect period"). cft-07 uses it in its main-body simplified model line, "a perfect clock with no skew or jitter". A learner who skipped the Go deeper gets the word unglossed; a few words in place would fix it. This is the only term in the course used outside the lesson that explains it without a gloss in place. "positive feedback" in cft-02's Go deeper is unglossed too, but its meaning is clear from "holds the bit".

10. cft-06, naming. Rating: nit. The second path is "path Q", next to flip-flop outputs named Q, for example "On path Q, FF3's output Q3 goes straight to D4". In a course where Q always means a flip-flop output, another letter would read more easily; cft-07 uses A, B and C. The same picture gives the clock-to-q delay as "0.10 to 0.3 ns", mixing precision.

11. cft-01, cft-02 and cft-03, the name of S = R = 1. Rating: nit.
   - cft-01: "That is why S = R = 1 is called invalid".
   - cft-02: "no forbidden input" and "The D latch: one data input, no forbidden pair".
   - cft-03: "the invalid state of the S-R latch".

   It is easy to follow, but one word throughout would be cleaner.

12. cft-09, Check yourself. Rating: nit. It lacks the line "Pick an answer and press Check. Nothing is counted or kept.", which the other eight lessons all carry.

13. Blueprint only, no page affected. Rating: nit. The table "Words defined in this course" leaves out waveform for cft-02 and binary encoding for cft-09. The lesson rows list both, and both pages define them with dfn.

What checked clean:
- Terms before definitions: no real gap.
  - Forward uses are glossed in plain words where they first appear: clock input and edge in cft-02; clock, as "a signal that switches between 0 and 1 again and again", in cft-03; setup time in cft-04, named forward to "Setup time and hold time"; hold time in cft-04's Go deeper; "a row of flip-flops" in cft-06; and pipeline register, defined as a row of flip-flops, in cft-07 before cft-08 defines register.
  - Metastability is described in cft-01's Go deeper without the word, and defined in cft-06.
  - Each dfn appears once across the course and once against Digital logic; no term is defined twice.
- Contradictions: none in numbers. Every worked example, table and quiz answer I recomputed agrees. These are the glitch timings in cft-05 (including the 3 ns inverter case), the slacks in cft-06, Tmin and fmax in cft-07 (3.1 ns to 1.8 ns, about 555.6 MHz), the counter, ripple and shift sequences in cft-08, and both detector traces in cft-09. The skew sign convention (capturing minus launching) is the same in cft-04, cft-06 and cft-08.
- Cross-references: every named lesson title matches the current title. Every "next lesson" points correctly: cft-02 to flip-flops, cft-04 to glitches, cft-05 to setup and hold. Stop numbers cited in cft-04 and cft-05 match their stops. Previous and Next links run cft-01 to cft-09 in order. No page says "coming soon", "not merged" or similar about a lesson that now exists.

Difficulty ramp overall: gentle through cft-01 to cft-03. It steps up at cft-04 (units) and most at cft-06 (two checks, skew, picoseconds), and cft-03 (longest and shortest clock-to-q), cft-04 (skew, setup preview) and cft-05 (contamination delay, "It returns in Setup time and hold time") prepare that step well. cft-07 consolidates, cft-08 is an easier breather, and cft-09 is moderate. No lesson is out of order, though cft-08's place now rests on the blueprint's reason rather than on anything its page uses (finding 2).

### Status of the findings

- Course-wide order condition: met by merging the Digital logic publish change (#639) first and rebuilding this branch on it before it merges.
- cft-08 Check yourself question 6 (should fix soon): fixed in pull request #641, merged 2026-12-08.
- The nits are recorded for a later pass; none blocks publishing.

## Accessibility run

Run by: site-engineer seat (agent), 2026-12-08, headless Chromium 151.0.7922.34 (Playwright 1.62.1), axe-core 4.14.1, against site/publish-cft at commit 33874b1c, served locally (python3 -m http.server --bind 127.0.0.1 8772 from the worktree's site/ folder).

Result: 1 axe violation rule (scrollable-region-focusable) on 1 of 11 pages (cft-04), in 2 of 44 runs (390-light, 390-dark only); script checks: 0 role="button" on a non-button, 0 of 20 <svg role="img"> without an aria-label, 0 answer parts visible before the first step in 10 predict players (7 of them show SVG aria-labels listed for manual review), and non-native click targets exist: 14 SVG <g> on cft-02, 21 SVG <g> on cft-03, 7 SVG <g> on cft-04, 12 SVG <g> on cft-05, 4 SVG <g> on cft-06, 20 SVG <g> on cft-08, 8 SVG <g> on cft-09, mouse and touch shortcuts with no role or tabindex whose states the native Back and Next buttons also reach; keyboard pass found no failures; axe left color-contrast undetermined ("needs review") on 378 nodes across the 11 pages at 1280 px light, so contrast on those nodes is not measured.

Method: 11 pages, each at 390x844 and 1280x800, light and dark (prefers-color-scheme; body background read back as rgb(241, 241, 236) light and rgb(14, 14, 15) dark), scripts on, 44 runs. Every <details> fold opened before axe ran, so fold content is checked; predict-mode answer parts stay hidden (no step taken), so axe does not check them. axe.run with runOnly tags wcag2a, wcag2aa, wcag21a, wcag21aa, axe.min.js injected with page.addScriptTag from the local npm install. Page errors across all runs: 0. Scripts: runaxe.js (axe and the control, label and predict checks), keyboard.js (keyboard pass), probe-scrollers.js and probe-summaries.js (context for findings), pages.js (page list), gen.js (writes this file); raw results in out/clocks-flip-flops-and-timing-axe.json and out/keyboard.json (the scripts and raw results are kept outside the repository and not committed).

### axe-core results per page

**course** (/knowledge/clocks-flip-flops-and-timing/)

- Violations, 390-light, 390-dark, 1280-light, 1280-dark: none.
- Needs review (axe incomplete, not violations), 390-light, 390-dark, 1280-light, 1280-dark: color-contrast, 8 nodes (background color could not be determined due to a background gradient: 7; content contains only non-text characters: 1).

**notes** (/knowledge/notes/clocks-flip-flops-and-timing/)

- Violations, 390-light, 390-dark, 1280-light, 1280-dark: none.
- Needs review (axe incomplete, not violations), 390-light, 390-dark, 1280-light, 1280-dark: color-contrast, 8 nodes (background color could not be determined due to a background gradient: 7; content contains only non-text characters: 1).

**cft-01** (/knowledge/why-circuits-need-memory/)

- Violations, 390-light, 390-dark, 1280-light, 1280-dark: none.
- Needs review (axe incomplete, not violations), 390-light, 390-dark, 1280-light, 1280-dark: color-contrast, 23 nodes (background color could not be determined due to a background gradient: 14; content is too short to determine if it is actual text content: 7; background color could not be determined because element contains an image node: 1; content contains only non-text characters: 1).

**cft-02** (/knowledge/latches/)

- Violations, 390-light, 390-dark, 1280-light, 1280-dark: none.
- Needs review (axe incomplete, not violations), 390-light, 390-dark, 1280-light, 1280-dark: color-contrast, 33 nodes (background color could not be determined due to a background gradient: 14; background color could not be determined because element contains an image node: 15; content is too short to determine if it is actual text content: 3; content contains only non-text characters: 1).

**cft-03** (/knowledge/flip-flops/)

- Violations, 390-light, 390-dark, 1280-light, 1280-dark: none.
- Needs review (axe incomplete, not violations), 390-light, 390-dark, 1280-light, 1280-dark: color-contrast, 45 nodes (background color could not be determined due to a background gradient: 14; background color could not be determined because element contains an image node: 28; content is too short to determine if it is actual text content: 2; content contains only non-text characters: 1).

**cft-04** (/knowledge/clock-signal/)

- Violations, 390-light, 390-dark: scrollable-region-focusable (impact serious), 1 node, example target .kscroll:nth-child(1) (<div class="kscroll">...), axe says: Element should have focusable content; Element should be focusable.
- Violations, 1280-light, 1280-dark: none.
- The node, from probe-scrollers.js at 390 px: the div.kscroll around svg#clk-wave under "One clock cycle, from a recorded run"; content 480 px wide in a 349 px box, tabindex not set, nothing focusable inside. The other .kscroll boxes in these lessons carry tabindex="0" and role="group" (listed below), which is why only this one fails.
- Needs review (axe incomplete, not violations), 390-light, 390-dark, 1280-light, 1280-dark: color-contrast, 26 nodes (background color could not be determined due to a background gradient: 14; background color could not be determined because element contains an image node: 9; content is too short to determine if it is actual text content: 2; content contains only non-text characters: 1).

**cft-05** (/knowledge/delay-and-glitches/)

- Violations, 390-light, 390-dark, 1280-light, 1280-dark: none.
- Needs review (axe incomplete, not violations), 390-light, 390-dark, 1280-light, 1280-dark: color-contrast, 57 nodes (background color could not be determined due to a background gradient: 15; content is too short to determine if it is actual text content: 17; background color could not be determined because element contains an image node: 21; background color could not be determined because it is overlapped by another element: 3; content contains only non-text characters: 1).

**cft-06** (/knowledge/setup-and-hold/)

- Violations, 390-light, 390-dark, 1280-light, 1280-dark: none.
- Needs review (axe incomplete, not violations), 390-light, 390-dark, 1280-light, 1280-dark: color-contrast, 48 nodes (background color could not be determined due to a background gradient: 16; background color could not be determined because element contains an image node: 31; content contains only non-text characters: 1).

**cft-07** (/knowledge/critical-path/)

- Violations, 390-light, 390-dark, 1280-light, 1280-dark: none.
- Needs review (axe incomplete, not violations), 390-light, 390-dark, 1280-light, 1280-dark: color-contrast, 16 nodes (background color could not be determined due to a background gradient: 15; content contains only non-text characters: 1).

**cft-08** (/knowledge/registers-and-counters/)

- Violations, 390-light, 390-dark, 1280-light, 1280-dark: none.
- Needs review (axe incomplete, not violations), 390-light, 390-dark, 1280-light, 1280-dark: color-contrast, 63 nodes (background color could not be determined due to a background gradient: 15; background color could not be determined because element contains an image node: 32; background color could not be determined because it is overlapped by another element: 7; content is too short to determine if it is actual text content: 8; content contains only non-text characters: 1).

**cft-09** (/knowledge/moore-and-mealy/)

- Violations, 390-light, 390-dark, 1280-light, 1280-dark: none.
- Needs review (axe incomplete, not violations), 390-light, 390-dark, 1280-light, 1280-dark: color-contrast, 51 nodes (background color could not be determined due to a background gradient: 16; content is too short to determine if it is actual text content: 13; background color could not be determined because element contains an image node: 15; background color could not be determined because it is overlapped by another element: 6; content contains only non-text characters: 1).

### Control and label checks per page

Checked by script in every run, before any step, with folds as loaded and again with every fold opened; the results were the same in all four size and color runs of each page. Pointer and key listeners were found by wrapping EventTarget.prototype.addEventListener before page scripts ran.

**course**

- Native controls: 2 button, 0 input, 60 a with href, 0 summary. Elements with role="button" that are not <button>: 0. onclick or onkey attributes: 0.
- Non-native elements with pointer or key listeners: div#menu.menu: click.
- <svg role="img">: 0; without a non-empty aria-label: 0.
- Predict-mode players: none on this page.

**notes**

- Native controls: 2 button, 0 input, 109 a with href, 0 summary. Elements with role="button" that are not <button>: 0. onclick or onkey attributes: 0.
- Non-native elements with pointer or key listeners: div#menu.menu: click.
- <svg role="img">: 0; without a non-empty aria-label: 0.
- Predict-mode players: none on this page.

**cft-01**

- Native controls: 15 button, 15 input, 74 a with href, 13 summary. Elements with role="button" that are not <button>: 0. onclick or onkey attributes: 0.
- Non-native elements with pointer or key listeners: div#menu.menu: click; div#sr-steps.kread: keydown.
- <svg role="img">: 1; without a non-empty aria-label: 0.
- Predict-mode player div#sr-steps.kread: 2 answer parts (data-kit-answer); visible before the first step: 0 with folds as loaded, 0 with folds opened.
  - Visible SVG aria-labels inside the player before the first step: none.

**cft-02**

- Native controls: 14 button, 15 input, 73 a with href, 10 summary. Elements with role="button" that are not <button>: 0. onclick or onkey attributes: 0.
- Non-native elements with pointer or key listeners: div#menu.menu: click; figure#lw-player.kfig.wave: keydown; figure.kfig.wave: keydown; and 14 SVG <g> click targets (g.kd-cycle), none with a role or tabindex.
- Non-native elements in the tab order: div.kscroll[role=group], div.kscroll.kit-hidden[role=group], div.kscroll[role=group] (deliberate scrollers with tabindex="0").
- <svg role="img">: 3; without a non-empty aria-label: 0.
- Predict-mode player figure#lw-player.kfig.wave: 3 answer parts (data-kit-answer); visible before the first step: 0 with folds as loaded, 0 with folds opened.
  - Visible SVG aria-labels inside the player before the first step: none.

**cft-03**

- Native controls: 18 button, 15 input, 76 a with href, 12 summary. Elements with role="button" that are not <button>: 0. onclick or onkey attributes: 0.
- Non-native elements with pointer or key listeners: div#menu.menu: click; figure#ffw-player.kfig: keydown; figure.kfig: keydown; div.kread: keydown; and 21 SVG <g> click targets (g.kd-cycle), none with a role or tabindex.
- Non-native elements in the tab order: div.kscroll[role=group], div.kscroll[role=group], div.kscroll[role=group], div.kscroll[role=group] (deliberate scrollers with tabindex="0").
- <svg role="img">: 2; without a non-empty aria-label: 0.
- Predict-mode player figure#ffw-player.kfig: 15 answer parts (data-kit-answer); visible before the first step: 0 with folds as loaded, 0 with folds opened.
  - Visible SVG aria-labels inside the player before the first step, for manual review (does any give away the answer?): "Waveform of the recorded run, 0 to 38 ns. CLK is 1 from 0 to 5 ns and rises at 10, 20 and 30 ns, 1 for 5 ns each time. D rises at 13 ns and falls at 24 ns. Q(latch), the Q of a latch enabled by CLK, rises at 13 ns and falls at 24 ns. Q(FF), the flip-flop's Q, is in the table below."

**cft-04**

- Native controls: 9 button, 15 input, 77 a with href, 11 summary. Elements with role="button" that are not <button>: 0. onclick or onkey attributes: 0.
- Non-native elements with pointer or key listeners: div#menu.menu: click; figure.kwave: keydown; and 7 SVG <g> click targets (g.kd-cycle), none with a role or tabindex.
- <svg role="img">: 1; without a non-empty aria-label: 0.
- Predict-mode player figure.kwave: 9 answer parts (data-kit-answer); visible before the first step: 0 with folds as loaded, 0 with folds opened.
  - Visible SVG aria-labels inside the player before the first step, for manual review (does any give away the answer?): "Waveform of the recorded run from 8 ns to 25 ns: CLK, a 10 ns clock rising at 10 ns and 20 ns; A, flip-flop A's output; Y, the output of the logic between the flip-flops; B, flip-flop B's output. The table below lists every value."

**cft-05**

- Native controls: 15 button, 18 input, 82 a with href, 14 summary. Elements with role="button" that are not <button>: 0. onclick or onkey attributes: 0.
- Non-native elements with pointer or key listeners: div#menu.menu: click; figure#dg-player.kfig.kwave: keydown; figure.kfig.kwave: keydown; and 12 SVG <g> click targets (g.kd-cycle), none with a role or tabindex.
- Non-native elements in the tab order: div.kscroll[role=group], div.kscroll[role=group], div.kscroll[role=group], div.kscroll[role=group] (deliberate scrollers with tabindex="0").
- <svg role="img">: 3; without a non-empty aria-label: 0.
- Predict-mode player figure#dg-player.kfig.kwave: 11 answer parts (data-kit-answer); visible before the first step: 0 with folds as loaded, 0 with folds opened.
  - Visible SVG aria-labels inside the player before the first step, for manual review (does any give away the answer?): "Recorded run of F = AB + A'C, B and C at 1, 1 ns per gate: A falls at 10 ns and rises at 20 ns. A' and AB change 1 ns after A, A'C 2 ns after. F's values are in the table below."

**cft-06**

- Native controls: 22 button, 18 input, 80 a with href, 13 summary. Elements with role="button" that are not <button>: 0. onclick or onkey attributes: 0.
- Non-native elements with pointer or key listeners: div#menu.menu: click; figure.kfig: keydown; div.panel.kpic: keydown; and 4 SVG <g> click targets (g.kd-cycle), none with a role or tabindex.
- Non-native elements in the tab order: div.kscroll.kwave[role=group], div.kscroll.kwave[role=group], div.kscroll.kwave2[role=group], div.kscroll[role=group] (deliberate scrollers with tabindex="0").
- <svg role="img">: 3; without a non-empty aria-label: 0.
- Predict-mode player div.panel.kpic: 2 answer parts (data-kit-answer); visible before the first step: 0 with folds as loaded, 0 with folds opened.
  - Visible SVG aria-labels inside the player before the first step, for manual review (does any give away the answer?): "Recorded run, clock period 2.0 ns, 0 to 2200 ps. CLK rises at 0 ps, falls at 1000 ps and rises at 2000 ps; CLK4 does the same 150 ps later. D2 rises at 2100 ps and D4 at 100 ps. The check, drawn from the stored numbers; not simulated behaviour. Shaded windows: setup, FF2 from 1800 ps to 2000 ps; hold, FF4 from 150 ps to 200 ps. Marked times: latest data, D2 at 2100 ps; earliest data, D4 at 100 ps."

**cft-07**

- Native controls: 18 button, 15 input, 79 a with href, 11 summary. Elements with role="button" that are not <button>: 0. onclick or onkey attributes: 0.
- Non-native elements with pointer or key listeners: div#menu.menu: click; div#cp-paths.panel.kpic: keydown; div#cp-try.panel.kpic: keydown.
- <svg role="img">: 0; without a non-empty aria-label: 0.
- Predict-mode player div#cp-paths.panel.kpic: 9 answer parts (data-kit-answer); visible before the first step: 0 with folds as loaded, 0 with folds opened.
  - Visible SVG aria-labels inside the player before the first step: none.

**cft-08**

- Native controls: 16 button, 18 input, 76 a with href, 13 summary. Elements with role="button" that are not <button>: 0. onclick or onkey attributes: 0.
- Non-native elements with pointer or key listeners: div#menu.menu: click; figure#srw-player.kfig: keydown; figure.kfig: keydown; and 20 SVG <g> click targets (g.kd-cycle), none with a role or tabindex.
- Non-native elements in the tab order: div.kscroll[role=group], div.kscroll[role=group], div.kscroll[role=group], div.kscroll[role=group] (deliberate scrollers with tabindex="0").
- <svg role="img">: 3; without a non-empty aria-label: 0.
- Predict-mode player figure#srw-player.kfig: 61 answer parts (data-kit-answer); visible before the first step: 0 with folds as loaded, 0 with folds opened.
  - Visible SVG aria-labels inside the player before the first step, for manual review (does any give away the answer?): "Waveform of the recorded run, 0 to 48 ns. CLK rises at 10, 20, 30 and 40 ns; IN is 1, 0, 1, 0 at those edges. The stages Q0 to Q3 are in the table below."

**cft-09**

- Native controls: 12 button, 18 input, 80 a with href, 14 summary. Elements with role="button" that are not <button>: 0. onclick or onkey attributes: 0.
- Non-native elements with pointer or key listeners: div#menu.menu: click; figure.kfig.ktry: keydown; figure#mm-wave-player.kfig: keydown; and 8 SVG <g> click targets (g.kd-cycle), none with a role or tabindex.
- Non-native elements in the tab order: div.kscroll[role=group], div.kscroll[role=group] (deliberate scrollers with tabindex="0").
- <svg role="img">: 4; without a non-empty aria-label: 0.
- Predict-mode player figure#mm-wave-player.kfig: 41 answer parts (data-kit-answer); visible before the first step: 0 with folds as loaded, 0 with folds opened.
  - Visible SVG aria-labels inside the player before the first step, for manual review (does any give away the answer?): "Waveform of the recorded run, 0 to 80 ns, one column per clock cycle (cycles 0 to 7, each starting at a rising edge, 10 ns apart). Input x: 0, 1, 1, 1, 0, 1, 1, 0. The states and outputs are in the table below."
- Predict-mode player figure.kfig.ktry: 1 answer part (data-kit-answer); visible before the first step: 0 with folds as loaded, 0 with folds opened.
  - Visible SVG aria-labels inside the player before the first step, for manual review (does any give away the answer?): "The Mealy detector again: from S0, 0/0 to S0, 1/0 to S1; from S1, 0/0 to S0, 1/1 to S1."

Notes on the listeners, read from the code and not run: div#menu.menu is the site menu panel (site.js closes the menu when a link inside it is clicked); the div and figure keydown listeners are the kit players' arrow, Home and End keys, which act when focus is inside the player. The SVG <g> click targets are mouse and touch shortcuts: in kit/v1/wave.js a .kd-cycle click calls show(k), and in kit/v1/stepper.js a data-kit-at part click calls show(Number(p.dataset.kitAt)); Back and Next call the same show(at - 1) and show(at + 1), so every state a click reaches is also reachable from the native buttons.

### Keyboard pass

- cft-01 (/knowledge/why-circuits-need-memory/), 1280 px light, folds as loaded: Tab from the top until focus wrapped, 74 tab stops, first stop a.skip-link ("Skip to content"). :focus-visible matched on every stop (0 without); stops with no outline and no box-shadow: 0; indicator seen: outline solid 2px rgb(46, 67, 245) or outline solid 3px rgb(46, 67, 245). Buttons: 15 on the page, 13 of 13 visible enabled buttons reached, 0 missed; not reachable by design: disabled "Back" (the player's Back at step 0), hidden "Menu" (the mobile menu button, hidden at 1280 px).
- cft-01 (/knowledge/why-circuits-need-memory/), 1280 px light, all folds opened: Tab from the top until focus wrapped, 90 tab stops, first stop a.skip-link ("Skip to content"). :focus-visible matched on every stop (0 without); stops with no outline and no box-shadow: 0; indicator seen: outline solid 2px rgb(46, 67, 245) or outline solid 3px rgb(46, 67, 245). Buttons: 15 on the page, 13 of 13 visible enabled buttons reached, 0 missed; not reachable by design: disabled "Back" (the player's Back at step 0), hidden "Menu" (the mobile menu button, hidden at 1280 px).
- cft-01 (/knowledge/why-circuits-need-memory/), 390 px light, folds as loaded: Tab from the top until focus wrapped, 67 tab stops, first stop a.skip-link ("Skip to content"). :focus-visible matched on every stop (0 without); stops with no outline and no box-shadow: 0; indicator seen: outline solid 2px rgb(46, 67, 245) or outline solid 3px rgb(46, 67, 245). Buttons: 15 on the page, 14 of 14 visible enabled buttons reached, 0 missed; not reachable by design: disabled "Back" (the player's Back at step 0), hidden none.
- cft-01 (/knowledge/why-circuits-need-memory/), 390 px light, all folds opened: Tab from the top until focus wrapped, 83 tab stops, first stop a.skip-link ("Skip to content"). :focus-visible matched on every stop (0 without); stops with no outline and no box-shadow: 0; indicator seen: outline solid 2px rgb(46, 67, 245) or outline solid 3px rgb(46, 67, 245). Buttons: 15 on the page, 14 of 14 visible enabled buttons reached, 0 missed; not reachable by design: disabled "Back" (the player's Back at step 0), hidden none.

Summaries not reached in the keyboard pass were all not rendered at the time: the predict-held answer folds (kit-hidden until the first step) and the quiz "Show the answer" folds (kit-reveal, hidden until a question is checked), per probe-summaries.js. Radio inputs count as one tab stop per question group. The pass did not press Next or answer the quiz, so buttons that appear only after a step or a check were not tabbed to. Not run: a screen reader, high-contrast or forced-colors mode, zoom to 200 or 400 percent, dark-mode focus colors.

## 360 px run

Run by: site-engineer seat (agent), 2026-12-08, headless Chromium 151.0.7922.34 (Playwright 1.62.1), axe-core 4.14.1, against site/publish-cft at commit 33874b1c, served locally (python3 -m http.server --bind 127.0.0.1 8772 from the worktree's site/ folder).

Result: 11 pages, 33 page loads (360x800: light scripts on, dark scripts on, light scripts off): 0 console errors or warnings, 0 page errors, 0 failed requests, 0 off-site requests, 0 loads with horizontal page overflow.

Method: every <details> fold opened before measuring (through the DevTools protocol, which also works with page scripts off). Overflow measured as document.documentElement.scrollWidth against clientWidth, and, because nirmaan.css sets overflow-x: clip on body, also by listing every rendered element whose box passes the viewport edge and is not inside an overflow-x auto or scroll box (like .kscroll) or another clipping box; selftest360.js checked that this finds an injected 600 px box (scrollWidth 600, one element listed) and ignores a 900 px box inside .kscroll. Failed requests are requestfailed events plus responses with status 400 or more; off-site is any request whose host is not 127.0.0.1. Script: run360.js; raw results in out/clocks-flip-flops-and-timing-360.json (the scripts and raw results are kept outside the repository and not committed).

**course** (/knowledge/clocks-flip-flops-and-timing/)

- light scripts on, dark scripts on, light scripts off: HTTP 200; console errors or warnings 0; page errors 0; failed requests 0; off-site requests 0; scrollWidth 360, clientWidth 360; elements past the viewport outside scrollers 0; folds opened 0 of 0; requests 7, 7, 6, all to 127.0.0.1.

**notes** (/knowledge/notes/clocks-flip-flops-and-timing/)

- light scripts on, dark scripts on, light scripts off: HTTP 200; console errors or warnings 0; page errors 0; failed requests 0; off-site requests 0; scrollWidth 360, clientWidth 360; elements past the viewport outside scrollers 0; folds opened 0 of 0; requests 7, 7, 6, all to 127.0.0.1.

**cft-01** (/knowledge/why-circuits-need-memory/)

- light scripts on, dark scripts on, light scripts off: HTTP 200; console errors or warnings 0; page errors 0; failed requests 0; off-site requests 0; scrollWidth 360, clientWidth 360; elements past the viewport outside scrollers 0; folds opened 13 of 13; requests 15, 15, 10, all to 127.0.0.1.

**cft-02** (/knowledge/latches/)

- light scripts on, dark scripts on, light scripts off: HTTP 200; console errors or warnings 0; page errors 0; failed requests 0; off-site requests 0; scrollWidth 360, clientWidth 360; elements past the viewport outside scrollers 0; folds opened 10 of 10; requests 16, 16, 11, all to 127.0.0.1.

**cft-03** (/knowledge/flip-flops/)

- light scripts on, dark scripts on, light scripts off: HTTP 200; console errors or warnings 0; page errors 0; failed requests 0; off-site requests 0; scrollWidth 360, clientWidth 360; elements past the viewport outside scrollers 0; folds opened 12 of 12; requests 15, 15, 10, all to 127.0.0.1.

**cft-04** (/knowledge/clock-signal/)

- light scripts on, dark scripts on, light scripts off: HTTP 200; console errors or warnings 0; page errors 0; failed requests 0; off-site requests 0; scrollWidth 360, clientWidth 360; elements past the viewport outside scrollers 0; folds opened 11 of 11; requests 14, 14, 10, all to 127.0.0.1.

**cft-05** (/knowledge/delay-and-glitches/)

- light scripts on, dark scripts on, light scripts off: HTTP 200; console errors or warnings 0; page errors 0; failed requests 0; off-site requests 0; scrollWidth 360, clientWidth 360; elements past the viewport outside scrollers 0; folds opened 14 of 14; requests 16, 16, 11, all to 127.0.0.1.

**cft-06** (/knowledge/setup-and-hold/)

- light scripts on, dark scripts on, light scripts off: HTTP 200; console errors or warnings 0; page errors 0; failed requests 0; off-site requests 0; scrollWidth 360, clientWidth 360; elements past the viewport outside scrollers 0; folds opened 13 of 13; requests 15, 15, 10, all to 127.0.0.1.

**cft-07** (/knowledge/critical-path/)

- light scripts on, dark scripts on, light scripts off: HTTP 200; console errors or warnings 0; page errors 0; failed requests 0; off-site requests 0; scrollWidth 360, clientWidth 360; elements past the viewport outside scrollers 0; folds opened 11 of 11; requests 13, 13, 9, all to 127.0.0.1.

**cft-08** (/knowledge/registers-and-counters/)

- light scripts on, dark scripts on, light scripts off: HTTP 200; console errors or warnings 0; page errors 0; failed requests 0; off-site requests 0; scrollWidth 360, clientWidth 360; elements past the viewport outside scrollers 0; folds opened 13 of 13; requests 16, 16, 11, all to 127.0.0.1.

**cft-09** (/knowledge/moore-and-mealy/)

- light scripts on, dark scripts on, light scripts off: HTTP 200; console errors or warnings 0; page errors 0; failed requests 0; off-site requests 0; scrollWidth 360, clientWidth 360; elements past the viewport outside scrollers 0; folds opened 14 of 14; requests 16, 16, 11, all to 127.0.0.1.

Not run: real phones, text zoom, landscape, reduced motion, print.

## Accessibility re-run after the fix

2026-12-08: the scroll boxes axe flagged, cft-04 (the box around the clock run), were given tabindex="0", role="group" and a short aria-label, as the passing boxes have (commit 4b21d84f on site/publish-cft). axe-core 4.14.1 re-run with the same script on the same 11 pages, 44 runs (390 px and 1280 px, light and dark): no violations. The color-contrast items axe left undetermined are unchanged.

After #641 and #642 merged and main was merged into the publish branch (site/publish-dl at 64cfbc24), the same axe run was repeated on every page: no violations.
