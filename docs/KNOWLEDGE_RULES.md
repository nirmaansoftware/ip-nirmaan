# Knowledge rules

The rules every page under `site/knowledge/` follows: lessons, course pages,
track pages and the Knowledge home page. They replace the evidence rules the
first explainers were built under (E1 to E12, 2026-12-06) and were set by the
council on 2026-12-07 (`council/records/2026-12-07-knowledge-courses.md`,
C10, C12, C15 to C19, C29 and C30). Tests enforce what a test can check
(`tests/test_knowledge_rules.py`, section 10); reviewers check the rest.

A rule here is changed by a council decision, never by a lesson's pull
request. Site structure (URLs, shell, navigation, budgets) is in
`site/README.md`.

## 1. Two kinds of claims

Every sentence that states a fact is a claim, and so is every number, every
quiz answer, every stored simulator state and every label on a picture.

**Teaching claims** say how something works: how a gate, a flip-flop or a lane
behaves. Each one cites at least one free source read in full on the date
shown. Each lesson draws on at least two independent sources and follows no
single source's order, examples or problems. Wikipedia is background only: it
is never the only source for a version, a date, a number or a company.

**Dated facts** can go out of date: a company, a share, a plant, a version of a
standard. Each one needs a primary source, an "as of" date in the visible text
(tables and share lines also carry `data-asof="YYYY-MM"`), and a review-by date
in the fact-check file. Dated facts are kept to a few lessons; most lessons are
textbook only.

Carried over from the first rules:

- No number without a source read on the date shown. Without one, say it in
  words or leave it out.
- Shares only as "{Firm} estimated {Company}'s share of {metric} at about
  {N}% in {period}", with the metric, the period, the link and `data-asof`.
  Never a share from memory.
- No currency amounts: no market sizes, prices or royalty rates.
- Names in plain text: no logos, no brand colours, no ranking words (leader,
  leading, best, top as a rank, dominant, world-class, cutting-edge,
  revolutionary). A uniqueness fact is allowed with a source and a date.
- No mergers, acquisitions, ownership changes, bids, lawsuits or sanctions
  unless read on a free primary source and dated; the default is to leave them
  out.
- Chemistry: balanced equations, conditions as "about", each with a source, in
  Go deeper only.
- Security blocks are described as "security blocks, for example a root of
  trust that checks the chip starts up safely"; no cipher names.
- Numbers that look like process data are cited, or labelled "teaching model,
  not a real process". No process recipes for advanced nodes.
- Simplified device equations and protocol descriptions say that they are
  simplified.

## 2. Truth lines

Builders keep these, and the check pass reads every lesson against them:

- A bounded formal check that finds no counterexample within N steps is not a
  proof; a full proof needs induction.
- The RISC-V instruction set is open and free to use; RISC-V cores are not
  automatically free.
- "IP" here means design files plus a licence, not a patent. A hard IP block is
  laid out for one foundry process.
- A MOSFET in saturation is not "fully on".
- Full code coverage does not mean no bugs.
- Slowing the clock never fixes a hold violation.
- Node names such as "7 nm" are labels, not a measured length.
- A fault model is not a defect. Fault coverage and test coverage have
  different denominators.
- The verification effort figure appears only as "about half of project time,
  according to the {year} Wilson Research Group functional verification study"
  when that number was read on a free page; otherwise "a large share of the
  work".

## 3. One fact-check file per lesson

Every lesson has `docs/knowledge-factcheck/<slug>.md`, named by the lesson's
slug, never by date. The file travels with its lesson in the same pull request
and is never split from it. A lesson may cite another lesson's row as
`<slug>#<row>`; there is no shared register file.

