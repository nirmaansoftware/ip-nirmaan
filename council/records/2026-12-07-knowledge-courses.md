# Council record: a course portal inside Knowledge (2026-12-07)

Proposed path in the repository: `council/records/2026-12-07-knowledge-courses.md`.

The founder asked for a detailed, course-style learning portal inside
ip.nirmaan.online/knowledge, with many topics that are easy to learn through
pictures and motion, and for an execution plan that runs as much work in
parallel as possible so that it lands soon. The founder delegated the design
and the plan to this meeting.

Ruling, in short:

- **Shape.** Track, course, lesson. The five topic tabs become the five
  tracks. The twelve explainers become one course, "Chips for everyone",
  with their URLs unchanged. Lesson URLs stay flat (`/knowledge/<lesson>/`).
- **Levels.** The kid-level main line stays for "Chips for everyone" only.
  Every other lesson has one plain sentence, a main body at first-year
  engineering student level, and a closed "Go deeper" at engineer level.
- **Parallel merge.** Numbering is scoped to the course ("Lesson 3 of 8 in
  Digital logic"), with the planned count fixed in a per-course data file.
  Lessons merge as unannounced drafts that touch only their own folder and
  fact-check file; one serial publish change per course makes the course
  public. The generator owns every shared file.
- **Motion kit.** Shared, versioned files under `/knowledge/kit/v1/`, with
  their own byte ceilings and a long cache header. Pictures are drawn at
  build time; scripts only move between states that are already in the page.
- **First release.** The frame, "Chips for everyone" regrouped, and the
  course "Digital logic" (8 lessons). The course "Clocks, flip-flops and
  timing" (9 lessons) follows as the second release.
- **No product lines in lessons.** The one line on the Knowledge home page
  stays; the VeriTriage line in checking-a-chip is removed; a test enforces it.
- **No progress storage now.** Lesson lists use visited-link styling. Stored
  progress waits for the privacy page change in the Nirmaan repository,
  which is the founder's.

## Who decided what

- The council decided every item below. The founder can overrule any of it.
- Seventeen positions were given in round 1, each written without seeing
  another: ten standing seats (product-lead, brand-content, site-engineer,
  qa-evidence, legal-compliance, design-architect, verification-lead,
  physical-design-engineer, dft-engineer, eda-tooling) and seven roles
  convened for this meeting only (course developer, college professor,
  software engineer, motion graphics engineer, learning UX designer,
  delivery lead, student voice). The seven meeting roles are agent roles.
  None of them is a person, a teacher or a faculty member, and no page may
  present them as one.
- Reserved for the founder and not decided here: the portal's public name,
  any spending (including legal counsel), contracts, the privacy page and
  terms (they live in the Nirmaan repository, which changes first), and a
  licence for code and lab files that learners may copy.
- Read against ip-nirmaan `main` at 6b37d3fc, with PR #590 open. Nothing was
  run, built or changed by this meeting. No lesson exists yet.

## Facts checked

1. `scripts/knowledge_nav.py`: `crumbs()` writes "Part k" (position inside the
   topic) in the breadcrumb and "Part i of N in Knowledge" (global position)
   in the eyebrow; `explainer_pager()` writes the global count again. One
   global PATH means every new page rewrites every other page.
2. `site/knowledge/sand-to-wafer/index.html` lines 52 and 55: a belt animation
   with `infinite`, not scoped under `html.motion` (it is turned off under
   reduced motion at line 76).
3. `site/knowledge/how-chips-get-printed/index.html` lines 168 and 172:
   `<svg id="machine">` and `<svg id="wafer">` are empty in the HTML; the page
   script draws them.
4. kinds-of-chips: the tappable chips in the picture have no keyboard path
   (site-engineer); Back and Next reach the same states.
5. Knowledge hubs today: how-chips-work, making-chips, chip-ip,
   designing-chips, who-makes-what. Thirteen fact-check files exist in
   `docs/knowledge-factcheck/`, named by date.
6. Two product lines are live, as build-spec E8 allows: one on
   `site/knowledge/index.html` after the overview grid, one VeriTriage line in
   `site/knowledge/checking-a-chip/index.html` (line 313). No test enforces E8.
7. Nirmaan repository, `website/public/privacy.html` (last updated
   28 September 2026): it covers ip.nirmaan.online, lists localStorage only
   for the theme, and says "Our websites are for businesses and are not
   directed at children." `terms.html` line 155 calls IP Nirmaan an
   open-source project we publish; line 146 says the websites describe what we
   do.
8. The review stops on any diff over 200,000 bytes (`docs/REVIEW_MECHANISM.md`);
   a passing verdict survives an update from `main` only if `main` touched no
   file of the pull request.
9. PR #590 (how-chips-talk): its fact-check row 21 says "PCIe 6.0 moved to
   PAM-4" while the recorded quote has no "PAM-4" (qa-evidence).

## Decisions

### Agenda 1: portal shape and levels

**C1. Three levels: track, course, lesson.** A lesson is one page, one idea,
10 to 15 minutes. A course has 3 to 10 lessons. Modules are only headings on
a course page; they have no page and no URL.

**C2. The five tabs are the five tracks.** The tab row stays "Start" plus
the five tracks, so it fits a 360 px screen. Hub URLs stay and become track
pages. The "Chip design" track page groups its courses under three headings,
Designing, Checking and Building, which gives the job-role view without a
sixth tab. A sixth tab is reconsidered at gate G10.
Dissent: student-voice wanted tracks named by job role; the college professor
proposed seven tracks; verification-lead wanted its own track. The chair
kept the tab row because it is tested, fits a phone, and the role headings
carry the same grouping.

**C3. Lesson URLs stay flat: `/knowledge/<lesson>/`. Course pages are
`/knowledge/<course>/`.** Lesson slugs, course slugs and track slugs share
one namespace; `kit`, `glossary`, `a-z` and `notes` are reserved; a test
rejects a clash. A page never moves (site/README.md); a lesson can change
course without changing its URL. The course shows in breadcrumbs and
structured data instead.
Dissent: the course developer preferred `/knowledge/<course>/<lesson>/` so the
URL names the course.

**C4. The twelve explainers become the course "Chips for everyone", under
"Start".** URLs unchanged, current reading order kept, its five modules are
today's five tabs. Each lesson belongs to exactly one course. A later course
that begins from an existing explainer names it as "Start with" on its course
page (wafer-to-chip for factory test, checking-a-chip for the Checking
courses, idea-to-tape-out for the Building courses, how-chips-talk and
what-is-chip-ip for the Chip IP courses). Each track page lists its
"Chips for everyone" lessons first.
Dissent: verification-lead and dft-engineer wanted those explainers as
lesson 0 of their own courses. The chair kept one course per lesson so
that every page has exactly one number.

**C5. Levels.**
- "Chips for everyone" keeps the kid-level main line and Go deeper.
- Every other lesson has three parts on one page: "In one line" (one plain
  sentence a class 10 student can read, the place for an everyday analogy),
  a main body at first-year engineering student level (algebra allowed,
  worked examples), and "Go deeper" at working-engineer level, closed by
  default.
- Anything a "Check yourself" question tests must be in the main body, never
  only inside Go deeper.
- Course cards and lessons say who they are for in plain words: "For anyone",
  "For students", "For engineers", plus a "Before this" line. Never
  Beginner, Advanced or Expert.
Dissent: the course developer refused three full reading levels per lesson;
the ruling has one full level plus one sentence, which the chair holds meets
that concern. Student-voice wanted Go deeper open or removed; it stays closed,
with the tested content moved into the main body.

### Agenda 2: curriculum and first release

**C6. The curriculum map below is adopted as one ordered map.** It merges the
topic lists of the college professor, course developer, design-architect,
verification-lead, physical-design-engineer, dft-engineer, student-voice and
eda-tooling, with duplicates removed. Prerequisites are data in each course
file; a test fails when a lesson's prerequisite comes later in the suggested
route.

**C7. First release (R1): the frame, "Chips for everyone" regrouped, and
"Digital logic" (8 lessons). Second release (R2): "Clocks, flip-flops and
timing" (9 lessons).** Both are textbook content with no dated facts, both
force the kit pieces most later courses reuse (gates, bits, waveform, state
machine), and R2 teaches setup and hold as two checks with different fixes,
which several seats required early. A course is published only when all its
planned lessons are merged.
Dissent: student-voice wanted Verilog and timing analysis in the first release;
design-architect proposed twelve lessons across logic, RTL and state machines;
physical-design-engineer proposed six device and cell lessons;
dft-engineer, verification-lead and eda-tooling each proposed first lessons or
labs from their own areas. The chair chose the two courses every later course
depends on; Verilog, testbenches and factory test are Wave 2.

### Agenda 3: lesson anatomy

**C8. Every lesson, in this order:**
1. "Lesson k of N in <course>", "About N minutes" (computed from word count),
   who it is for, and "You will be able to" with 2 or 3 objectives using
   verbs that can be observed (trace, predict, compute, explain).
2. "Before this": links to prerequisite lessons.
3. Warm-up: one retrieval question from an earlier lesson (from lesson 3 on).
4. The central picture, with a "predict, then press Next" moment.
5. 3 to 6 stops, one h2 each; one worked example with numbers where the
   topic has numbers; in RTL and verification lessons, one real code snippet
   or waveform.
6. "Try it": one thing the learner changes.
7. "Check yourself": 4 to 6 questions, each tied to an objective, at least one
   built on the lesson's misconception, one from two lessons back; each option
   explained. Radios and a Check button with feedback in words; with scripts
   off it falls back to a reveal. No score shown or kept, no timer.
8. "In one minute": three key ideas, fitting one phone screen.
9. "Words in this lesson", generated from the lesson's defined terms.
10. Sources fold, the not-recognised line, the trademark line, then the pager.

Each lesson's fact-check file names the one misconception the lesson exists
to fix. A course page holds outcomes, prerequisites, total time, the lesson
map, a 10-question "Check yourself on the whole course" with worked answers,
and a link to its printable course notes.
Dissent: student-voice wanted 5 to 10 practice questions per lesson; the
course-level check gives that volume without lengthening lessons.

### Agenda 4: visual and motion system

**C9. The kit is shared, versioned and budgeted on its own.**
- Files: `/knowledge/kit/v1/core.js` plus one file per component and
  `/knowledge/kit/v1/kit.css`. A page loads only the components it uses.
- Budgets, all tested: a lesson keeps 45,000 bytes for its own HTML and
  script; a lesson's own script is at most 4,000 bytes unless an allowlist
  entry gives a reason; each kit component file at most 3,000 bytes (the
  netlist evaluator 4,000); the kit's JS and CSS together at most 30,000
  bytes; the kit bytes one page loads at most 12,000.
- Cache: `site/vercel.json` gets a long, immutable Cache-Control rule for
  `/knowledge/kit/`. A changed component gets a new version; the generator
  writes the kit script tags into the generated region, and a test checks
  every page names the current version.
- New components land in their own pull request, never inside a lesson.
Dissent: the motion graphics engineer proposed one kit file of about 16 KB;
design-architect proposed about 8 KB per engine. The chair chose one file per
component so components can land in parallel and pages load only what they
use.

**C10. Draw at build time; no computation in page scripts.** Every picture is
complete in the HTML with scripts off and under reduced motion. Truth tables,
bit rows, waveforms, cross-sections and state diagrams are drawn by a Python
script beside the generator (`scripts/knowledge_draw.py`) from small data.
Every state a learner can reach is in the HTML; scripts only move a cursor,
toggle classes, or show the next stored state. Sliders move in fixed steps
whose values are stored in the page. A test compares the stored states with an
independent reference (exhaustive for small truth tables, known vectors
otherwise). If a component ever computes at run time, it lands with a test
that runs it against the Python reference in CI.

**C11. Components, in order.**
- Wave 0: core (motion gate, play once when in view, Replay, text readout
  announced to screen readers, arrow keys, opens Go deeper before printing),
  stepper, check-yourself quiz; then gates and truth table, bit register,
  waveform cursor, state machine player.
- Wave 1: scrub timeline, fixed-step slider with stored readout.
- Wave 2: code-to-hardware linker, event-queue stepper, five-value netlist
  viewer (0, 1, X, D, D-bar), wafer grid.
- Wave 3 and later: cross-section builder, cycle grid, ring buffer, token on a
  path, zoom levels, lookup table, grid stepper, assertion evaluator.

**C12. Motion and accessibility tests, over all knowledge CSS and JS** (page
styles, `explainer.css` and the kit, not only `styles.css`):
- every animation and transition rule is scoped under `html.motion`;
- no `infinite` anywhere;
- only `transform` and `opacity` animate;
- every `svg[role=img]` has drawn children in the HTML (an allowlist of
  today's script-drawn pictures may only shrink, and reaches zero in Wave 0);
- banned in knowledge JS: `fetch`, `XMLHttpRequest`, `WebSocket`,
  `sendBeacon`, `localStorage`, `sessionStorage`, `indexedDB`,
  `document.cookie`, `Math.random`, `crypto.getRandomValues`, `Date`,
  `eval`, `new Function`, `setInterval`, dynamic `import(`;
- every interactive picture: native buttons for every action, a keyboard path,
  a text readout, a list or table with the same states, kit buttons at least
  44 px, no drag-only control, nothing auto-playing past 5 seconds.

### Agenda 5: learner features

**C13. No stored progress in the first releases.** Lesson lists style visited
links (no storage at all). A stored "Mark as done" may be built only when all
of these hold: the privacy page in the Nirmaan repository is changed and
merged first, and the "not directed at children" line is resolved (both the
founder's); one namespaced key holding lesson slugs only; written only when
the learner presses "Mark as done"; a "Clear my progress on this device"
button; the control hidden when storage fails; pages identical without it;
nothing sent anywhere; a test that pins the key, its content and the one file
allowed to touch storage; the line "Kept only on this device. Not a record."
Dissent: student-voice wanted a done counter now; the learning UX designer
wanted the key in Wave 2. Both are kept as the design once gate G7 is met.

**C14. Glossary, A to Z, search and print.**
- Terms are defined in the lesson that introduces them (`<dfn id>`); the
  publish step gathers them into `/knowledge/glossary/`. Two different
  definitions of one term fail the generator. No hover tooltips.
- `/knowledge/a-z/` lists every live lesson and term, works with scripts off
  and with the browser's find, and a kit script filters the list in place.
  No index file, no fetch. It has its own byte ceiling; outgrowing it is
  gate G9.
- A print stylesheet (no navigation, Go deeper printed open) and a generated
  "Course notes" page per course gathering the recaps.
- All four ship with the first release.
Dissent: product-lead wanted glossary, print and search deferred; the chair
included them because none needs storage or fetch.

### Agenda 6: evidence at scale

**C15. The evidence rules are rewritten and move into the repository.** A new
`docs/KNOWLEDGE_RULES.md` holds the knowledge rules that tests and reviewers
enforce. Claims fall in two classes:
- Teaching claims (how a gate, flip-flop or lane works): each cites at least
  one free source read in full on the date shown; each lesson draws on at
  least two independent sources and follows no single source's order,
  examples or problems. Wikipedia is background only and never the only source
  for a version, date, number or company.
- Dated facts: a primary source, "as of" a date, and a review-by date. Dated
  facts are kept to a few lessons; most lessons are textbook only.
- Truth lines added: MOSFET saturation is not "fully on"; full code coverage
  does not mean no bugs; slowing the clock never fixes a hold violation; node
  names such as "7 nm" are labels, not a measured length; a fault model is not
  a defect; fault coverage and test coverage have different denominators.
- Simplified device equations and protocol descriptions are labelled as
  simplified.

**C16. One fact-check file per lesson, and a check pass per lesson.**
- `docs/knowledge-factcheck/<slug>.md`, named by slug. The thirteen existing
  files are renamed to their slugs in Wave 0.
- Each file records: every claim row with its verdict (holds, reworded,
  removed); each quiz answer as its own row; for every source its access type,
  licence if stated, and "used as: cited"; "figures and code: original"; the
  misconception; the commands and results of any run; the browser check.
- A test checks the file exists, the verdict words and the quiz rows.
- One independent check pass per lesson, by an agent that did not build it,
  reopening every source; never batched, never skipped. About 40 claim rows
  per lesson is the working ceiling; a larger lesson splits.
- The check pass also reads the lesson against its domain's trap list
  (design-architect, verification-lead, physical-design-engineer,
  dft-engineer). Device, timing, metastability and clock domain crossing
  lessons get a second, separate domain pass, recorded as an agent check.
- A lesson may cite another lesson's row as `<slug>#row`; there is no shared
  register file.
Dissent: qa-evidence wanted one shared claims register; the chair chose row
citations so no lesson PR edits a shared file.

**C17. Simulations, waveforms, code and labs.**
- A waveform presented as a circuit's behaviour comes from a recorded run of
  the lesson's own small example in Icarus Verilog or Verilator at the
  versions CI pins; a script turns the output into the page's SVG; the command,
  tool version and output hash go into the fact-check file; a test regenerates
  and compares. A picture a digital simulator cannot produce (metastability,
  analog curves) is labelled "Drawn to explain; not a simulation run".
- Every Verilog or SystemVerilog snippet is a committed file, byte-identical to
  the page, linted with `verilator --lint-only -Wall` in CI, and simulated when
  it has a bench. Class-based and UVM snippets that CI cannot compile carry
  "Illustrative; not compiled here" unless a recorded run exists.
- Every computing simulator shows a "Simplified model" line naming what it
  leaves out (delay, glitches, metastability, as the case may be).
- Every pseudo-random demo uses a fixed, shown seed.
- Labs are plain-text starter files, the exact commands and a transcript made
  by a recording script (date, tool versions, command, exit code, file hashes),
  re-run in CI and failed on drift. Each lab says what the run shows and what
  it does not. Physical design labs say in their main line that the open flow
  run is not a factory-ready check. Labs use SKY130, GF180MCU or IHP SG13G2.
  Labs wait for gate G8.
Dissent: design-architect wanted no drawn waveforms at all; the chair allowed
labelled illustrations only where no simulation can show the effect.

**C18. Source rules.**
- Cite and summarise in our own words; never copy or adapt text, figures,
  code, problem sets or quiz questions from any source. All figures are our
  own drawings made from the concept; all quiz questions are our own.
- MIT OpenCourseWare, Wikipedia, NPTEL, university notes and vendor explainers:
  link and cite only. No embedded videos.
- Standards and specifications: no clause text, tables, register maps,
  timing diagrams or state charts. Each protocol lesson says "Simplified for
  learning; the specification from its owner is the reference."
- Tutorial sites (ChipVerify, ASIC World, HDLBits) may be linked as practice,
  never cited as the source of a claim.
- Rejected because they need a login or are paid: archived Berkeley EECS 151
  terms; the Cummings SNUG papers at their current location; nanoHUB courses
  unless opened without sign-in; IEEE 1800 and 1800.2 through the IEEE GET
  Program unless a builder records it opening without any login; full PCI-SIG
  and JEDEC specifications; paid IEEE 1149.1, 1500 and 1687 texts; paywalled
  papers; Siemens Verification Academy pages behind its login; vendor tool
  documentation behind a login; any Liberty or SDC reference that needs a
  login. A free account is still a login.
- Sources a builder must confirm open without login on the date: the Arm
  AMBA specification PDFs, the IEEE GET pages, the TI boundary scan primer.
Dissent: design-architect proposed the Cummings papers and IEEE GET; the
college professor found the papers behind a login on 2026-12-07 and could not
confirm IEEE GET. The chair applied the open-sources rule.

**C19. No product lines in lessons.** The one product line on the Knowledge
home page stays; the home page is not a lesson. The VeriTriage line in
checking-a-chip is removed in Wave 0, because that page is now a lesson. A
test scans the main content of every knowledge page and allows "IP Nirmaan" or
"VeriTriage" only in the one exact home page string (generated header, footer
and page metadata excluded). Lessons never show `nirmaan` command output,
never copy from `knowledge/verification/`, never contain eval inputs or
reference answers, and never present the repository's fixtures or runs as
examples; those may serve the check pass as private references only.
Dissent: product-lead wanted both E8 lines kept as the ceiling. The chair
removed the lesson line for one uniform rule and the learner trust that
student-voice, verification-lead and brand-content argued for.

### Agenda 7: engineering for parallel work

**C20. One data file per course, course-scoped numbering with planned counts.**
- `scripts/knowledge_catalog/tracks.toml` and one
  `scripts/knowledge_catalog/<course>.toml` per course (not deployed; read with
  `tomllib`): every planned lesson with id, slug, title, tagline, level,
  prerequisites, kit components and status (`planned`, `draft`, `live`).
- The whole map below is seeded once as `planned`. Nothing planned appears on
  the site: no "coming soon" cards.
- "Lesson k of N in <course>" uses the planned count, so it does not change as
  lessons arrive. One numbering per screen: the breadcrumb ends with the lesson
  title. Previous and Next stay inside the course; the last lesson points to the
  course page and the next course. The global order survives once, as a
  "Suggested route" on the Knowledge home page.
Dissent: the software engineer proposed one catalog file; the delivery lead
proposed one file per course. The chair chose per-course files so status
changes for different courses never conflict.

**C21. Draft, then publish. The generator owns every shared file.**
- A lesson pull request adds or changes only `site/knowledge/<slug>/`,
  `docs/knowledge-factcheck/<slug>.md` and `knowledge-src/<slug>/` (simulation
  sources and run records, not deployed). A path guard test enforces this.
- A lesson whose status is `draft` is written with navigation in its own page
  only, `noindex`, a generated line saying it belongs to a course not yet
  published, not in the sitemap, linked from nowhere. Drafts pass every gate a
  live lesson passes.
- One publish pull request per course flips its lessons to `live` and
  regenerates course pages, track pages, the home page, sitemap, glossary,
  A to Z and course notes: generated regions only, never merged by hand. On a
  conflict, take `main` and run the generator again.
Dissent: the delivery lead preferred one pull request in flight per course
and named reachable drafts as a drawback; the software engineer named the same
drawback. The chair accepted reachable, fully checked, unindexed drafts because
lesson pull requests then share no file and any number can merge in any
order.

**C22. Pull request size.** Every pull request stays under 200,000 bytes,
measured before it opens. A lesson pull request holds one lesson, or two
lessons of the same course when the measured diff is at most 170,000 bytes.
A fact-check file never splits from its lesson. A change to the generated
header or footer ships per course. Whether the shell should move to a build
step is open (gate G11).
Dissent: the software engineer preferred one lesson per pull request in all
cases.

## Execution

### Agenda 8: waves, caps, definition of done

**C23. Waves and dates.**

| Wave | Dates | Content |
|---|---|---|
| 0 | 2026-12-07 to 2026-12-09 | The frame, rules, kit, tools, defect fixes, two course blueprints, the pilot lesson (list below) |
| 1 | 2026-12-09 to 2026-12-13 | Digital logic (8), publish target 2026-12-11 (R1); Clocks, flip-flops and timing (9), publish target 2026-12-13 (R2) |
| 2 | 2026-12-14 to 2026-12-20 | Writing hardware in Verilog and SystemVerilog (10), Testbenches from zero (7), Electricity for chips (7), State machines in RTL (4), Testing chips in the factory (8); first labs once G8 is met |
| 3 | 2026-12-21 to 2027-01-03 | Semiconductors (8), The MOSFET (8), CMOS circuits (9), How a processor works (8), Microarchitecture (6), Memories on a chip (5), Clock domain crossing (7), Cells and libraries (6), Logic synthesis (6) |
| 4 | 2027-01-04 to 2027-01-17 | Static timing analysis (7), SystemVerilog for verification (6), Constrained random (5), Functional coverage (5), Assertions (6), Reusable testbenches (8), Formal verification (6), Regressions, debug and triage (5), Is it done? (3), Design for test (8), Self-test, boundary scan and diagnosis (6) |
| 5 | 2027-01-18 to 2027-01-31 | Low power design (5), Floorplan, placement and clock tree (7), Routing and signal integrity (7), Physical verification (5), Open PDKs and the open flow (3), Fabrication and packaging (4), Buses on a chip (9), Chips that talk (7), IP blocks and integration (7), Careers in a chip team (6) |
| Later | not dated | Analog and mixed signal (6), Verification beyond simulation (4) |

A wave starts early when the one before it finishes. Dates are targets; a
course ships when its gates are met, not on a date.

**Wave 0, each a separate pull request under 200,000 bytes:**

| ID | Content | After |
|---|---|---|
| W0-0 | PR #590 merges, with its row 21 fixed (a quote that says PAM-4 from a free source, or the claim reworded) | none |
| W0-1 | Course frame: per-course catalog files, generator, course-scoped numbering, drafts, track pages, home page, generated sitemap, path guard, catalog tests; the 12 pages regenerated (fixes the Part k against Part i of N clash) | W0-0 |
| W0-2 | Rules: `docs/KNOWLEDGE_RULES.md`; `tests/test_knowledge_rules.py` (claim words, banned JS APIs, motion scoping over all knowledge CSS, no `infinite`, drawn SVG children, product mentions, fact-check files), with today's defects as allowlist entries; the 13 fact-check files renamed by slug; a Side work line in `docs/ROADMAP.md` | none |
| W0-3 | Kit core: `core.js`, `stepper.js`, `quiz.js`, `kit.css`, `tests/test_knowledge_kit.py`, the cache rule in `site/vercel.json` | none |
| W0-4 | Lesson template (not deployed), `knowledge_nav.py new <course> <slug>` scaffolder, lesson anatomy contract test | W0-1 |
| W0-5 | `scripts/knowledge_draw.py` (truth tables, bit rows, VCD to SVG) and the recording script for runs, with their tests | none |
| W0-6a | sand-to-wafer: belt animation scoped under `html.motion` and played once; allowlist entry removed | W0-2 |
| W0-6b | kinds-of-chips: a keyboard path for every chip in the picture | W0-2 |
| W0-6c | how-chips-get-printed: both pictures drawn in the HTML; the script only animates | W0-2 |
| W0-6d | checking-a-chip: the VeriTriage line removed (a public claim change) | W0-2 |
| W0-7 | Blueprints for Digital logic and Clocks, flip-flops and timing in `docs/knowledge-blueprints/`, and their catalog entries | W0-1 |
| W0-8 | Kit components gates, bits, wave, fsm (one pull request each) | W0-3 |
| W0-9 | Learner pages: glossary, A to Z with its filter, course notes, print stylesheet, structured data (BreadcrumbList, Course, LearningResource, free to access, no credential or rating fields) | W0-1 |
| W0-10 | Pilot lesson "Gates and truth tables" (Digital logic, lesson 3), merged as a draft | W0-4, W0-5, W0-7, gates |

Builders may draft Wave 1 lessons in their own worktrees once W0-4 and the
course blueprint have merged; no Wave 1 lesson pull request opens before the
pilot passes gate G4.

**C24. Parallelism caps.**
- At most 6 builders at once, each in its own worktree, one lesson each.
- One independent check pass per lesson, never by its builder; lessons waiting
  for a check pass never exceed the check passes available.
- At most 3 pull requests in review at once across the repository (2 when the
  review loop runs on the owner's machine with a shared state folder),
  counting the publish pull request; at most one publish pull request at a
  time.
- Full width (6 builders) only after gate G6.

**C25. Definition of done for a lesson.**
1. Its blueprint row exists: objectives, misconception, terms, quiz mapping.
2. Built from the template; the anatomy test passes; 45,000 bytes for its own
   HTML and script; its own script within 4,000 bytes or allowlisted with a
   reason; kit pieces only from the kit.
3. The picture complete with scripts off and under reduced motion; motion only
   under `html.motion`, played once.
4. Every interactive part: native buttons, keyboard path, text readout, a list
   or table of the same states.
5. Simulator states drawn at build time and checked against a reference;
   "Simplified model" line where it applies.
6. Waveforms from recorded runs; snippets committed, linted and identical to
   the page; illustrative snippets labelled.
7. Fact-check file complete; an independent check pass recorded; a domain pass
   recorded where C16 asks for one.
8. Copy rules pass (C29); no product mention.
9. A browser check recorded in the fact-check file with what ran: 390 px and
   1280 px, light and dark, reduced motion, scripts off, no console errors, no
   off-site requests.
10. `knowledge_nav.py --check`, the test suite and the dash check pass; both
    review keys pass; merged as a draft.

A course is done when all its planned lessons meet the list, a course
coherence pass has read the course in order (terms used before they are
defined, overlap, difficulty ramp) and is recorded, an accessibility run and a
360 px run are recorded, and its publish pull request has merged and every
live URL answers 200.

**C26. Gates.**

| Gate | Condition | Owner seat |
|---|---|---|
| G0 Frame | W0-1 merged; the 12 URLs unchanged and answering; one numbering per screen; `--check` passes | site-engineer |
| G1 Rules | W0-2 merged; every allowlist entry names its fix | qa-evidence (legal-compliance for the licence and claim sections, brand-content for the word list) |
| G2 Kit | W0-3 merged; budgets and cache rule tested | site-engineer |
| G3 Blueprint | A course's blueprint merged before any builder starts it | The domain seat: design-architect (Digital logic, Clocks, RTL, State machines, Microarchitecture, Memories, Clock domain crossing, How a processor works, Chip IP courses); verification-lead (Checking courses); physical-design-engineer (Electricity, Semiconductors, MOSFET, CMOS, Cells, Synthesis, Timing analysis, Low power, Building courses, Fabrication); dft-engineer (Design for test, Self-test, Testing chips in the factory); eda-tooling (Open PDKs and the open flow); product-lead (Careers) |
| G4 Pilot | The pilot merged as a draft and meets C25; budgets measured and recorded | product-lead, with site-engineer for the measurements |
| G5 Publish | A course meets the course definition of done | product-lead; qa-evidence checks every public claim |
| G6 Width | After the first parallel batch: fix rounds and plan limits reviewed before 6 builders and 3 pull requests | eda-tooling |
| G7 Progress | The founder's privacy page change merged in the Nirmaan repository and the children line resolved, then C13's conditions tested | legal-compliance (flags), site-engineer (tests) |
| G8 Labs | The founder chose a licence for starter files; the recording script merged | eda-tooling, legal-compliance |
| G9 Search | The A to Z page outgrows its ceiling: a new meeting before any fetched index | site-engineer |
| G10 Sixth tab | "Chip design" has 12 live courses: reconsider a separate tab, with a measured 360 px tab row | product-lead |
| G11 Shell | Knowledge pages reach 40: decide whether the shell moves to a build step | site-engineer |

**C27. Defects fixed first.**
1. The Part k against Part i of N clash: removed by design in W0-1.
2. sand-to-wafer's endless belt: W0-6a, the first page fix, because it breaks
   "plays once".
3. kinds-of-chips: W0-6b, because a pointer-only control fails keyboard users.
4. how-chips-get-printed: W0-6c, because its pictures are empty with scripts
   off.
5. checking-a-chip product line: W0-6d (C19).
6. PR #590 row 21: before it merges (W0-0).

### Agenda 9: naming, positioning, copy

**C28. Name and positioning.** The portal ships under "Knowledge" and the nav
label stays. No new name lands without the founder, and the pull request that
lands one says that a public name changed. Options for the founder, unchecked
for availability or trademark: keep "Knowledge"; "Chip Path"; "Chip Paath"
(paath is Hindi for lesson; needs one line of explanation); "Chip by chip".
Rejected: Academy, School, University, Institute, and any name containing
"IP Nirmaan". Line for the Knowledge home page: "Learn how chips work, are made
and are designed, one picture at a time. Free to read, no sign-up." Courses and
lessons are titled by the concept, never by a trademark ("How a fast serial
link works (PCI Express as the example)").

**C29. Copy rules, tested where a word test can work.**
- Banned as words on knowledge pages (word-boundary test, added to
  `BANNED_ON_KNOWLEDGE`): certificate, accredited, accreditation, diploma,
  masterclass, bootcamp, job-ready, industry-ready, guaranteed, bug-free,
  silicon-proven, simply, obviously, professor, faculty.
- Banned as phrases (same test): "get certified", "certified course", "course
  certificate", "course completed", "completed course", "zero to hero",
  "become a chip engineer", "job ready", "industry level", "taught by",
  "proved correct", "syllabus-approved", "earn credits", "course credits",
  "your grade", "graded", "equivalent to a degree", "degree course",
  "placement guarantee", "placement support", "get placed".
- Level labels: a test allows only "For anyone", "For students" and "For
  engineers"; "expert" never appears as a level.
- Not banned as bare words, because they are teaching terms or describe third
  parties: placement (a physical design stage), credit (credit-based flow
  control), grade (material grades such as chip-grade silicon), degree
  (temperature), certification and compliant (a standards body's own programme,
  with a dated source). Facts checked on 2026-12-07: the twelve live pages use
  "grade" five times, "placement" six, "credit" once, "certification" once and
  "simply" once; the one "simply" is reworded in W0-2.
- Checked by reviewers, not by the test: "easy" as a claim about difficulty;
  "compatible", "compliant", "conformant" or "certified" said about our own
  lessons or code; any claim that a design is correct, finished or ready for a
  factory because it simulated or because open tools reported no violations.
- Quizzes are "Check yourself", never test, exam, score or grade. No learner
  counts, testimonials, completion pages, badges or streaks.
- Generated on every knowledge page: "Free self-study notes. Not a
  qualification and not recognised by AICTE, UGC or any university." and
  "Company, product, protocol and tool names are trademarks of their owners."
- "Free" said once on a page, never "forever". Times only as "About N minutes",
  computed.
- No exam syllabus tags on pages for now; the college professor's GATE mapping
  stays in the blueprints as a coverage check.
Dissent: brand-content listed "placement", "certified", "credits" and
"degree" as banned words; the chair banned the claim phrases instead, because
the bare words are teaching terms on pages that are live today. The college professor wanted GATE section tags on
lessons; the chair kept them off pages until legal-compliance has read the
naming flags.

### Agenda 10: risks and refusals

**C30. Refused:** certificates, badges, grades, scores kept, completion pages
or completion claims; job, placement, "industry-ready" or "become an engineer
in N weeks" claims; any page presenting a meeting role as a person or a
teacher; copied or traced figures, slides, questions or code; sources behind
a login; a browser Verilog runner presented as a simulator; numbers dressed as
real process data (every number is cited or labelled "teaching model, not a
real process"); process recipes for advanced nodes; screenshots of commercial
tools and tool benchmarks; placeholder lesson cards; edits to `nirmaan.css`,
`site.js` or `hero.js` (they change in the Nirmaan repository first); more
than 3 pull requests in review; a fact-check file split from its page; a
lesson merged without its check pass. A lesson found teaching a trap wrongly
is taken down, then fixed.

Risks named: scope growing faster than check passes (C16 and C24 cap it);
wrong engineering content seen by the engineers the landing page addresses
(domain passes, take-down rule); the site reading as an education site (one
teaser on the landing page at most); dated facts going stale (review-by
dates); review queue contention with product work (the cap of 3; product pull
requests are not held without the founder's word).

**C31. Side work, not a milestone.** The portal is side work that supports the
product's credibility; it gets a Side work line in `docs/ROADMAP.md`, no
milestone number. No analytics script, no cookies. Success is counted from
records: lessons live with every gate met, corrections found after merge
(target zero), recorded accessibility and budget runs.

## For the founder

1. The portal's public name (C28). The council recommends shipping under
   "Knowledge" meanwhile.
2. Privacy page (Nirmaan repository): "not directed at children" sits beside a
   live kid-level course today; the page lists storage for the theme only.
   Stored progress (C13) needs both changed first.
3. Terms (Nirmaan repository): line 155 calls IP Nirmaan an open-source
   project, which is out of date; line 146 would need an educational content
   line (simplified, may contain errors, provided as is).
4. A licence for lesson code and lab starter files, and whether teachers may
   reuse the notes in class (C17, G8).
5. Legal counsel, if wanted (spending): the NonCommercial and ShareAlike terms
   should adaptation ever be proposed; "University" and AICTE or UGC naming;
   children's provisions under the DPDP Act and consent for storage; the
   trademark guidelines of USB-IF, PCI-SIG, Arm and RISC-V International for
   titles; the export-control scope of process content.
6. Whether to verify Search Console through DNS (an account; it adds nothing to
   pages).

## Curriculum map

Levels: A = for anyone, S = for students, E = for engineers. "Start with"
names an existing explainer the course page links first. Counts are planned
lessons.

### Start

**Chips for everyone** (A, 12, live; URLs unchanged)
- How chips work: Inside a chip; Many kinds of chips
- Making chips: Sand to wafer; India: sand to chips; How chips get printed; Wafer to chip
- Chip IP: What is chip IP; How chips talk to each other
- Chip design: Idea to tape-out; Checking a chip
- Who makes what: The chip business map; India's chip companies

### Track 1: How chips work

1. **Electricity for chips** (A/S, 7): Charge, voltage and current; Resistance and Ohm's law; Capacitors store charge; RC charging: why every wire is slow; Power and energy: where the heat comes from; A signal is a voltage: analog and digital; Noise, and why digital uses margins.
2. **Digital logic** (S, 8, R1): Bits, binary and hex; Negative numbers: two's complement; Gates and truth tables; Boolean algebra and De Morgan's laws; Simplifying with K-maps; Multiplexers, decoders and encoders; Adders: half, full and ripple carry; Comparators and a tiny ALU.
3. **Clocks, flip-flops and timing** (S, 9, R2): Why circuits need memory; Latches; Flip-flops: the edge matters; The clock; Delay and glitches; Setup time and hold time; How fast can it run? The critical path; Registers, counters and shift registers; State machines: Moore and Mealy.
4. **Semiconductors** (S, 8): Why silicon: crystals and bonds; Energy bands in one picture; Electrons and holes; Doping: n-type and p-type; Drift and diffusion; The pn junction and its depletion region; The diode under bias; Direct and indirect band gap.
5. **The MOSFET** (S, 8): The MOS capacitor; Threshold voltage and inversion; The transistor as a switch; Linear region and saturation; The I-V curves; PMOS, the mirror twin; Shrinking transistors: short channels and leakage; Beyond flat transistors: FinFET and gate-all-around.
6. **CMOS circuits** (S, 9): The CMOS inverter; The transfer curve and noise margins; NAND, NOR and complex gates; Pull-up and pull-down networks; Pass transistors: strong and weak levels; Sizing: why PMOS is wider; Delay: a resistor charging a capacitor; Where the power goes: dynamic and leakage; Memory cells: SRAM 6T and DRAM 1T1C.
7. **How a processor works** (S, 8): Instructions and the instruction set (RISC-V as the example); The datapath; The control unit; Single-cycle execution; Pipelining; Hazards and forwarding; Caches and the memory hierarchy; Interrupts and buses.
8. Later: **Analog and mixed signal** (E, 6): Amplifiers and biasing; Current mirrors; Differential pairs; Op-amps; ADCs and DACs; PLLs and clocks.

### Track 2: Making chips

1. **Fabrication and packaging** (S, 4): Front end and back end of line; Lithography in numbers; Packaging: wire bond and flip chip; 2.5D, 3D and chiplets.
2. **Testing chips in the factory** (A/S, 8; start with Wafer to chip): Built right, or designed right? Testing is not verification; How a defect looks to a tester: fault models; Wafer probe and the wafer map; Yield: why big chips fail more often; Final test, burn-in and the bathtub curve; Binning: hard bins, soft bins, speed bins; Test quality: coverage, escapes and defect level; Known good die: testing chiplets before stacking.

### Track 3: Chip IP

1. **Buses on a chip** (S/E, 9): Managers, subordinates and the address map; A simple bus (APB as the example); Overlapping phases (AHB as the example); Five channels (AXI as the example); Bursts and the 4 KB rule; IDs and ordering; Register blocks on a light bus (AXI4-Lite as the example); Streams (AXI-Stream as the example); Interconnects and bridges.
2. **Chips that talk** (S, 7; start with How chips talk to each other): What is in a system on a chip; Memory maps; Interrupts and DMA; Slow serial links: UART, SPI and I2C; Fast serial links: lanes, encoding and CRC (PCI Express as the example); Memory interfaces (DDR in one picture); Chiplet links (UCIe as the example).
3. **IP blocks and integration** (S/E, 7; start with What is chip IP): Soft, firm and hard IP; What is in an IP delivery; A peripheral end to end; Clocks, resets and the address map at integration; Constraints that travel with the IP; Power domains in brief; Judging IP quality.

### Track 4: Chip design

Designing
1. **Writing hardware in Verilog and SystemVerilog** (S, 10): RTL is hardware, not a program; Modules, ports and hierarchy; Combinational logic and the accidental latch; Sequential logic: blocking and nonblocking; Resets; Widths, signedness and X; Parameters and generate; What synthesis ignores; Seeing your design: a first testbench and waveform; Lint and coding style.
2. **State machines in RTL** (S, 4): Coding a state machine; State encoding: binary, one-hot, Gray; Worked example: a sequence detector; Worked example: a serial receiver.
3. **Microarchitecture** (S/E, 6): Datapath and control; The valid/ready handshake; Backpressure and the skid buffer; Pipelining your own RTL; Sharing: arbiters; Power and area trade-offs.
4. **Memories on a chip** (S/E, 5): Register files and SRAM macros; Synchronous RAM in RTL; Ports and banks; The synchronous FIFO; Memory errors and ECC.
5. **Clock domain crossing** (E, 7): Two clocks, two worlds; Metastability and the two-flop synchronizer; Crossing one bit; Crossing many bits; The asynchronous FIFO; Reset crossings and the reset synchronizer; Why simulation misses crossing bugs.

Checking (start with Checking a chip)
6. **Testbenches from zero** (S, 7): What a simulator does: time, events and delta cycles; Your first testbench; Self-checking tests and reference models; Driving at the right time: races and clocking blocks; The verification plan; Reading waveforms; X and Z in simulation.
7. **SystemVerilog for verification** (S/E, 6): 2-state and 4-state types; Classes and transaction objects; Interfaces and virtual interfaces; Processes: fork, join and mailboxes; Queues and associative arrays for scoreboards; Testbenches in Python with cocotb.
8. **Constrained random** (E, 5): Why random; Constraints and the solver; Seeds and repeatable runs; dist, soft and inline constraints; When randomize fails.
9. **Functional coverage** (E, 5): Code coverage: line, branch, toggle, state; Covergroups, coverpoints and bins; Crosses and holes; When coverage samples; Coverage closure and waivers.
10. **Assertions** (E, 6): Immediate and concurrent assertions; Sequences, delays and implication; Vacuous passes; Sampled values: $rose, $fell, $stable, $past; Resets and disable iff; Assert, assume, cover.
11. **Reusable testbenches (UVM)** (E, 8): Why a methodology: the layered testbench; Sequences, sequencer and driver; Monitors, analysis ports and scoreboards; Phases and objections; Factory and configuration database; Register models; Verification IP; Reading a UVM log.
12. **Formal verification** (E, 6): All inputs at once: states and reachability; Bounded model checking and counterexamples; Full proofs: induction and helper invariants; Assumptions and over-constraint; Equivalence checking; Where formal fits on a real chip.
13. **Regressions, debug and triage** (E, 5): Building a regression; Merging coverage and ranking tests; Triage: signatures and buckets; Debug to the first cause; Flaky and unrepeatable failures.
14. **Is it done?** (E, 3): The plan as the agreement; Completion criteria and their evidence; Bug curves and what flat means.
15. Later: **Verification beyond simulation** (E, 4): Gate-level simulation; Low-power verification; Clock domain crossing checks; Emulation and FPGA prototypes.

Building (start with Idea to tape-out)
16. **Cells and libraries** (S/E, 6): What a standard cell is; One cell, five views; Characterisation: delay tables; Corners: process, voltage, temperature; The special cells; Memories and other macros.
17. **Logic synthesis** (S/E, 6): From RTL to gates; Logic optimisation; Technology mapping; Constraints are the contract (SDC); Reading a synthesis report; Equivalence checking after synthesis.
18. **Static timing analysis** (E, 7): Why static: paths, not test inputs; Setup and hold, two checks; Arrival, required and slack; Skew, jitter and uncertainty; Wires: parasitics and extraction; Many corners, many modes; Fixing a failing path.
19. **Low power design** (E, 5): Clock gating; Power gating, isolation and retention; Multi-threshold cells; Voltage and frequency scaling; Power intent files (UPF) in one picture.
20. **Design for test: scan and ATPG** (S/E, 8): Controllability and observability; The scan flip-flop and the scan chain; Scan design rules; Finding a test: ATPG with D and D-bar; Fault simulation, fault coverage and test coverage; At-speed test; Scan across clock domains: lockup latches; Test compression.
21. **Self-test, boundary scan and diagnosis** (E, 6): Memory BIST with March tests; Memory repair; Logic BIST: LFSR patterns and MISR signatures; Boundary scan and the JTAG TAP; Wrapping cores (IEEE 1500 and 1687); Diagnosis: from failing bits to a suspect net.
22. **Floorplan, placement and clock tree** (E, 7): Die, core, rows and utilisation; Pins and macros; The power grid; Global placement; Legalisation and detailed placement; Timing and congestion aware placement; Why the clock needs a tree.
23. **Routing and signal integrity** (E, 7): Metal layers and vias; Global routing and congestion; Detailed routing; The antenna effect; Fill and density; IR drop and electromigration; Crosstalk.
24. **Physical verification and handing off to the factory** (E, 5): Design rules; DRC; LVS; Extraction and final timing with real wires; The files the factory gets.
25. **Open PDKs and the open flow** (S/E, 3): What is in a PDK; Three open PDKs side by side; The open RTL-to-GDS flow.

### Track 5: Who makes what

1. **Careers in a chip team** (A/S, 6): Roles in a chip team; What a design engineer does; What a verification engineer does; What a physical design engineer does; What DFT and post-silicon validation engineers do; Free tools you can install. No salary, demand or hiring claims.

Totals: 37 courses and 241 lessons planned through Wave 5, plus 2 later courses
(10 lessons) and the 12 live lessons.

Labs (C17, after G8), one pull request each: gates truth table and full adder
(Digital logic); counter with a self-checking bench and a planted width bug
found by lint (Verilog); the same bench on two simulators and a cocotb FIFO test
(Testbenches); bounded check finding a FIFO bug and an induction proof with
cover (Formal); generic synthesis, synthesis to a SKY130 library and an
equivalence check (Synthesis); one-corner timing on that netlist (Timing
analysis); a counter through the open flow on sky130hd, DRC and LVS against the
open decks, and a KLayout tour (Building courses); a hand-written 3-flop scan
chain (Design for test).

## Dissent, in one place

- student-voice: tracks by job role; Verilog and timing analysis in R1; stored
  progress now; Go deeper open; more questions per lesson.
- college professor: seven tracks; GATE tags on pages; a second domain reader
  for every device and timing lesson (granted for device, timing,
  metastability and crossing lessons).
- course developer: nested lesson URLs; no third reading level (met by C5's
  form).
- verification-lead and dft-engineer: existing explainers as lesson 0 of their
  courses.
- design-architect: no drawn waveforms at all; about 8 KB per engine; the
  Cummings papers and IEEE GET as sources; a broader first release.
- motion graphics engineer: one kit file of about 16 KB.
- software engineer: one catalog file; one lesson per pull request.
- delivery lead: one pull request in flight per course; no reachable drafts.
- product-lead: both E8 lines kept; glossary, print and search deferred.
- brand-content: "placement", "certified", "credits" and "degree" banned as words.
- qa-evidence: a shared claims register.
- learning UX designer: the progress key in Wave 2.
- physical-design-engineer, dft-engineer, verification-lead, eda-tooling:
  first lessons or labs from their own areas in R1.

A key is an agent review. Nothing in this record is a person's approval, a
release of a design, or a claim that a design is ready to be made in silicon.

## Addendum (2026-12-07): quoting sources in fact-check files

The fact-check files quote their sources word for word in the "Where in the
source" column, as the section 3 template asks ("the quoted words"). The
merged pilot, `docs/knowledge-factcheck/gates-and-truth-tables.md`, quotes S2
(MIT OpenCourseWare 6.004, licence CC BY-NC-SA 4.0) word for word in 13 rows,
and three Wave 1 drafts not yet in any pull request (dl-01
bits-binary-and-hex, cft-02 latches, cft-04 clock-signal) do the same with MIT
OpenCourseWare sources. This addendum sets a house rule for quoting in the
files under `docs/knowledge-factcheck/` and `docs/knowledge-blueprints/`, and
rules on the pilot, the drafts and what stays with the founder.

Ruling, in short:

- **Quote only open sources** (decision A1). In fact-check files and
  blueprints, words are quoted only from sources whose stated licence allows
  reuse with attribution (CC BY, CC BY-SA, CC0, public domain). Every other
  source, MIT OpenCourseWare included, gets a locator and our own paraphrase,
  with at most one phrase of six words. The rule rests on no exception to
  copyright and on no reading of "NonCommercial".
- **The template, NOTICE and a test change with it** (decision A2).
- **The pilot is reworded, and its check pass gets a dated addendum** (decision
  A3). Verdicts do not change.
- **Drafts comply before their first pull request** (decision A4), and the
  twelve "Chips for everyone" files are brought under the rule file by file.
- **Counsel and the quotes already in public history stay with the founder**
  (decision A5). The chair recommends no counsel now and no history rewrite.

### Who decided what

- The council decided A1 to A4 and the recommendations in A5. The founder can
  overrule any of it.
- One seat gave a round 1 position: legal-compliance, which read the
  Creative Commons BY-NC-SA 4.0 legal code, the MIT OpenCourseWare terms of
  use and what it could open of section 52 of the Indian Copyright Act 1957.
  The chair read that position, this record, `docs/KNOWLEDGE_RULES.md`, the
  fact-check template, the test, LICENSE, NOTICE, the pilot file on `main` at
  4520914d and the three drafts' fact-check files. No other seat was asked.
  Where the chair went beyond the position, the decision says so.
- Reserved for the founder and not decided here: engaging legal counsel
  (spending), and whether quotes already in public git history are accepted
  (A5).
- Nothing here is legal advice or a legal clearance. The legal-compliance seat
  is an agent and its review is an agent review.

### Decisions

**A1. The quoting rule.** Added at the end of `docs/KNOWLEDGE_RULES.md`
section 6, "Sources", with this text:

```markdown
- **Quoting in fact-check files and blueprints.** The bullets above are about
  lesson pages, which quote no source at all. The bullets from here to the end
  of this section cover every file under `docs/knowledge-factcheck/` and
  `docs/knowledge-blueprints/`, where a source's words may appear only as
  evidence and only as these bullets allow. Each source is in one of two
  classes, by the licence its own page states on the date it was read:
  - **Open for reuse:** CC BY, CC BY-SA, CC0 or a public domain notice.
    Wikipedia is in this class (background only, section 1). An arXiv paper
    is in it only when its own arXiv page names one of these licences.
  - **Not open for reuse:** every other source. This covers any NonCommercial
    or NoDerivatives licence (MIT OpenCourseWare is CC BY-NC-SA 4.0), a
    licence recorded as "not stated" (university notes, handouts and papers),
    "all rights reserved" (company and vendor pages, annual reports and
    filings), an arXiv paper under arXiv's own licence, and standards and
    specifications. A licence that cannot be read on the date counts as not
    stated.
- **From an open source**, a claim row may quote the source's words
  unchanged: at most 80 words from one source in one row, and at most 800
  words from one source in one file. Quote only the words that carry the
  claim.
- **From a source not open for reuse**, a claim row never quotes a sentence.
  It gives a locator a reader can follow (section heading, slide number or
  page number) and says in our own words what the source states there. A
  locator may include one phrase of at most six consecutive words of the
  source in quotation marks, only where it is needed to find the passage or
  to show the source's own term. Each row has at most one such phrase, and
  each file at most 60 such words from one source. Standards and
  specifications get the locator only, never their words.
- Technical terms, names and symbols used in our own sentences are not
  quotations. A constant or formula stated as a fact (2^n rows, a
  resistivity) is recorded as the source gives it, with its locator.
- When an open source supports the same claim, the row quotes the open source
  and gives the other a locator.
- **Never copied, from any source, into any file:** figures, diagrams,
  photographs, tables, slide layouts, code, pseudo-code, waveforms, register
  maps, exercises, problem sets, worked examples with their numbers, and quiz
  questions or their answers.
- **Attribution.** Each Sources line names the author or authors, the title,
  the publisher, the date or "undated", the copyright notice as shown, the
  URL, the licence as stated (with the licence's URL for a Creative Commons
  licence) and either "used as: cited, quoted" (open sources) or "used as:
  cited, not quoted". Any change made to quoted words (straight apostrophes,
  typeset maths written as text, a cut marked "...") is listed once under the
  Sources list.
- Every fact-check file carries this line under its Sources list: "Quoted
  words belong to their authors and stay under the licence named for their
  source; this repository's LICENSE does not cover them." NOTICE carries one
  standing entry saying the same for `docs/knowledge-factcheck/` and
  `docs/knowledge-blueprints/`.
- A source whose terms forbid reading or ingestion by AI or language models
  without permission is not cited (OpenStax, 2026-12-07). No model is trained
  on any source.
- The check pass confirms that every quote is unchanged, comes from an open
  source and is within the limits, and that every row citing a source not open
  for reuse paraphrases it with a locator.
- The twelve "Chips for everyone" files predate these bullets and are brought
  under them file by file (council record 2026-12-07, addendum on quoting); a
  change to one of them meanwhile follows them. On a request from a rights
  holder, the quoted words are removed from the current file at once.
```

The text is the legal-compliance seat's, with four amendments by the chair,
which no position proposed: the opening sentence that scopes "Cite, never
copy" and "link and cite only" to lesson pages, so the section reads as one
rule; company pages and filings named in the "not open" class; the bullet that
technical terms and stated formulas are not quotations, with "to show the
source's own term" as a second reason for the six-word phrase; and the last
bullet on the twelve older files and on a rights holder's request. The
six-word phrase stays: a check pass reopens every source (C16), so the file
needs to locate the passage, not reproduce it.

**A2. Matching changes, in the same pull request as A1.**
- `scripts/knowledge_templates/factcheck.md` and the section 3 template block:
  each Sources line becomes "Licence: {as stated, or not stated} {licence URL,
  for Creative Commons}. Copyright notice: {as shown, or none shown}; used as:
  {cited, quoted | cited, not quoted}." The "Where in the source" cells say
  "{locator; then the quoted words (open source) or our paraphrase (section
  6)}" in place of "the quoted words" (chair's amendment: the template must
  not ask for what the rule forbids). The carve-out line goes under the
  Sources list. "used as" stays lowercase, so the existing test's search for
  "used as: cited" holds unchanged.
- Section 3's bullet on what every source records names the two "used as"
  forms, the copyright notice and the licence URL.
- NOTICE: one standing entry for quoted third-party words in the two folders,
  in the words of A1.
- `tests/test_knowledge_rules.py`, for every lesson after the first course
  (chair's amendment: the seat left all tests for later): each Sources line
  says "used as: cited, quoted" or "used as: cited, not quoted"; a source whose
  licence reads NonCommercial, NC, NoDerivatives, ND, "not stated" or "all
  rights reserved" says "cited, not quoted"; the carve-out line is present; and
  a claim row whose sources are all not open for reuse holds no quoted run
  longer than six words. Section 10's table gains the row. A test that counts
  quoted words per source (the 80, 800 and 60 word limits) waits until rows tag
  which source each quote comes from; reviewers check those limits until then.

**A3. The pilot follow-up.** In
`docs/knowledge-factcheck/gates-and-truth-tables.md`, the S2 words in rows 1,
2, 12 to 18, 20, 23, 25 and 36 become a locator plus our paraphrase (row 18 may
keep one phrase of at most six words). S1 and S3 quotes stay. S2's Sources line
says "used as: cited, not quoted"; S1's and S3's say "used as: cited, quoted"
with the CC BY licence URL their footer links to. The carve-out line is added.
The note on S2's typeset 2^N goes, since no S2 words remain. The check pass
line and the Date line are not edited; a dated line is added under the check
pass line: "Check pass addendum (YYYY-MM-DD): rows 1, 2, 12 to 18, 20, 23, 25
and 36: S2 reworded to locator plus paraphrase under the quoting rule
(KNOWLEDGE_RULES.md section 6); S2 reopened by an agent that did not reword
it; verdicts unchanged." It lands in the same pull request as A1 and A2, so the
new test is strict from its first run on the one lesson it covers today. The
lesson page quotes nothing and does not change.

**A4. Drafts comply before their first pull request.** Yes, from their first
pull request.
- dl-01 bits-binary-and-hex, cft-02 latches and cft-04 clock-signal are
  reworded before their branches are first pushed, so the quotes never reach
  GitHub. dl-01's recorded check pass keeps its words and gains a dated
  addendum line as in A3; latches and clock-signal are reworded before their
  check passes run, so the check pass covers the final form.
- The Wave 2 blueprints still in drafting follow A1 before their pull requests
  open, as does every lesson and blueprint begun after this addendum.
- These lesson pull requests open after the A1 pull request merges, within
  the cap on pull requests in review (C24).
- The twelve "Chips for everyone" files quote company pages, filings and
  vendor explainers word for word. They are brought under A1 one file per
  pull request, each a fact-check-only change with a dated check pass
  addendum and no change to its page, after an inventory of the rows
  affected. They do not hold up Wave 1 or Wave 2. A fact-check-only change
  does not split a file from its page (C30): the file stays with its page.
  This extension is the chair's; the seat's position covered the pilot only.

**A5. What stays with the founder, and the chair's recommendation.**
1. Engaging legal counsel (spending), needed only for anything looser than
   A1: word-for-word quotes from NonCommercial, "not stated" or "all rights
   reserved" sources on the strength of fair dealing in India or fair use in
   the United States, and which law applies. Recommendation: do not engage
   counsel for this now. A1 needs no exception to hold, and a six-word phrase
   is enough for the dated facts in the company files. If counsel is engaged
   for item 5 of "For the founder", add this question to the same brief.
   Item 5 gains this line.

   The line added to item 5 of "For the founder": "Also, if counsel is
   engaged: whether word-for-word quotes from NonCommercial, "not stated" or
   "all rights reserved" sources in the fact-check files and blueprints may
   rest on fair dealing in India or fair use in the United States; which law
   governs quotes in this repository; and whether six-word phrases and source
   terms from all rights reserved sources need any footing (addendum on
   quoting, A5)."
2. Accepting the quotes that remain in public git history: the pilot's S2
   quotes on `main` before the A3 change and in the pull request #604 diff, and
   the twelve older files' quotes until each is reworded. Recommendation:
   accept, and do not rewrite public history. The quotes are short, attributed
   and factual; a rewrite of `main` would break every open branch and worktree
   and would not remove the pull request views GitHub keeps. If a rights holder
   asks, the current file is changed at once (A1) and the founder decides then
   whether to ask GitHub to purge history.
3. Unchanged: the licence for lesson code and notes (item 4 of "For the
   founder") stays with the founder.

None of A5 holds up A1 to A4. The A1 pull request changes NOTICE, so it is in
the licence and third-party founder class and goes to the Founder Proxy after
key 2; it involves no spending, contract or sending.

### Gates

| Gate | Condition | Owner |
|---|---|---|
| QR1 Rule | A1's text in section 6 word for word; sections 3 and 10 updated; no em or en dash | legal-compliance |
| QR2 Template | The fact-check template and the section 3 block carry A2's Sources line, "Where in the source" wording and carve-out line | product-lead |
| QR3 Notice | NOTICE carries the standing entry for the two folders | legal-compliance |
| QR4 Test | The A2 test runs on every later lesson and fails on a seeded file that quotes a not-open source in full | qa-evidence |
| QR5 Pilot | A3 done in the A1 pull request; every reworded row checked against S2 by an agent that did not reword it; verdicts unchanged; the dated addendum line present and the old check pass line untouched | qa-evidence |
| QR6 Drafts | dl-01, cft-02 and cft-04 comply before first push; dl-01 carries its dated addendum; none opens before the A1 pull request merges | product-lead |
| QR7 Blueprints | Each Wave 2 blueprint checked against A1 before its pull request opens | legal-compliance |
| QR8 Older files | An inventory of the twelve files' rows that quote a source not open for reuse, then one fact-check-only pull request per file | legal-compliance |
| QR9 Founder | "For the founder" item 5 gains A5's counsel line; A5 item 2 sent to the founder with the recommendation | chair |

### Dissent and confidence

- No seat dissented; one seat was asked.
- legal-compliance's own confidence, kept with the rule: high that relying on
  the NonCommercial grant is unsafe for a company repository; high that
  ShareAlike does not attach to unchanged quotes; high that A1 needs no
  exception to hold; medium on how Indian fair dealing would treat the pilot,
  which is for counsel, because the seat could not open the current official
  text of section 52. Which law applies is open.
- The chair's note on that last point: the six-word phrase rests on short
  phrases and terms carrying no protected expression, a narrower footing than
  any exception but still a reading, not a clearance. Counsel, if engaged,
  should be asked about it too.
- The reading that the MIT OpenCourseWare terms on AI training do not reach
  builders reading and citing pages is an agent reading of those terms,
  recorded as a fact about what was read, not as a clearance.

A key is an agent review. Nothing in this addendum is a person's approval or
legal advice.

## Addendum (2026-12-07): the founder's decisions on speed

The founder, in session, 2026-12-07, asked how to speed up merges ("bypass
review? manual merging?"). The orchestrator proposed four changes and advised
against bypassing review or merging by hand: the keys had caught a source no
one could check (#592), a citation of a record not yet merged (#593) and a
banned phrase spreading into new public pages (#601). The founder: "yes to 1
and 2, do all four". The direction is the founder's. This addendum records
what it changes.

1. **No up-to-date requirement before a merge.** `main`'s ruleset drops
   "require branches to be up to date before merging". A pull request no longer
   re-runs CI and both keys only because another one merged first; CI still
   runs on `main` after every merge. The ruleset itself is the record of the
   setting; the founder applies it.
2. **C24, third item: at most 5 pull requests in review at once** across the
   repository (was 3). The review loop's own width does not change: three
   workers and three model slots (council record 2026-11-19, addendum
   2026-11-24). A pull request waiting for CI holds no slot, so five open keep
   the three slots busy. The other C24 items stand.
3. **Bigger pull requests** within the 200,000-byte diff limit, so finished
   pieces of one kind share one review.
4. **A CI fast path** for pull requests that change only docs and the site:
   `docs/TEST_CI_HARDENING.md`, section 11. Every required check still runs and
   says which path it took.

The two keys stay on every pull request, and the Founder Proxy on founder-class
ones. Nothing here bypasses a review or merges by hand.

## Addendum (2026-12-07): the founder's deadline decisions

The founder, in session, 2026-12-07, set a deadline: the knowledge courses
must be published before 2026-12-10. The orchestrator asked four questions,
and the founder answered "yes to all". The founder took these decisions
directly; they were not made in a council meeting, and the council adds
nothing to them here. This addendum records each decision, what it replaces,
and when the third ends. It does not repeat the earlier addendum on speed
(PR #606).

1. **"Require branches up to date" is off.** The founder turns off "require
   branches to be up to date before merging" on the ruleset of `main`
   (25313563). The founder applies it on GitHub; this is the record of the
   founder's decision. It replaces that setting of the ruleset.
2. **Gate G6 is waived.** Six lesson builders may run now, without waiting for
   the first batch to be reviewed. Every lesson still gets its own independent
   check pass, never by its builder (C24 is unchanged on that), and a domain
   pass where its row requires one (C16). It replaces G6 and C24's last item
   ("Full width (6 builders) only after gate G6").
3. **Wider review until 2026-12-10 inclusive.** The review loop steps 5 pull
   requests at once instead of 3, with 5 model slots (`parallel_reviews` 5 in
   `scripts/pr_loop.py`, `model_cap` 5 in `scripts/pr_review.py`), and up to
   10 knowledge pull requests may be in review at once. It replaces gate LW1
   of council record 2026-11-19-parallel-keys.md (at most 3 of either), for
   which that record has an addendum of the same date, and C24's cap on pull
   requests in review. After 2026-12-10 both return to their earlier values,
   by a follow-up pull request: the loop to 3 pull requests and 3 model
   slots, and the cap to C24's (3 as C24 states it, or the value the earlier
   addendum on speed (PR #606) sets, if that has merged). Where the loop
   shares a state folder with the Nirmaan loop, its `model_cap` stays 2
   (`docs/REVIEW_MECHANISM.md`, step 1 of "How reviewers run").
4. **Each lesson is published when it passes its checks.** A lesson is
   published once it passes its own checks (C25), instead of gate G5
   publishing a whole course at once. A course appears on its tab as soon as
   one of its lessons is published, and its lessons not yet published show as
   coming soon. It replaces G5 and the ruling's "one serial publish change per
   course makes the course public". The change to `scripts/knowledge_nav.py`
   is its own pull request; this addendum records only the decision.

The two review keys stay on every pull request, and the Founder Proxy on
founder-class ones. Every other decision and gate of this record stands. The
founder's word in session is not a review on GitHub: nothing here says the
founder approved or reviewed the code of any pull request, and no time saving
is recorded here.
