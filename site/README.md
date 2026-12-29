# ip.nirmaan.online

The IP Nirmaan landing page, built from `docs/LANDING_PAGE_BRIEF.md`, and the
knowledge section at `/knowledge/`.

Three files, self-hosted fonts and icons; no build step, no dependencies, no tracking, and no third-party requests:

| File | Role |
|---|---|
| `index.html` | All content. Every number and every line of the plan is in the HTML, so the page is complete without JavaScript. |
| `stats.json` | The numbers on the stat tiles, generated at release by `scripts/status.py --release`. |
| `nirmaan.css`, `site.js`, `hero.js` | **nirmaan.online's own files, copied unchanged** (`nirmaansoftware/Nirmaan`: `styles.css`, `site.js`, `hero.js`). They give this site the same tokens, type, nav, phone menu, theme toggle, buttons, section heads, cards, hero and falling-blocks N, scroll scene engine, closing band, footer and phone dock, so the two sites cannot drift. Change them there first, then copy them here. |

**Vendored source commit:** `nirmaansoftware/Nirmaan` `4f6deb0fe7aa0feab69a3733fe54de559a15ae82` (`website/src/static/`). `tests/test_landing_site.py` pins each copy's SHA-256 to that commit, so a change of even one byte fails CI. To sync: change Nirmaan first, copy the three files unchanged from the new commit, then update this line and the pins together.
| `styles.css` | Only IP Nirmaan's own components: the plan terminal, the assurance ladder, the machine inside the scene, the organization numbers, the constitution articles, the VeriTriage graph and the status columns. It uses nirmaan.css's tokens and type, never its own. |
| `motion.js` | Plays those components (terminal, ladder, counters, graph). It only animates toward what the HTML already says. |
| `assets/fonts/`, `assets/motion/` | The self-hosted fonts (with their OFL licenses) and the page-transition masks, at the same paths as on nirmaan.online. |
| `knowledge/index.html` | The knowledge overview: the topic tab bar (`.ktabs`, in `styles.css`) and one `product-card` per topic hub, on the same shell as `404.html` (nirmaan.online's nav, menu, page head, footer and dock). |
| `knowledge/<hub>/index.html` | One page per topic tab (Making chips, Chip IP, ...): the same shell and tab bar, one `product-card` per explainer. |
| `knowledge/<course>/index.html` | One page per published course, written whole by `scripts/knowledge_nav.py`: outcomes and every lesson with its time and level (a lesson not yet live shows "Coming soon", not linked). |
| `knowledge/<slug>/` | One illustrated explainer each: `index.html` plus its script, on the same shell as the overview (nirmaan.online's nav, menu and footer, copied in by `scripts/knowledge_nav.py`) and the site's fonts and colours. Each page keeps its pictures' own inline `<style>`. |
| `knowledge/explainer.css` | What sits inside an explainer's `<main>`, in the site's `pages` layer: the pictures' colour names mapped onto nirmaan.css tokens, the content base (headings, hero, panels, buttons, asides, quiz), the Go deeper, Who makes it and sources components, the jump list and pager band, and the parts of a lesson built from the template. IP-only; never a copy of a nirmaan.css component. |

## Knowledge section

Illustrated explainers on how chips are made, designed and sold. The main line
is written for a curious kid; a closed "Go deeper" layer per section holds the
chemistry, the exact terms and the companies, for grown-ups and engineers.
Every page meets this site's rules: fonts self-hosted, no third-party
requests, and no inline script except the theme bootstrap every page shares
(so the CSP needs no new hash).

Tracks, courses and lessons (council record 2026-12-07): the tabs are "Start" (the overview)
and five tracks (the hubs); the twelve explainers are the course "Chips for everyone"; a published course has a page at
`/knowledge/<course>/`.

`scripts/knowledge_catalog/` is the source of truth: `tracks.toml` places the courses (in suggested-route
order) and each `<course>.toml` lists every planned lesson. `python3 scripts/knowledge_nav.py` writes all
navigation, the cards, the course pages and `sitemap.xml` from it (`--check` fails when out of step).
A lesson pull request adds only `knowledge/<slug>/`, `docs/knowledge-factcheck/<slug>.md` and
`knowledge-src/<slug>/` (`knowledge_nav.py guard` checks the paths); until the lesson is published the
page is an unlinked, `noindex` draft. Each lesson is published on its own when it passes its checks (the
founder's decision of 2026-12-07, an addendum to `council/records/2026-12-07-knowledge-courses.md`, in place
of gate G5 publishing a whole course): a pull request sets that lesson's catalog row to `status = "live"`.
A course is published, with its page, its track card, its notes and its sitemap entries, as soon as one of
its lessons is live; its page lists every lesson in order, the ones not yet live as plain "Coming soon"
text. The pager, the sitemap and the structured data name live lessons only.

A new lesson starts from the template: `python3 scripts/knowledge_nav.py new <course> <slug>` (a `planned`
lesson of that course) writes `knowledge/<slug>/index.html` from `scripts/knowledge_templates/lesson.html`,
its fact-check file and its `knowledge-src/<slug>/README.md`, then runs the generator, which also writes
the lesson's kit tags (from the catalog's `kit`), its "Before this" line and its "Words in this lesson"
list. Every `{{fill: ...}}` and `<!-- example: ... -->` is replaced or deleted before the lesson merges;
`tests/test_knowledge_lesson_anatomy.py` checks the council's lesson order (C8) and the budgets (C9): 45,000
bytes of the page's own HTML and script, which is everything in its folder but the site shell the generator
copies into every page alike (header, menu, tabs, footer; `knowledge_nav.own_bytes`). It also checks that
every drawing `knowledge-src/<slug>/run.toml` lists is in the page byte for byte. A lesson may carry one
small inline `<style>` for layout only, in the template's slot: no animation, transition or `@keyframes`
and no colour but the site's tokens (the test checks both); it counts in the 45,000 bytes. The fact-check
file's "Check pass" stays "pending" until an agent that did not build the lesson does it.

Before the lesson's commit: `git add` its files first, then run `python3 scripts/check_dashes.py` (it reads
tracked files only, so it does not see a new file before `git add`), `python3 scripts/knowledge_nav.py
--check` and the knowledge tests.

Facts on these pages follow the knowledge evidence rules: every number has a
free source read on the date shown in the page's "Sources and dates" list;
company names are plain text, alphabetical, with no ranking words; market
shares appear only as a named firm's dated estimate, with a link; no prices or
currency amounts. Each page's claims and sources are listed in
`docs/knowledge-factcheck/`.

The tests check the catalog, one numbering per screen, drafts, the sitemap, the explainer
contract (sources, dates), the 45 KB page budget, and that no ranking or hype words appear.

## Preview

```
python3 -m http.server 8765 --directory site
```

Then open http://localhost:8765/. To see the still version, turn on
"Reduce motion" in the OS accessibility settings.

## Motion

Motion shows structure, plays once, and is off under `prefers-reduced-motion`.
The page sets `html.motion` only when JavaScript runs and there is no reduced-motion
preference, and every animated rule is scoped to it (a test checks this).