```
# Fact check: {Title} (/knowledge/{slug}/)

Date: YYYY-MM-DD. Written by the builder (agent). Check pass by {role} (agent check), YYYY-MM-DD.

Misconception: the one wrong idea this lesson exists to fix.
Figures and code: original. Drawn from the concept; nothing traced or copied.

## Sources

- S1: {author or authors}, {title}, {publisher}, {date}, {URL}. Access: free, no login, read on YYYY-MM-DD. Licence: {as stated, or not stated} {licence URL, for Creative Commons}. Copyright notice: {as shown, or none shown}; used as: {cited, quoted | cited, not quoted}.

Quoted words belong to their authors and stay under the licence named for their source; this repository's LICENSE does not cover them.

## Claims

| # | Claim as on the page | Source | Where in the source | Verdict |
|---|---|---|---|---|
| 1 | ... | S1 | {locator; then the quoted words (open source) or our paraphrase (section 6)} | holds |
| 9 | Check yourself Q1: {question}: {correct answer} | S2 | ... | holds |

Runs: {command}, {tool and version}, exit code, output hash (for every recorded run).
Check pass: {role} (agent), YYYY-MM-DD, every source reopened; {what changed}.
Domain pass: {role} (agent), YYYY-MM-DD (where section 4 asks for one).
Browser check: 390 px and 1280 px, light and dark, reduced motion, scripts off, console, requests.
Review by: YYYY-MM-DD (lessons with dated facts).
```

- A verdict is `holds`, `reworded` or `removed`, followed by what changed and
  why. Files of the first twelve explainers also use `kept`, their word for
  `holds`.
- Each quiz answer is its own row, whose claim starts `Check yourself Q<n>:`.
- Every source records its access type, its licence as stated (with the
  licence's URL for a Creative Commons licence), its copyright notice as shown,
  and one of the two "used as" forms: "used as: cited, quoted" (a source open
  for reuse) or "used as: cited, not quoted" (section 6).
- No wording that says a person approved, signed or verified the work: a check
  is an agent check, never a person's approval. The test lists the phrases.
- About 40 claim rows is the working ceiling; a larger lesson splits.

The twelve "Chips for everyone" files predate this format. They were renamed
to their slugs on 2026-12-07 with their content unchanged (the dates inside
them are the dates of their checks); two main-line files were moved into the
files of their pages.

## 4. Check passes

- One independent check pass per lesson, by an agent that did not build it,
  reopening every source. Never batched, never skipped. Lessons waiting for a
  check pass never exceed the check passes available.
- The check pass also reads the lesson against its domain's trap list (design,
  verification, physical design, design for test).
- Device, timing, metastability and clock domain crossing lessons get a second,
  separate domain pass, recorded as an agent check.
- A lesson found teaching a trap wrongly is taken down, then fixed.

## 5. Simulations, waveforms, code and labs

- **Drawn at build time.** Every picture is complete in the HTML with scripts
  off and under reduced motion. Truth tables, bit rows, waveforms,
  cross-sections and state diagrams are drawn by `scripts/knowledge_draw.py`
  from small data. Every state a learner can reach is in the HTML; scripts only
  move a cursor, toggle classes or show the next stored state. Sliders move in
  fixed steps whose values are stored in the page.
- **Reference tests.** Stored simulator states are compared with an independent
  reference in a test (exhaustive for small truth tables, known vectors
  otherwise). A component that computes at run time lands with a test that
  runs it against the Python reference.
- **"Simplified model".** Every computing simulator shows a "Simplified model"
  line naming what it leaves out (delay, glitches, metastability, as the case
  may be). Every pseudo-random demo uses a fixed seed, shown on the page.
- **Waveforms from recorded runs.** A waveform presented as a circuit's
  behaviour comes from a recorded run of the lesson's own small example in
  Icarus Verilog or Verilator at the versions CI pins. A script turns the
  output into the page's SVG; the command, tool version and output hash go in
  the fact-check file; a test regenerates and compares. A picture no digital
  simulator can produce (metastability, analog curves) is labelled "Drawn to
  explain; not a simulation run".
- **Snippets linted.** Every Verilog or SystemVerilog snippet is a committed
  file, byte-identical to the page, linted with `verilator --lint-only -Wall`
  in CI, and simulated when it has a bench. Class-based and UVM snippets that
  CI cannot compile say "Illustrative; not compiled here" unless a recorded run
  exists.
- **Labs** are plain-text starter files, the exact commands and a transcript
  made by the recording script (date, tool versions, command, exit code, file
  hashes), re-run in CI and failed on drift. Each says what the run shows and
  what it does not. Physical design labs say in their main line that an open
  flow run is not a factory-ready check. Labs use SKY130, GF180MCU or IHP
  SG13G2, and wait for a licence for starter files (council gate G8).
