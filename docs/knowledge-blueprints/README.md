# Course blueprints

A blueprint is the plan for one Knowledge course, written before any lesson of
that course is built. It fixes what each lesson teaches and how a learner shows
they learned it, so that several builders can write lessons of one course in
parallel without overlapping, contradicting each other, or using a word before
the lesson that defines it. The council set this up on 2026-12-07
(`council/records/2026-12-07-knowledge-courses.md`, C8, C16, C20, C23 W0-7,
C25 item 1 and C26 gate G3). The page rules every lesson follows are in
`docs/KNOWLEDGE_RULES.md`; a blueprint never changes them.

One file per course: `docs/knowledge-blueprints/<course-slug>.md`, named by the
course slug in `scripts/knowledge_catalog/`.

## Gate G3: the blueprint merges first

A course's blueprint is merged before any builder starts a lesson of that
course (C26, G3). A builder may draft in a worktree once the blueprint and the
lesson template have merged; no lesson pull request opens before that. The
gate is held by the course's domain seat:

| Courses | Owner seat |
|---|---|
| Digital logic; Clocks, flip-flops and timing; Writing hardware in Verilog and SystemVerilog; State machines in RTL; Microarchitecture; Memories on a chip; Clock domain crossing; How a processor works; the Chip IP courses | design-architect |
| The Checking courses | verification-lead |
| Electricity for chips; Semiconductors; The MOSFET; CMOS circuits; Cells and libraries; Logic synthesis; Static timing analysis; Low power design; the Building courses; Fabrication and packaging | physical-design-engineer |
| Design for test; Self-test, boundary scan and diagnosis; Testing chips in the factory | dft-engineer |
| Open PDKs and the open flow | eda-tooling |
| Careers in a chip team | product-lead |

A seat is an agent role. Its reading of a blueprint is an agent check, never a
person's approval.

## What a blueprint holds

At the top, for the whole course:

- **Course outcomes**: what a learner can do after the course, in observable
  verbs. The catalog's `outcomes` string follows "You will be able to ".
- **Who it is for and "Before this"**: the level ("For students" for these two
  courses) and what to know first, naming only live lessons as links.
- **Suggested order and prerequisite graph**: the lessons in course order and,
  for each, the lessons it needs. An edge never points forward in the suggested
  route (the catalog test fails if it does, C6).
- **Total time**: a target. The page shows "About N minutes", computed from the
  word count (drawn tables left out, `docs/KNOWLEDGE_RULES.md`), never typed.
- **Whole-course check**: the plan for the course page's 10 questions with
  worked answers (C8).
- **Coverage check**: which lessons cover which topics of a public syllabus.
  For engineering courses this is the GATE EC and EE syllabus. It is a planning
  check only and never appears on a page (C29).
- **Sources**: every source the lesson rows cite, with its URL, how it was
  opened, its access and its licence, and the sources that could not be opened.

Each course file also records its **gaps**: syllabus topics it does not
cover, and the drawers its pictures need that do not exist yet.

Then **one row per lesson**, in course order. A row is a short section with
these fields, in this order:

| Field | What it holds |
|---|---|
| id, slug, title, tagline, level | The catalog values. The slug is short, lowercase, hyphens only, and unique across tracks, courses and lessons (C3). |
| Prerequisites | Lesson ids, all earlier in the suggested route. |
| Objectives | 2 or 3, numbered O1 to O3, each starting with one of the observable verbs trace, predict, compute or explain (not "convert", "read" or "understand"). |
| Misconception | The one wrong idea the lesson exists to fix. It goes into the lesson's fact-check file (C16). |
| Warm-up | One retrieval question, from lesson 3 of the course on. It retrieves from a direct or transitive prerequisite of the lesson, never from a lesson the learner may not have taken. |
| Central picture | What the picture shows, the player that shows it (`stepper`, `wave` or `fsm`; a `wave` or `fsm` picture is in predict mode, site/README.md "Knowledge kit"), and its "predict, then press Next" moment. |
| Drawn by | The `knowledge_draw.py` subcommand that draws the central picture (existing: `truth-table`, `bits`, `wave`, `folder`; `gate` and `fsm` do not exist yet and are "needs drawer"), or "needs drawer: <name>" when the drawer does not exist yet. A lesson whose picture needs a missing drawer does not start until that drawer merges in its own pull request (C9, C10). |
| Kit | Components used, only from those that exist: `stepper`, `quiz`, `gates`, `bits`, `wave`, `fsm` (C11, Wave 0). |
| Stops | 3 to 6, one heading each, and one worked example with numbers. |
| Try it | The one thing the learner changes. |
| Check yourself | 4 to 6 questions with answers, each mapped to an objective; at least one on the misconception, one from two lessons back in the suggested route. The two-lessons-back question follows the route (across a course boundary where needed) and is tied to that earlier lesson's objective: a documented exception to "each question tied to an objective of this lesson" (C8). "Two lessons back" is counted on the suggested route restricted to this course and the courses its "Before this" line names. Where that lands on a lesson with no objectives (a dated facts lesson) or one the learner may not have taken, the row retrieves from a prerequisite lesson instead and says so: a documented exception, read by the owner seat at G3. |
| Terms | Words the lesson defines with `<dfn>`. A term is defined in one lesson only. |
| Recorded run | Whether a waveform on the page needs a recorded Icarus Verilog or Verilator run (C17), and of what. Sources of runs live in `knowledge-src/<slug>/`. |
| Simplified model | The line a computing picture shows about what it leaves out (C17). |
| Go deeper | What the closed engineer-level fold covers. Nothing a Check yourself question tests lives only here (C5). |
| Sources | 2 to 4 free sources, read in full without a login, by id from the course's source list. |
| Passes | The check pass every lesson gets, and whether C16 asks for a second domain pass (timing, metastability, device and clock domain crossing lessons). |

Numbers in worked examples are our own. Where they look like real delays they
are labelled "teaching model, not a real process" on the page.

## The catalog block

Each blueprint ends with a fenced TOML block: the proposed course file for
`scripts/knowledge_catalog/<course>.toml`, with every lesson's slug, title,
tagline, level, prerequisites, kit and status `"planned"`. It is applied to the
catalog in a separate change after the course frame (W0-1) merges; the block in
the blueprint is a proposal, and the catalog file is the record.

## Changing a blueprint

A blueprint changes by a pull request to its file, read by its owner seat. A
builder who finds a row wrong (an objective that cannot be tested, a missing
source, a term defined twice) raises it against the blueprint before the lesson
merges, and the lesson follows the blueprint as merged. Changes to a published
course's lesson list also change its catalog file in the same pull request.