| Piece | What moves | Why |
|---|---|---|
| Hero | The Nirmaan N assembles from falling blocks, bottom row first, and the grid lights under the pointer (or ripples from a tap). The headline rises line by line; the command is typed, then the plan (already on screen in dim grey) lights up line by line and each GATE stamps in | It is the product's real output, arriving the way it does in a terminal |
| Assurance ladder | A token climbs planned, executed, verified, approved; each rung latches as it arrives; then a self-approval is refused | "Planned is not done" and "an AI cannot approve its own work", shown rather than told |
| How it works | A pinned scene scrubbed by scroll: the requirement arrives, splits into features and a written assumption, seven tasks route to their owners, each moves planned, executed, verified (gates: awaits human, approved), every change drops a block into the audit trail, and the deliverable closes it. Phones show only the step being told and zoom the scene to fit | The whole product in one story, at the reader's pace. Written in its finished state, so without motion it is one complete diagram |
| Organization | Stats count up to their real values; the org chart's root lands, the trunk draws, divisions drop in | Built from the top down, like the org itself |
| VeriTriage | Inputs appear, edges draw, evidence nodes land, the top cause fills | Evidence first, conclusion last. Captioned as an illustration |

The terminal and the ladder have a Replay button.

### Knowledge kit

Shared lesson scripts in `knowledge/kit/v1/`, served with an immutable cache
header, so a changed file gets a new version folder, never an edit in place. A
page loads `core.js` first, then only the components it uses, all `defer`, and
opts in with `data-kit="<name>"`. A component with styles of its own has a
`<name>.css` beside its script, linked after `kit.css` only by pages that use
it. The kit reads every word from the page and only moves between states the
HTML already holds; with scripts off the page is complete. No fetch, no
storage, no randomness, no timers that repeat (`tests/test_knowledge_kit.py`).

| File | What it does | Ceiling (bytes) |
|---|---|---|
| `v1/core.js` | `NKit`: motion gate, aria-live readout, arrow keys, play once in view with Replay (`data-kit="play"`), predict mode's held answers (`NKit.hold`), Go deeper opened for printing | 3,000 |
| `v1/stepper.js` | `data-kit="stepper"`: Back, Next, arrow keys, Home, End or a tap walk the items of `[data-kit-steps]`; `[data-kit-at=k]` parts get `is-on`, the readout copies item k; with `data-kit-predict`, `[data-kit-answer]` parts wait for the first step | 3,000 |
| `v1/quiz.js` | `data-kit="quiz"`: Check yourself, one `fieldset` per question; Check shows the page's own words for the chosen option; unlimited retries, nothing kept | 3,000 |
| `v1/gates.js` | `data-kit="gates"`: gates and truth table player; native toggle buttons `[data-kit-input]` (`aria-pressed`) pick the stored row `tr[data-in]` of a table drawn by `knowledge_draw.py`, which gets `is-on` and `aria-current`; the picture's `[data-kit-in]` and `[data-kit-out]` slots show its bits, the readout its `data-say`; a circuit's row fills each `[data-kit-net]` slot from its `data-nets` and marks `[data-kit-wire]` wires at 1 `is-on`; rows with `data-from` are the states of a circuit with a loop, and a press moves only to a row whose `data-from` names the row shown; nothing evaluated | 3,000 |
| `v1/kit.css` | Styles for the above, and base styles for drawings (`.kd`) and their tables (`.kd-table`); motion under `.motion`, transform and opacity only | 3,000 |
| `v1/gates.css` | Styles for `gates.js`: the drawing in the text colour, the row in use and a circuit's wires at 1 marked; a page using the gates player links it | 3,000 |
| `v1/bits.js` | `data-kit="bits"`: bit register; native toggle buttons `[data-kit-bit]` (`aria-pressed`, top bit first) pick the stored row of a `knowledge_draw.py bit-states` table (its `th scope=row` holds the pattern), which gets `is-on` and `aria-current`; the picture's `[data-kit-v]` slots show the pattern, `[data-kit-read]` and the readout the row's unsigned, signed and hex readings; nothing converted | 3,000 |
| `v1/bits.css` | Styles for `bits.js`: the drawing in the text colour, the row in use marked; a page using the bit register links it | 3,000 |
| `v1/wave.js` | `data-kit="wave"`: a cursor over a waveform drawn by `knowledge_draw.py wave`; Previous, Next, arrow keys, Home, End or a tap move it across the stored time points (`g.kd-cycle`); that point and its `tr[data-cycle]` row get `is-on`, the readout fills `data-kit-say` (`{t}` time, `{v}` values); with `data-kit-predict`, `[data-kit-answer]` parts wait for the first move | 3,000 |
| `v1/wave.css` | Styles for `wave.js` and the `kd-wave` drawing; a page using the cursor links it after `kit.css`; the cursor glides only under `.motion` | 3,000 |
| `v1/fsm.js` | `data-kit="fsm"`: a state machine player over a diagram and table drawn by `knowledge_draw.py fsm`; Back, Next, arrow keys, Home or End show one stored clock (`tr[data-step]`); its row, state (`g.kd-state`) and taken transition (`g.kd-arc`) get `is-on`, the readout fills `data-kit-say` (`{k}` clock, `{s}` state, `{i}` input, `{o}` output, `{n}` next state); with `data-kit-predict`, `[data-kit-answer]` parts wait for the first step | 3,000 |
| `v1/fsm.css` | Styles for `fsm.js` and the `kd-fsm` drawing; a page using the player links it after `kit.css`; no motion | 3,000 |

The kit's JS and CSS together stay within 30,000 bytes, and one page loads at
most 12,000 of them (council record 2026-12-07, C9). The served files carry no
comments, because every learner downloads them; how they work is written here.

How the kit works:

- `NKit.say` writes into an `aria-live` readout. It empties the readout first,
  so a repeated sentence is announced again, and a newer or empty call cancels
  a write still waiting.
- `NKit.keys` maps the arrow keys, Home and End inside an element to a step
  back, a step forward or a jump to either end.
- `NKit.once` runs a function the first time an element comes into view, and
  only with `html.motion` on; `NKit.play` restarts a picture's animation (rules
  under `.motion ... .is-playing`). `data-kit="play"` plays once in view, and a
  `[data-kit-replay]` button inside plays it again.
- `NKit.wire` calls a component once for each element that names it, after the
  page has parsed. Before printing, every Go deeper is opened, then put back.
- `NKit.hold(el)` is predict mode for a player (below): when `el` has
  `data-kit-predict` it hides the player's answers and returns the function
  that shows them for good; otherwise it hides nothing.
- The stepper's steps are the items of the list marked `data-kit-steps`. Every
  `[data-kit-at="k"]` gets `is-on` at step k and `is-past` before it, the
  stepper gets `data-kit-step="k"`, and the readout copies item k after the
  optional `data-kit-count` line ("Stop {k} of {n}."). Before the first press
  nothing is chosen and the picture is whole. When a button turns off at either
  end, focus moves to the other button.