- Lessons never show `nirmaan` command output, never copy from
  `knowledge/verification/`, never contain eval inputs or reference answers,
  and never present this repository's fixtures or runs as examples. Those may
  serve a check pass as private references only.

## 6. Sources

- **Cite, never copy.** Summarise in our own words. Never copy or adapt text,
  figures, code, problem sets or quiz questions from any source. All figures
  are our own drawings made from the concept; all quiz questions are our own.
- MIT OpenCourseWare, Wikipedia, NPTEL, university notes and vendor explainers:
  link and cite only. No embedded videos.
- Standards and specifications: no clause text, tables, register maps, timing
  diagrams or state charts. Each protocol lesson says "Simplified for
  learning; the specification from its owner is the reference."
- Tutorial sites (ChipVerify, ASIC World, HDLBits) may be linked as practice,
  never cited as the source of a claim.
- **Login-gated or paid sources are rejected**, and a free account is still a
  login: archived Berkeley EECS 151 terms; the Cummings SNUG papers at their
  current location; nanoHUB courses unless opened without sign-in; IEEE 1800
  and 1800.2 through the IEEE GET Program unless a builder records it opening
  without any login; full PCI-SIG and JEDEC specifications; paid IEEE 1149.1,
  1500 and 1687 texts; paywalled papers; Siemens Verification Academy pages
  behind its login; vendor tool documentation behind a login; any Liberty or
  SDC reference that needs a login.
- A builder confirms, on the date, that these open without a login before
  citing them: the Arm AMBA specification PDFs, the IEEE GET pages, the TI
  boundary scan primer.
- A site that refuses automated reading is not worked around: use another
  source or leave the claim out, and say so in the fact-check file.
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

## 7. Product mentions

Knowledge pages are a public good, never a funnel. In a page's own content
(its `<main>`, without the generated regions), "IP Nirmaan" and "VeriTriage"
appear only in:

- the one line on the Knowledge home page: "IP Nirmaan is an early
  semiconductor IP project. These notes are for anyone curious about chips.";
- the affiliation line beside a Who makes it table: "IP Nirmaan is not
  affiliated with any company named here, and naming one is not an
  endorsement." (a disclaimer, not a product line).

The generated header, footer and page metadata are outside this rule. No
lesson hints that a tool can do what it teaches. Never on a knowledge page:
customers or partners of IP Nirmaan, accuracy or speed numbers, "AI verifies",
"AI designs chips", "designs chips", "proved correct", comparisons with a named
company, prices.

## 8. Copy rules and levels

- **Claim words**, banned as whole words on every knowledge page: certificate,
  accredited, accreditation, diploma, masterclass, bootcamp, job-ready,
  industry-ready, guaranteed, bug-free, silicon-proven, simply, obviously,
  professor, faculty.
- **Claim phrases**, banned the same way: "get certified", "certified course",
  "course certificate", "course completed", "completed course", "zero to
  hero", "become a chip engineer", "job ready", "industry level", "taught by",
  "proved correct", "syllabus-approved", "earn credits", "course credits",
  "your grade", "graded", "equivalent to a degree", "degree course",
  "placement guarantee", "placement support", "get placed".
- Not banned as bare words, because they are teaching terms or describe third
  parties: placement (a physical design stage), credit (credit-based flow
  control), grade (chip-grade silicon), degree (temperature), certification
  and compliant (a standards body's own programme, with a dated source).
- **Checked by reviewers:** "easy" as a claim about difficulty; "compatible",
  "compliant", "conformant" or "certified" said about our own lessons or code;
  any claim that a design is correct, finished or ready for a factory because
  it simulated or because open tools reported no violations.
- **Levels** describe the reader, never a rank: "For anyone", "For students",
  "For engineers", plus a "Before this" line. Never Beginner, Intermediate,
  Advanced or Expert. "Chips for everyone" keeps its kid-level main line and
  Go deeper; every other lesson has "In one line" (one plain sentence a class
  10 student can read), a main body at first-year engineering student level,
  and "Go deeper" at working-engineer level, closed by default. Anything a
  "Check yourself" question tests is in the main body.
- Quizzes are "Check yourself", never test, exam, score or grade. No score
  shown or kept, no timer. No learner counts, testimonials, completion pages,
  badges or streaks.
- Generated on every knowledge page: "Free self-study notes. Not a
  qualification and not recognised by AICTE, UGC or any university." and
  "Company, product, protocol and tool names are trademarks of their owners."
- "Free" said once on a page, never "forever". Times only as "About N
  minutes", computed from the word count. The count leaves out generated
  navigation, pictures, scripts, sources and drawn tables (class `kd-table`,
  from `knowledge_draw.py`); a table a person wrote counts.
- Titles name the concept, never a trademark: "How a fast serial link works
  (PCI Express as the example)". No exam syllabus tags on pages.
- The council's roles are agents. No page presents one as a person, a teacher
  or a faculty member.
- No em or en dashes.

## 9. Pictures, motion and scripts

- Every animation and transition rule in knowledge CSS (page styles,
  `explainer.css` and the kit) is scoped under `html.motion`, which the shared
  bootstrap sets only when scripts run and the reader has not asked for reduced
  motion. Nothing runs forever (no `infinite`); motion plays once.
- Only `transform` and `opacity` animate in new work.
- Every `svg[role=img]` has its drawn children in the HTML.
- Every interactive picture has native buttons for every action, a keyboard
  path, a text readout, a list or table with the same states, kit buttons at
  least 44 px, no drag-only control, and nothing auto-playing past 5 seconds.
  Nothing that only a pointer can reach is styled as clickable.
- Banned in knowledge JavaScript: `fetch`, `XMLHttpRequest`, `WebSocket`,
  `sendBeacon`, `localStorage`, `sessionStorage`, `indexedDB`,
  `document.cookie`, `Math.random`, `crypto.getRandomValues`, `Date`, `eval`,
  `new Function`, `setInterval`, dynamic `import(`, `document.write`. The one
  exception is the shared theme bootstrap, which reads the theme choice and is
  pinned byte for byte by a test.
- No stored progress, no analytics script, no cookies.

## 10. What the tests check

`tests/test_knowledge_rules.py`:

| Rule | Test |
|---|---|
| Section 8 claim words and phrases (word boundary; generated regions excluded) | `test_knowledge_pages_make_no_qualification_or_outcome_claims` |
| Section 8 levels | `test_level_labels_describe_the_reader_never_a_rank` |
| Section 9 banned APIs; the bootstrap pinned | `test_knowledge_scripts_use_no_banned_api`, `test_the_shared_theme_bootstrap_is_one_pinned_script` |
| Section 9 motion scope and no `infinite` | `test_every_animation_and_transition_is_scoped_under_html_motion`, `test_nothing_animates_forever` |
| Section 9 drawn pictures and pointer-only controls | `test_every_svg_img_is_drawn_in_the_html`, `test_nothing_clickable_is_pointer_only` |
| Section 7 product mentions | `test_lessons_never_mention_the_product`, `test_the_home_page_keeps_its_one_product_line` |
| Section 3 files, names, verdicts and items | `test_every_lesson_has_its_fact_check_file`, `test_fact_check_files_are_named_by_slug`, `test_later_lessons_record_the_c16_items` |
| Section 6 quoting, for lessons after the first course: each Sources line has a "used as" form; a NonCommercial, NoDerivatives, "not stated" or "all rights reserved" source is "cited, not quoted"; the carve-out line; no quoted run over six words in a row whose sources are all not open for reuse (the 80, 800 and 60 word limits are checked by reviewers) | `test_later_lessons_follow_the_quoting_rule`, `test_the_quoting_check_passes_a_seeded_good_file`, `test_the_quoting_check_fails_a_full_quote_from_a_closed_source` |

A page is a lesson when it has a `#sources` section. Known defects on the
pages live today sit in the test's `ALLOWLIST`, each naming the Wave 0 pull
request that fixes it (W0-6a to W0-6d). The list only shrinks: when a defect is
fixed, its entry fails the test until the same pull request removes it. A new
entry needs a council decision.