- Predict mode, for the lesson's "predict, then press Next" moment (council
  record 2026-12-07, C8), works the same on the three players that step
  through stored states: the stepper, the waveform cursor and the state
  machine player. Add `data-kit-predict` to the player's root (the element
  with `data-kit="stepper"`, `"wave"` or `"fsm"`) and `data-kit-answer` to
  each part that gives the answer away. Answers inside the player take the
  bare attribute; an answer elsewhere on the page names the player's `id`
  (`data-kit-answer="<id>"`). Once the player is set up (the last thing its
  script does, through `NKit.hold`), the class `kit-hidden`
  (`visibility: hidden`, so nothing moves) goes on every answer; the first
  step removes it for good, whatever made it (Next, a tapped part or time
  point, a key), and stepping back never hides it again. The HTML never hides
  an answer: no `hidden` attribute, no hiding style and no `kit-hidden`
  class, so with scripts off, before the script runs, or if it fails, the
  picture is complete; printing shows the answers too. Nothing animates when
  the answers appear, so reduced motion changes nothing. An answer may be the
  steps list, a drawn table or part of a drawing, never Next, Back or the
  readout. Mark only the part that answers the question; hidden answers keep
  their space. Drawings are pasted byte for byte, so a page does not edit one
  to mark a part: the drawer marks it (`knowledge-src/README.md`, "Marking
  the answer of a predict moment"). `wave --answer NAME` marks one signal's
  row in the SVG (`g.kd-sig`) and its column cells in the table, so the
  inputs stay in view while the reader predicts the output;
  `bits --answer read` and `bit-states --answer read` mark only the reading,
  never the bits; `--answer-for ID` gives the mark for an answer outside
  player `ID`. `kit-hidden` works the same on an SVG group (its children
  inherit `visibility`) and on a table cell (the column keeps its width), so
  `core.js` needs nothing more. To hide a whole drawing, wrap it:
  `<div data-kit-answer>`. The readout's first words pose the question. Tests:
  `answer_problems` and `predict_problems` in `tests/test_knowledge_kit.py`,
  used by `stepper_problems` there and by `wave_problems` and `fsm_problems`
  in `tests/test_knowledge_kit_wave.py` and `_fsm.py`, which also run the
  scripts under node (`tests/kit_dom.py`).
- A lesson's central picture is exactly one of these players, and its first
  readout asks the reader to predict, then press Next
  (`tests/test_knowledge_lesson_anatomy.py`). A waveform cursor or state
  machine player there is always in predict mode, since its table shows every
  answer from the start; for a stepper, predict mode stays optional. The
  lesson's catalog kit holds `quiz` and at least one of `stepper`, `wave` and
  `fsm`.
- Drawings from `scripts/knowledge_draw.py` carry classes and no colours.
  `kit.css` gives every `svg.kd` lines and text in the text colour with no fill
  (both themes), a light fill for unknown (X) values, filled arrowheads and
  dots, no outline on row and step backgrounds, and gives `table.kd-table`
  rules, padding and a mono face on the site's tokens. These rules sit inside
  `:where()`, at zero specificity, so a component's CSS (`gates.css`,
  `bits.css`, `wave.css`, `fsm.css`) or a lesson's own style always wins
  where it sets the same property, whatever the order of the links. Sizing
  stays with the lesson: an SVG with only a `viewBox` fills its container's
  width.
- In a quiz, each `fieldset` is one question: the learner picks a radio, then
  presses Check, and the feedback copies the explanation the page wrote for
  that option (`[data-kit-for="<value>"]` inside the question's
  `details.kit-reveal`, the scripts-off fallback, which `kit.css` hides once
  the quiz is wired). Retries are unlimited; nothing is counted or kept.
- The bit register (`bits.js`, `bits.css`) reads a table drawn by
  `knowledge_draw.py bit-states`, one row per pattern, its `th scope=row`
  holding the bits. Each native toggle button `[data-kit-bit]` is one bit, top
  bit first, its state in `aria-pressed`. A press flips it and looks up the row
  whose header holds the pressed pattern: that row gets `is-on` and
  `aria-current`, every `[data-kit-v="i"]` slot shows bit i, every
  `[data-kit-read]` shows the row's readings named by the column headers
  ("unsigned 5, signed 5, hex 0x5"), the register gets `data-kit-bits`, and
  the readout says the pattern and the readings. When wired it marks the row
  of the pattern the picture already shows, without a word. Nothing is
  converted in the page.
- The waveform cursor (`wave.js`, `wave.css`) reads a picture and table drawn
  by `knowledge_draw.py wave`: one `g.kd-cycle` per time point (`data-x0`,
  `data-time`, `data-values` as `a=0;b=1`) and one `tr[data-cycle]` per point.
  Previous and Next (`data-kit-back`, `data-kit-next`), the arrow keys, Home,
  End or a tap on a point move the `.kd-cursor` to that point's `data-x0`; the
  point and its row get `is-on` and `aria-current="time"`, and the readout
  fills the page's `data-kit-say` (`{t}` the time, `{v}` the values, comma
  separated). Before the first press nothing is chosen and the cursor is
  hidden; `wave.css` shows it once the player has `data-kit-step`, and the
  cursor glides only under `.motion`, never under reduced motion. Focus moves
  to the other button when one turns off at either end, as in the stepper.
- The state machine player (`fsm.js`, `fsm.css`) reads a diagram and table
  drawn by `knowledge_draw.py fsm`: `g.kd-state[data-state]` per state,
  `g.kd-arc[data-t]` per transition and one `tr[data-step]` per clock with
  `data-clock`, `data-state`, `data-in`, `data-out`, `data-t` and `data-next`,
  all worked out at build time. Back and Next, the arrow keys, Home and End
  show one stored clock: its row, its state and the transition it takes get
  `is-on` and `aria-current="step"`, and the readout fills the page's
  `data-kit-say` (`{k}` clock, `{s}` state, `{i}` input, `{o}` output, `{n}`
  next state). Before the first press nothing is chosen. `fsm.css` gives the
  diagram's text a halo in the page colour so labels read over lines, marks
  the clock shown in blue, and moves nothing.

## Rules (enforced by `tests/test_landing_site.py`)

- Stat tiles match `stats.json` (see below).
- Constitution cards match `CONSTITUTION`, same IDs in the same order.
- No em or en dashes, no hype words, no claims the project cannot back.

## Numbers (`stats.json`)

Every stat tile's number comes from `stats.json`, a release snapshot that
`scripts/status.py --release` generates from the code (M43, `docs/STATUS_DOCS.md`).
The same command writes each number into its tile (`data-stat` names the key), so
the page needs no JavaScript or fetch to show them. The tests check the page
against `stats.json` only, never against the organization, so adding a workflow,
a skill, or a tool never forces a site edit; the page catches up at the next
release. The test count is every test pytest collects, CI-only ones included.

## Launch list

Nirmaan runs every website through its launch list
([`docs/engineering/list.md`](https://github.com/nirmaansoftware/Nirmaan/blob/main/docs/engineering/list.md)
in `nirmaansoftware/Nirmaan`). Full run 2026-09-28, before first deploy. Re-checked on the live site 2026-10-12
(items 1 to 11, 15, 16, 20); items 12 to 14 are the Lighthouse results of the
first run, not re-run since (only the page copy changed):

| # | Item | Result |
|---|---|---|
| 1 | Privacy policy | PASS: footer links to nirmaan.online/privacy.html, which covers this site. This page loads nothing from third parties |
| 2 | Terms & conditions | PASS: footer links to nirmaan.online/terms.html; the code is all rights reserved (`LICENSE`); this footer wording postdates the live re-check and was not re-checked live |
| 3 | Frontend secrets | PASS: none; the page has no keys at all |
| 4 | HTTPS | PASS: Vercel enforces it; HSTS, frame-deny, and referrer headers served. Content-Security-Policy served as Report-Only (inline scripts by hash; enforcing it is open, see `docs/ROADMAP.md`) |
| 5 | Cookie banner | N/A: no cookies. The theme choice is kept in `localStorage` (disclosed in the privacy policy) |
| 6 | Meta titles / descriptions | PASS: title, description, canonical, `og:url` |
| 7 | Social preview image | PASS: `og-image.png`, 1200x630, with alt text |
| 8 | Favicon | PASS: `favicon.svg` (light and dark) and `apple-touch-icon.png` |
| 9 | Sitemap and robots.txt | PASS |
| 10 | Image alt text | PASS: no `<img>`; the graph SVG has a title, glyphs are `aria-hidden` |
| 11 | Image compression | PASS: the largest image is the 77 KB preview; the largest font is 90 KB |
| 12 | Page load speed | FIXED: the first live run scored 79 (LCP 3.6 s): Google Fonts blocked the first paint and the terminal hid the plan until printed. Fonts are now self-hosted and preloaded, and the plan is painted from the first frame (printing only lights it). Lighthouse mobile: performance 99, LCP 2.3 s, CLS 0.006, TBT 0 ms |
| 13 | Color contrast | PASS: Lighthouse accessibility 100 (before the `4f6deb0` sync; see the note below for the sync) |
| 14 | Mobile responsiveness | PASS: checked at a true 390 px viewport |
| 15 | Custom 404 page | PASS: `404.html` (Vercel serves it with status 404) |
| 16 | Broken links | PASS: every link on the live page returns 200 |
| 17 | Form validation | N/A: no forms |
| 18 | Spam protection | N/A: no forms |
| 19 | Analytics | None, per the brief ("no tracking"). Open for the owner to revisit |
| 20 | Single clear CTA | PASS: "Talk to us" (nirmaan.online contact page). The page links nowhere on GitHub, by the owner's decision |

Shared-layer sync from Nirmaan `4f6deb0` (Nirmaan #110, 2026-10-18). What the
repository itself shows, without any unrecorded tool run:

- **13 Color contrast.** Light `--ink-3` is now `#62625C` (dark is unchanged at
  `#8C8C85`). Computed from these token values with the WCAG formula, `--ink-3`
  is about 5.4:1 on light `--paper` and 5.0:1 on light `--paper-2`, above the
  4.5:1 AA minimum for normal text. No Lighthouse or browser run is recorded
  for this sync, so the item is not re-marked PASS here; it keeps its earlier
  status until a recorded run.
- **14 Mobile responsiveness: not re-measured.** The sync changes no layout
  widths; no recorded run at 390 px is committed for it.
- **12 Page load speed: not measured.** The sync adds about 25 lines of
  JavaScript and no new request.
- Items 1 to 11 and 15 to 20 are untouched by the sync: no new markup, links,
  requests, forms or assets.

Knowledge section, added 2026-12-06 (`/knowledge/` and two explainers). What
was checked locally, in a browser against `python3 -m http.server`, and what was not:

- **1, 2 Privacy and terms:** each knowledge page links to both (a test checks this).
- **6 Meta:** title, description, canonical and `og:` tags on each page.
- **9 Sitemap:** the three URLs are in `sitemap.xml` (a test checks this).
- **10 Alt text:** no `<img>`; the drawings are `aria-hidden` or carry `role="img"` and a label.
- **11 Compression:** the two added fonts are 33 KB and 39 KB.
- **Facts:** every claim in the two main lines and the part 2 map has a source row in
  `docs/knowledge-factcheck/sand-to-wafer.md` and `docs/knowledge-factcheck/india-sand-to-chips.md`; two of the founder's lines have none and are flagged there.
- **14 Mobile:** not measured: looked at by eye at 390 px in a local browser, with no recorded run committed.
- **16 Links:** every local script, stylesheet and font a knowledge page loads exists (a test checks this); live links not yet checked.
- **12, 13 Speed and contrast:** not measured (no Lighthouse run). One contrast fix made against the source artifact: the numbers on the dark coal and chip pins in part 2's legend were drawn in the grey text colour.

Knowledge navigation, added 2026-12-06 (skip link, topic tabs, jump list, previous and next
pager and folded Sources on every knowledge page, written by `scripts/knowledge_nav.py`). No page
is added, so items 1 to 9, 11, 15 and 17 to 20 are unchanged. What was and was not checked:

- **10 Alt text:** no images added; each new `<nav>` has an `aria-label`.
- **16 Links:** a test follows every pager and tab link to a page in `site/`; live links not yet checked.
- **12 Speed:** not measured. No new request; the next part is prefetched; a test keeps each
  explainer's HTML plus script at most 45,000 bytes.
- **13, 14 Contrast and mobile:** not measured: looked at by eye at 390 px and 1280 px, light and
  dark, in a local browser, with no recorded run committed. The pager and tabs reuse the page's ink and paper colours.

Explainers in the site's shell, 2026-12-06 (the five explainers outside Making chips: What is inside a
chip?, What is chip IP?, From idea to the factory, Checking a chip and The chip business map now carry
nirmaan.online's header, menu and footer, its fonts and colours; the topic tabs sit under the header
on every knowledge page; Making chips' three parts follow in the next pull request). No page added, no form, cookie, key or
third-party load. What was and was not checked:

- **1, 2 Privacy and terms; 20 CTA:** each moved explainer now has the site footer (Privacy, Terms) and
  the header's "Talk to us"; a test checks the header, menu and footer match the overview byte for byte.
- **6, 9 Meta and sitemap:** unchanged.
- **10 Alt text:** no `<img>` added; the pictures are unchanged.
- **11, 12 Size and speed:** speed not measured. Each moved page adds about 10 KB of shared header,
  menu and footer markup and loads the site's stylesheets, fonts and `site.js`, which the rest of the
  site already loads; the page budget test counts a page's own HTML and script without that shell.
- **13, 14 Contrast and mobile:** not measured: looked at by eye at 390 px and 1280 px, light and dark,
  in a local browser, with no recorded run committed. Text uses the site's own ink and paper tokens.
- **16 Links:** the header, menu and footer links are the overview's; live links not yet checked.

Making chips' three parts in the site's shell, 2026-12-06 (Sand to wafer, India to chips, Printing a
chip), the same way as the five above. Their page-wide inline CSS (colours, type, bands, buttons) is
gone in favour of `explainer.css`; their pictures' own CSS stays. The Baloo 2 and Nunito fonts, no
longer used anywhere, are deleted (with their OFL files and NOTICE entry). Items 1, 2, 6, 9 to 14, 16
and 20 as in the note above: nothing measured, looked at by eye at 390 px and 1280 px, light and dark.

How chips work, added 2026-12-06 (the hub `/knowledge/how-chips-work/` and the explainer
`/knowledge/inside-a-chip/` with `switches.js`). No forms, cookies, keys or third-party loads, so
items 3 to 5, 17 and 18 are unchanged. What was and was not checked:

- **1, 2 Privacy and terms; 9 Sitemap:** both pages link to both and are in `sitemap.xml` with their
  own canonical URL (a test checks this).
- **6, 7 Meta and preview:** title, description, canonical and `og:` tags on both pages; they reuse
  the site's `og-image.png` and its alt text.
- **10 Alt text:** no `<img>`; the switch circuit drawing has `role="img"` and a label that names
  what it shows, and its facts are also in the text.
- **11, 12 Size and speed:** speed not measured. The explainer's HTML plus script is about 28 KB and
  the hub about 19 KB; a test keeps each explainer at most 45,000 bytes. No new font or image.
- **13, 14 Contrast and mobile:** not measured: looked at by eye at 390 px and 1280 px, light and
  dark, in a local browser, with no recorded run committed.
- **16 Links:** every local script and stylesheet the pages load exists, and every pager and tab
  link reaches a page in `site/` (tests check both); the Sources links were opened on 2026-12-06
  by the fact-check seat, and live links on the deployed site are not yet checked.
- **Facts:** every claim on the explainer has a row in `docs/knowledge-factcheck/inside-a-chip.md`.

Who makes chips in India?, added 2026-12-06 (`/knowledge/india-chip-companies/` with `river.js`, part 2
of Who makes what). No forms, cookies, keys or third-party loads, so items 3 to 5, 17 and 18 are
unchanged. What was and was not checked:

- **1, 2 Privacy and terms; 9 Sitemap:** the page has the site footer and is in `sitemap.xml` with its
  own canonical URL (tests check both).
- **6, 7 Meta and preview:** title, description, canonical and `og:` tags; it reuses `og-image.png`.
- **10 Alt text:** no `<img>`; both river drawings carry `role="img"` and a label naming every link and
  its India status, and the same facts are in the text.
- **11, 12 Size and speed:** speed not measured. The page's own HTML plus script is about 40 KB, under
  the 45,000 byte budget a test keeps. No new font or image.
- **13, 14 Contrast and mobile:** not measured: looked at in a local browser at 390 px and 1280 px
  (light), no sideways scroll and no console errors, with no recorded run committed. The status marks
  differ by shape and word, not by colour alone.
- **16 Links:** every pager and tab link reaches a page in `site/` (a test checks this); the 31 Sources
  links were opened on 2026-12-06 by the builder and again by the check pass; live links not yet checked.
- **Facts:** every claim has a row in `docs/knowledge-factcheck/india-chip-companies.md`.

From wafer to finished chip, added 2026-12-06 (`/knowledge/wafer-to-chip/` with `trip.js`, part 4 of
Making chips). No forms, cookies, keys or third-party loads, so items 3 to 5, 17 and 18 are unchanged.
What was and was not checked:

- **1, 2 Privacy and terms; 9 Sitemap:** the page has the site footer and is in `sitemap.xml` with its
  own canonical URL (tests check both).
- **6, 7 Meta and preview:** title, description, canonical and `og:` tags; it reuses `og-image.png`.
- **10 Alt text:** no `<img>`; the station drawings and the cut-open drawing carry `role="img"` and a
  label, and the same facts are in the text.
- **11, 12 Size and speed:** speed not measured. The page's own HTML plus script is under the 45,000 byte
  budget a test keeps. No new font or image.
- **13, 14 Contrast and mobile:** not measured: looked at in a local browser at phone and desktop widths
  (light), no sideways scroll and no console errors, with no recorded run committed.
- **16 Links:** every pager and tab link reaches a page in `site/` (a test checks this); the Sources links
  were opened on 2026-12-06 by the builder and again by the check pass; live links not yet checked.
- **Facts:** every claim has a row in `docs/knowledge-factcheck/wafer-to-chip.md`.

Many kinds of chips, added 2026-12-07 (`/knowledge/kinds-of-chips/` with `chips.js`, part 2 of How chips
work). No forms, cookies, keys or third-party loads, so items 3 to 5, 17 and 18 are unchanged. What was and
was not checked:

- **1, 2 Privacy and terms; 9 Sitemap:** the page has the site footer and is in `sitemap.xml` with its
  own canonical URL (tests check both).
- **6, 7 Meta and preview:** title, description, canonical and `og:` tags; it reuses `og-image.png`.
- **10 Alt text:** no `<img>`; the phone drawings carry `role="img"` and a label naming every chip, and the
  same facts are in the text. The drawing says it is a made-up board, not any real phone's layout.
- **11, 12 Size and speed:** speed not measured. The page's own HTML plus script is under the 45,000 byte
  budget a test keeps. No new font or image.
- **13, 14 Contrast and mobile:** not measured: looked at in a local browser at phone and desktop widths
  (light), no sideways scroll and no console errors, with no recorded run committed.
- **16 Links:** every pager and tab link reaches a page in `site/` (a test checks this); the Sources links
  were opened by the builder and again by the check pass; live links not yet checked.
- **Facts:** every claim has a row in `docs/knowledge-factcheck/kinds-of-chips.md`.

How chips talk to each other, added 2026-12-07 (`/knowledge/how-chips-talk/` with `talk.js`, part 2 of
Chip IP). No forms, cookies, keys or third-party loads, so items 3 to 5, 17 and 18 are unchanged. What was
and was not checked:

- **1, 2 Privacy and terms; 9 Sitemap:** the page has the site footer and is in `sitemap.xml` with its
  own canonical URL (tests check both).
- **6, 7 Meta and preview:** title, description, canonical and `og:` tags; it reuses `og-image.png`.
- **10 Alt text:** no `<img>`; the packet drawings carry `role="img"` and a label, and the same facts are
  in the text. The demo's check code is a simple count of ones, and the page says real links use CRCs.
- **11, 12 Size and speed:** speed not measured. The page's own HTML plus script is under the 45,000 byte
  budget a test keeps. No new font or image.
- **13, 14 Contrast and mobile:** not measured: looked at in a local browser at phone and desktop widths
  (light), no sideways scroll and no console errors, with no recorded run committed.
- **16 Links:** every pager and tab link reaches a page in `site/` (a test checks this); the Sources links
  were opened by the builder and again by the check pass; live links not yet checked.
- **Facts:** every claim has a row in `docs/knowledge-factcheck/how-chips-talk.md`.

Digital logic, published 2026-12-08 (the course page `/knowledge/digital-logic/`, its notes
`/knowledge/notes/digital-logic/` and lessons dl-01 to dl-08, set live in
`scripts/knowledge_catalog/digital-logic.toml`). No forms, cookies, keys or third-party loads, and no new
favicon, 404 page or analytics, so items 3 to 5, 8, 15 and 17 to 19 are unchanged. What was and was not
checked:

- **1, 2 Privacy and terms; 9 Sitemap:** all ten pages have the site footer and are in `sitemap.xml`,
  each with its own canonical URL, and none keeps `noindex` (tests check the footer and the sitemap).
- **6, 7 Meta and preview:** every page has its own title, description, canonical and `og:` tags; they
  reuse `og-image.png`.
- **10 Alt text:** no `<img>`; every drawing is an inline `svg` with `role="img"`, drawn in the HTML (a test
  checks this), and the accessibility run found none of the 29 without a label.
- **11, 12 Size and speed:** speed not measured. Each lesson's own HTML plus script is under the 45,000
  byte budget, measured as it will be once live (a test keeps it). No new font or image.
- **13, 14 Contrast and mobile:** axe-core 4.14.1 at 390 and 1280 px, light and dark, found no violations
  (contrast it could not determine over gradients is listed as not measured); a 360 px run found no
  sideways page scroll, console errors or off-site requests. Both are recorded in
  `docs/knowledge-courses/digital-logic.md`. Tap target sizes not measured.
- **16 Links:** a script run for this change over the ten pages found all 701 internal links and
  fragments resolve to a file and an id in `site/` (no committed test); external links not checked.
- **20 Single clear CTA:** not separately checked; the lesson pages follow the lesson template.
- **Facts:** every claim has a row in `docs/knowledge-factcheck/<slug>.md` for each lesson, with its check
  pass, domain pass decision and browser check recorded there.

Clocks, flip-flops and timing, published 2026-12-08 (the course page
`/knowledge/clocks-flip-flops-and-timing/`, its notes `/knowledge/notes/clocks-flip-flops-and-timing/`
and lessons cft-01 to cft-09, set live in `scripts/knowledge_catalog/clocks-flip-flops-and-timing.toml`).
No forms, cookies, keys or third-party loads, and no new favicon, 404 page or analytics, so items 3 to 5,
8, 15 and 17 to 19 are unchanged. What was and was not checked:

- **1, 2 Privacy and terms; 9 Sitemap:** all eleven pages have the site footer and are in `sitemap.xml`,
  each with its own canonical URL, and none keeps `noindex` (tests check the footer and the sitemap).
- **6, 7 Meta and preview:** every page has its own title, description, canonical and `og:` tags; they
  reuse `og-image.png`.
- **10 Alt text:** no `<img>`; every drawing is an inline `svg` with `role="img"`, drawn in the HTML (a test
  checks this), and the accessibility run found none of the 20 without a label.
- **11, 12 Size and speed:** speed not measured. Each lesson's own HTML plus script is under the 45,000
  byte budget (a test keeps it; the largest, cft-05, is 44,966). No new font or image.
- **13, 14 Contrast and mobile:** axe-core 4.14.1 at 390 and 1280 px, light and dark, found no violations
  after the cft-04 scroll box fix (contrast it could not determine over gradients is listed as not
  measured); a 360 px run found no sideways page scroll, console errors or off-site requests. Both are
  recorded in `docs/knowledge-courses/clocks-flip-flops-and-timing.md`. Tap target sizes not measured.
- **16 Links:** a script run for this change over the eleven pages found all 778 internal links and
  fragments resolve to a file and an id in `site/` (no committed test); external links not checked.
- **20 Single clear CTA:** not separately checked; the lesson pages follow the lesson template.
- **Facts:** every claim has a row in `docs/knowledge-factcheck/<slug>.md` for each lesson, with its check
  pass, domain pass decision and browser check recorded there.

Writing hardware in Verilog and SystemVerilog, first lessons published 2026-12-09 (the course page
`/knowledge/verilog-and-systemverilog/`, its notes `/knowledge/notes/verilog-and-systemverilog/` and lessons
rtl-03, rtl-04, rtl-05, rtl-09 and rtl-10, set live in `scripts/knowledge_catalog/verilog-and-systemverilog.toml`
under the founder's per-lesson publishing decision of 2026-12-07; rtl-01, rtl-02 and rtl-06 to rtl-08 were
published later, in the second part below). No forms, cookies, keys or third-party loads, and no new favicon, 404 page or
analytics, so items 3 to 5, 8, 15 and 17 to 19 are unchanged. What was and was not checked:

- **1, 2 Privacy and terms; 9 Sitemap:** all seven pages have the site footer and are in `sitemap.xml`,
  each with its own canonical URL, and none keeps `noindex` (tests check the footer and the sitemap). A
  script run for this change found no planned or draft lesson in the sitemap and no link to one from any
  page without `noindex`.
- **6, 7 Meta and preview:** every page has its own title, description, canonical and `og:` tags, read from
  the files; they reuse `og-image.png` and its alt text.
- **10 Alt text:** no `<img>`; the four drawings are inline `svg` with `role="img"`, drawn in the HTML (a
  test checks this), and the accessibility run found none without a label.
- **11, 12 Size and speed:** speed not measured. Own HTML plus script (`knowledge_nav.own_bytes`, the
  measure the tests use, equal to `live_bytes` now that they are live): rtl-03 34,345, rtl-04 38,846,
  rtl-05 42,341, rtl-09 43,671, rtl-10 35,300; course page 10,251; notes 17,569. The glossary grows from
  37,977 to 44,747 bytes, 253 under its 45,000 budget, and the A to Z from 23,324 to 26,670. No new font or
  image.
- **13, 14 Contrast and mobile:** axe-core 4.14.1 at 390 and 1280 px, light and dark, found no violations
  (contrast it could not determine over gradients and images is listed as not measured); a 360 px run found
  no sideways page scroll, console errors or off-site requests. Both are recorded in
  `docs/knowledge-courses/verilog-and-systemverilog.md`. Tap target sizes and a keyboard pass not measured.
- **16 Links:** a script run for this change over the seven pages found all 494 internal links and
  fragments resolve to a file and an id in `site/` (no committed test); external links not checked.
- **20 Single clear CTA:** not separately checked; the lesson pages follow the lesson template.
- **Facts:** every claim has a row in `docs/knowledge-factcheck/<slug>.md` for each lesson, with its check
  pass, domain pass decision and browser check recorded there.

Writing hardware in Verilog and SystemVerilog, second part published 2026-12-28 (lessons rtl-01, rtl-02, rtl-06,
rtl-07 and rtl-08 set live in `scripts/knowledge_catalog/verilog-and-systemverilog.toml`, so all ten lessons are
live; the course page, its notes, the glossary, the A to Z and the sitemap regenerated). No forms, cookies, keys
or third-party loads, and no new favicon, 404 page or analytics, so items 3 to 5, 8, 15 and 17 to 19 are
unchanged. What was and was not checked:

- **1, 2 Privacy and terms; 9 Sitemap:** the five lessons have the site footer and are in `sitemap.xml`, each
  with its own canonical URL, and none keeps `noindex` (tests check the footer and the sitemap). A script run
  for this change found no planned or draft lesson in the sitemap and no link to one from any page without
  `noindex`.
- **6, 7 Meta and preview:** every page has its own title, description, canonical and `og:` tags, read from
  the files; they reuse `og-image.png` and its alt text.
- **10 Alt text:** no `<img>`; the eleven drawings are inline `svg` with `role="img"`, drawn in the HTML (a
  test checks this), and the accessibility run found none without a label.
- **11, 12 Size and speed:** speed not measured. Own HTML plus script as the tests measure it
  (`knowledge_nav.live_bytes`): rtl-01 32,628, rtl-02 44,191, rtl-06 44,023, rtl-07 39,405, rtl-08 39,983;
  course page 11,147 (was 10,251); notes 31,818 (was 17,569, `own_bytes`). The glossary index grows from 8,370
  to 8,796 bytes, its A-L page from 26,883 to 30,480 and its M-Z page from 28,212 to 34,569; the A to Z from
  29,294 to 33,681. Pages already live change only in their generated links: rtl-03 34,336, rtl-04 38,846,
  rtl-05 42,320, rtl-09 43,774, rtl-10 35,448, and fsm-01 from 44,889 to 44,933 (its Before this line now
  links Modules, ports and hierarchy). No new font or image.
- **13, 14 Contrast and mobile:** axe-core 4.14.1 at 390 and 1280 px, light and dark, found no violations on
  the five lessons, the course page and the notes (contrast it could not determine over gradients and images is
  listed as not measured); a 360 px run found no sideways page scroll, console errors or off-site requests.
  Both are recorded in `docs/knowledge-courses/verilog-and-systemverilog.md`. Tap target sizes and a keyboard
  pass not measured.
- **16 Links:** a script run for this change over the seven pages (five lessons, course page, notes) found all
  548 internal links and resources (453 `a`, 69 `link`, 26 `script`; 290 with a fragment) resolve to a file
  and an id in `site/` (no committed test); external links not checked.
- **20 Single clear CTA:** not separately checked; the lesson pages follow the lesson template.
- **Facts:** every claim has a row in `docs/knowledge-factcheck/<slug>.md` for each lesson, with its check
  pass, domain pass decision and browser check recorded there.

State machines in RTL, published 2026-12-09 (the course page `/knowledge/state-machines-in-rtl/`, its notes
`/knowledge/notes/state-machines-in-rtl/` and lessons fsm-01 to fsm-04, set live in
`scripts/knowledge_catalog/state-machines-in-rtl.toml` under the founder's per-lesson publishing decision of
2026-12-07; the course card joins the Chip design track and the route). No forms, cookies, keys or third-party
loads, and no new favicon, 404 page or analytics, so items 3 to 5, 8, 15 and 17 to 19 are unchanged. What was
and was not checked:

- **1, 2 Privacy and terms; 9 Sitemap:** all six pages have the site footer and are in `sitemap.xml`, each
  with its own canonical URL, and none keeps `noindex` (tests check the footer and the sitemap). A script run
  for this change found no planned or draft lesson in the sitemap and no link to one from any page without
  `noindex`.
- **6, 7 Meta and preview:** every page has its own title, description, canonical and `og:` tags, read from
  the files; they reuse `og-image.png` and its alt text.
- **10 Alt text:** no `<img>`; the eight drawings are inline `svg` with `role="img"`, drawn in the HTML (a
  test checks this), and the accessibility run found none without a label.
- **11, 12 Size and speed:** speed not measured. Own HTML plus script as the tests measure it
  (`knowledge_nav.live_bytes`): fsm-01 44,889, fsm-02 44,651, fsm-03 44,936, fsm-04 44,948 (52 under the
  45,000 budget); course page 8,583; notes 13,776 (`own_bytes`). The glossary index grows from 8,195 to 8,370
  bytes, its A-L page from 25,283 to 26,883 and its M-Z page from 25,685 to 28,212; the A to Z from 27,222 to
  29,294. No new font or image.
- **13, 14 Contrast and mobile:** axe-core 4.14.1 at 390 and 1280 px, light and dark, found no violations
  (contrast it could not determine over gradients and images is listed as not measured); a 360 px run found
  no sideways page scroll, console errors or off-site requests. Both are recorded in
  `docs/knowledge-courses/state-machines-in-rtl.md`. Tap target sizes and a keyboard pass not measured.
- **16 Links:** a script run for this change over the six pages found all 424 internal links and resources
  (341 `a`, 61 `link`, 22 `script`; 215 with a fragment) resolve to a file and an id in `site/` (no committed
  test); external links not checked.
- **20 Single clear CTA:** not separately checked; the lesson pages follow the lesson template.
- **Facts:** every claim has a row in `docs/knowledge-factcheck/<slug>.md` for each lesson, with its check
  pass, domain pass decision and browser check recorded there.

Testbenches from zero, published 2026-12-28 (the course page `/knowledge/testbenches-from-zero/`, its notes
and lessons tb-01 to tb-07, set live in `scripts/knowledge_catalog/testbenches-from-zero.toml`). No forms,
cookies, keys or third-party loads, and no new favicon, 404 page or analytics, so items 3 to 5, 8, 15 and 17 to
19 are unchanged. What was and was not checked:

- **1, 2, 6, 7, 9:** the generated footer, canonical, meta tags and sitemap rows are covered by the site tests.
- **11, 12 Size and speed:** speed not measured. Own HTML and script per lesson, 34,203 to 44,998 bytes, under
  45,000. The A to Z page passed its 45,000 limit, which this change raises to 70,000.
- **13, 14 Contrast and mobile:** axe-core 4.14.1 at 390 and 1280 px, light and dark, found no violations on the
  nine pages (contrast over gradients and images could not be determined); a 360 px run found no sideways
  scroll, console errors or off-site requests. No keyboard pass.
- **16 Links:** 657 internal links on the nine pages resolve; external links not checked.
- **10, 20:** not separately checked. No coherence read across the course was done.

Testing chips in the factory, published 2026-12-28 (the course page
`/knowledge/testing-chips-in-the-factory/`, its notes and lessons tcf-01 to tcf-08, set live in
`scripts/knowledge_catalog/testing-chips-in-the-factory.toml`). No forms, cookies, keys or third-party loads, and
no new favicon, 404 page or analytics, so items 3 to 5, 8, 15 and 17 to 19 are unchanged. What was and was not
checked:

- **1, 2, 6, 7, 9:** the generated footer, canonical, meta tags and sitemap rows are covered by the site tests.
- **11, 12 Size and speed:** speed not measured. Own HTML and script per lesson, up to 44,785 bytes, under 45,000.
- **13, 14 Contrast and mobile:** axe-core 4.14.1 at 390 and 1280 px, light and dark, found no violations on the
  ten pages (contrast over gradients and images could not be determined); a 360 px run found no sideways scroll,
  console errors or off-site requests. No keyboard pass.
- **16 Links:** 724 internal links on the ten pages resolve; external links not checked.
- **10, 20:** not separately checked. No coherence read across the course was done.

Electricity for chips, published 2026-12-28 (the course page `/knowledge/electricity-for-chips/`, its notes and
lessons ec-01 to ec-07, set live in `scripts/knowledge_catalog/electricity-for-chips.toml`). The glossary's two
range pages became five (a-c, d-f, g-l, m-r, s-z), and the old addresses redirect to the glossary index. No
forms, cookies, keys or third-party loads, so items 3 to 5, 8, 15 and 17 to 19 are unchanged. What was and was
not checked:

- **1, 2, 6, 7, 9:** the generated footer, canonical, meta tags and sitemap rows are covered by the site tests.
- **11, 12 Size and speed:** speed not measured. Every page under 45,000 bytes of own HTML and script, except A
  to Z, whose limit is 70,000.
- **13, 14 Contrast and mobile:** axe-core 4.14.1 at 390 and 1280 px, light and dark, found no violations on the
  course, notes, lesson, A to Z and glossary pages (contrast over gradients and images could not be determined);
  a 360 px run found no sideways scroll, console errors or off-site requests. No keyboard pass.
- **16 Links:** 7,102 internal links on the 94 public knowledge pages resolve; external links not checked. The
  redirects are not checked until deployed.
- **Facts:** ec-06 and ec-07 had their check stopped on 2026-12-09; it was completed only as far as
  `docs/knowledge-factcheck/` says.

### Buses on a chip (9 lessons, 2026-12-28)

- **1, 2, 6, 7, 9:** the generated footer, canonical, meta tags and sitemap rows are covered by the site tests.
- **11, 12 Size and speed:** speed not measured. Every lesson under 45,000 bytes of own HTML and script.
- **13, 14 Contrast and mobile:** axe-core 4.14.1 at 390 and 1280 px, light and dark, found no violations on the
  course and lesson pages (contrast over gradients and images could not be determined); a 360 px run found no
  sideways scroll, console errors or off-site requests. No keyboard pass.
- **16 Links:** 7,702 internal links on the public knowledge pages resolve; external links not checked.
- **Facts:** an independent checker (agent check) went through the course on 2026-12-28 and found errors, which the writing session then corrected. The corrected text had no second independent pass. The writing session checked claims against the source text as it wrote
  them; see `docs/knowledge-factcheck/`.

### Assertions (6 lessons, 2026-12-28)

- **1, 2, 6, 7, 9:** the generated footer, canonical, meta tags and sitemap rows are covered by the site tests.
- **11, 12 Size and speed:** speed not measured. Every lesson under 45,000 bytes of own HTML and script.
- **13, 14 Contrast and mobile:** axe-core 4.14.1 at 390 and 1280 px, light and dark, found no violations on the
  course and lesson pages (contrast over gradients and images could not be determined); a 360 px run found no
  sideways scroll, console errors or off-site requests. No keyboard pass.
- **16 Links:** 8,225 internal links on the public knowledge pages resolve; external links not checked.
- **Facts:** an independent checker (agent check) went through the course on 2026-12-28 and found errors, which the writing session then corrected. The corrected text had no second independent pass. The five example files under `knowledge-src/` were run with Verilator
  5.053; see `docs/knowledge-factcheck/`.

### Functional coverage (5 lessons, 2026-12-28)

- **1, 2, 6, 7, 9:** the generated footer, canonical, meta tags and sitemap rows are covered by the site tests.
- **11, 12 Size and speed:** speed not measured. Every lesson under 45,000 bytes of own HTML and script.
- **13, 14 Contrast and mobile:** axe-core 4.14.1 at 390 and 1280 px, light and dark, found no violations on the
  course and lesson pages (contrast over gradients and images could not be determined); a 360 px run found no
  sideways scroll, console errors or off-site requests. No keyboard pass.
- **16 Links:** 8,674 internal links on the public knowledge pages resolve; external links not checked.
- **Facts:** an independent checker (agent check) went through the course on 2026-12-28 and found errors, which the writing session then corrected. The corrected text had no second independent pass. The four example files under `knowledge-src/` were run with Verilator
  5.053; see `docs/knowledge-factcheck/`.

### SystemVerilog for verification (6 lessons, 2026-12-28)

- **1, 2, 6, 7, 9:** the generated footer, canonical, meta tags and sitemap rows are covered by the site tests.
- **11, 12 Size and speed:** speed not measured. Every lesson under 45,000 bytes of own HTML and script. The A to Z
  page passed its 70,000 limit, which this change raises to 150,000: it is one plain list that grows with every
  lesson and word.
- **13, 14 Contrast and mobile:** axe-core 4.14.1 at 390 and 1280 px, light and dark, found no violations on the
  course and lesson pages (contrast over gradients and images could not be determined); a 360 px run found no
  sideways scroll, console errors or off-site requests. No keyboard pass.
- **16 Links:** 9,185 internal links on the public knowledge pages resolve; external links not checked.
- **Facts:** an independent checker (agent check) went through the course on 2026-12-28 and found errors, which the writing session then corrected. The corrected text had no second independent pass. The seven examples under `knowledge-src/` were run with Verilator 5.053,
  Icarus Verilog 14.0 and cocotb 2.1.0; see `docs/knowledge-factcheck/`.

### Constrained random (5 lessons, 2026-12-28)

- **1, 2, 6, 7, 9:** the generated footer, canonical, meta tags and sitemap rows are covered by the site tests.
- **11, 12 Size and speed:** speed not measured. Every lesson under 45,000 bytes of own HTML and script.
- **13, 14 Contrast and mobile:** axe-core 4.14.1 at 390 and 1280 px, light and dark, found no violations on the
  course and lesson pages (contrast over gradients and images could not be determined); a 360 px run found no
  sideways scroll, console errors or off-site requests. No keyboard pass.
- **16 Links:** 9,615 internal links on the public knowledge pages resolve; external links not checked.
- **Facts:** an independent checker (agent check) went through the course on 2026-12-28 and found errors, which the writing session then corrected. The corrected text had no second independent pass. The six examples under `knowledge-src/` were run with Verilator 5.053; see
  `docs/knowledge-factcheck/`.

### Reusable testbenches (8 lessons, 2026-12-28)

- **1, 2, 6, 7, 9:** the generated footer, canonical, meta tags and sitemap rows are covered by the site tests.
- **11, 12 Size and speed:** speed not measured. Every lesson under 45,000 bytes of own HTML and script.
- **13, 14 Contrast and mobile:** axe-core 4.14.1 at 390 and 1280 px, light and dark, found no violations on the
  course and lesson pages (contrast over gradients and images could not be determined); a 360 px run found no
  sideways scroll, console errors or off-site requests. No keyboard pass.
- **16 Links:** 10,274 internal links on the public knowledge pages resolve; external links not checked.
- **Facts:** an independent checker (agent check) went through the course on 2026-12-28 and found errors, which the writing session then corrected. The corrected text had no second independent pass. The eight examples under `knowledge-src/` were run with Verilator 5.053
  and the Accellera UVM library; they are not lint checked. See `docs/knowledge-factcheck/`.

### Regressions, debug and triage (5 lessons, 2026-12-28)

- **1, 2, 6, 7, 9:** the generated footer, canonical, meta tags and sitemap rows are covered by the site tests.
- **11, 12 Size and speed:** speed not measured. Every lesson under 45,000 bytes of own HTML and script.
- **13, 14 Contrast and mobile:** axe-core 4.14.1 at 390 and 1280 px, light and dark, found no violations on the
  course and lesson pages (contrast over gradients and images could not be determined); a 360 px run found no
  sideways scroll, console errors or off-site requests. No keyboard pass.
- **16 Links:** 10,719 internal links on the public knowledge pages resolve; external links not checked.
- **Facts:** an independent checker (agent check) went through the course on 2026-12-28; the writing session corrected
  what it found, with no second pass on the changed text. The examples under `knowledge-src/` were run with Verilator 5.053 and
  Python 3; see `docs/knowledge-factcheck/`.

### Clock domain crossing (7 lessons, 2026-12-28)

- **1, 2, 6, 7, 9:** the generated footer, canonical, meta tags and sitemap rows are covered by the site tests.
- **11, 12 Size and speed:** speed not measured. Every lesson under 45,000 bytes of own HTML and script.
- **13, 14 Contrast and mobile:** axe-core 4.14.1 at 390 and 1280 px, light and dark, found no violations on the
  course and lesson pages (contrast over gradients and images could not be determined); a 360 px run found no
  sideways scroll, console errors or off-site requests. No keyboard pass.
- **16 Links:** 11,294 internal links on the public knowledge pages resolve; external links not checked.
- **Facts:** an independent checker and a separate crossing specialist (both agent checks) went through the course
  on 2026-12-28; the writing session corrected what they found, with no second pass on the changed text. The
  examples under `knowledge-src/` were run with Verilator 5.053; see `docs/knowledge-factcheck/`.

### Formal verification (6 lessons, 2026-12-28)

- **1, 2, 6, 7, 9:** the generated footer, canonical, meta tags and sitemap rows are covered by the site tests.
- **11, 12 Size and speed:** speed not measured. Every lesson under 45,000 bytes of own HTML and script. The A to Z
  page passed the 70,000 limit in `tests/test_landing_site.py`, which this change raises to the 150,000 that
  `tests/test_knowledge_learner_pages.py` already uses.
- **13, 14 Contrast and mobile:** axe: 28 runs, 0 violations. 360 px: 21 of 21 clean. Internal links: all resolve.
  External links and keyboard use not checked.
- **Facts:** independent check pass on 2026-12-28; its findings were applied, and the applied text had no second pass.

### Verification beyond simulation (4 lessons, 2026-12-28)

- **1, 2, 6, 7, 9:** the generated footer, canonical, meta tags and sitemap rows are covered by the site tests.
- **11, 12 Size and speed:** speed not measured. Every lesson under 45,000 bytes of own HTML and script.
- **13, 14 Contrast and mobile:** axe: 0 violations. 360 px: all runs clean. Internal links: all resolve.
  External links and keyboard use not checked.
- **Facts:** independent check pass on 2026-12-28; its findings were applied, and the applied text had no second pass.
- **Lesson 3, crossing checks:** separate clock domain crossing pass on 2026-12-28; findings applied, no second pass.

### Is it done? (3 lessons, 2026-12-28)

- **1, 2, 6, 7, 9:** the generated footer, canonical, meta tags and sitemap rows are covered by the site tests.
- **11, 12 Size and speed:** speed not measured. Every lesson under 45,000 bytes of own HTML and script.
- **13, 14 Contrast and mobile:** axe: 0 violations. 360 px: all runs clean. Internal links: all resolve.
  External links and keyboard use not checked.
- **Facts:** independent check pass on 2026-12-28; its findings were applied, and the applied text had no second pass.

## Deploying

Deploy on Vercel as its own project with **Root Directory** set to `site`
(`vercel.json` here adds the security headers, including a Report-Only
Content-Security-Policy whose inline-script hashes `tests/test_landing_site.py`
checks; there is no build step). Add
`ip.nirmaan.online` as the project's domain, then a CNAME record for `ip` on
`nirmaan.online` pointing at `cname.vercel-dns.com`. After it is live, re-run
item 12 and add the URL to `pyproject.toml` and the README (see `docs/ROADMAP.md`).
