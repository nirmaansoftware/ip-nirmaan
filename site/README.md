# ip.nirmaan.online

The IP Nirmaan landing page, built from `docs/LANDING_PAGE_BRIEF.md`, and the
knowledge section at `/knowledge/`.

Three files, self-hosted fonts and icons; no build step, no dependencies, no tracking, and no third-party requests:

| File | Role |
|---|---|
| `index.html` | All content. Every number and every line of the plan is in the HTML, so the page is complete without JavaScript. |
| `stats.json` | The numbers on the stat tiles, generated at release by `scripts/status.py --release`. |
| `nirmaan.css`, `site.js`, `hero.js` | **nirmaan.online's own files, copied unchanged** (`nirmaansoftware/Nirmaan`: `styles.css`, `site.js`, `hero.js`). They give this site the same tokens, type, nav, phone menu, theme toggle, buttons, section heads, cards, hero and falling-blocks N, scroll scene engine, closing band, footer and phone dock, so the two sites cannot drift. Change them there first, then copy them here. |

**Vendored source commit:** `nirmaansoftware/Nirmaan` `bac3965b2d98388df7cb29a34e95992c86140ec0` (`website/src/static/`). `tests/test_landing_site.py` pins each copy's SHA-256 to that commit, so a change of even one byte fails CI. To sync: change Nirmaan first, copy the three files unchanged from the new commit, then update this line and the pins together.
| `styles.css` | Only IP Nirmaan's own components: the plan terminal, the assurance ladder, the machine inside the scene, the organization numbers, the constitution articles, the VeriTriage graph and the status columns. It uses nirmaan.css's tokens and type, never its own. |
| `motion.js` | Plays those components (terminal, ladder, counters, graph). It only animates toward what the HTML already says. |
| `assets/fonts/`, `assets/motion/` | The self-hosted fonts (with their OFL licenses) and the page-transition masks, at the same paths as on nirmaan.online. `baloo2.woff2` and `nunito.woff2` (latin subset) are the knowledge explainers' own type. |
| `knowledge/index.html` | The knowledge overview: the topic tab bar (`.ktabs`, in `styles.css`) and one `product-card` per topic hub, on the same shell as `404.html` (nirmaan.online's nav, menu, page head, footer and dock). |
| `knowledge/<hub>/index.html` | One page per topic tab (Making chips, Chip IP, ...): the same shell and tab bar, one `product-card` per explainer. |
| `knowledge/<slug>/` | One illustrated explainer each: `index.html` plus its script, in their own look (Baloo 2 and Nunito, from `knowledge/explainer-fonts.css`), not the shared components. |
| `knowledge/explainer.css` | The explainers' shared look: tokens, base rules scoped to `body.explainer`, the Go deeper, Who makes it, sources and footer components, and the navigation components that `scripts/knowledge_nav.py` writes. IP-only; never a copy of a nirmaan.css component. |

## Knowledge section

Illustrated explainers on how chips are made, designed and sold. The main line
is written for a curious kid; a closed "Go deeper" layer per section holds the
chemistry, the exact terms and the companies, for grown-ups and engineers.
Every page meets this site's rules: fonts self-hosted, no third-party
requests, and no inline script except the theme bootstrap every page shares
(so the CSP needs no new hash).

Topics are tabs, and each tab is a page of its own (a hub). Explainer URLs stay
flat, so a page never moves when topics change.

| Tab (hub) | Explainers, in reading order |
|---|---|
| How chips work (`/knowledge/how-chips-work/`) | Part 1 `/knowledge/inside-a-chip/` |
| Making chips (`/knowledge/making-chips/`) | Part 1 `/knowledge/sand-to-wafer/` (the founder's artifact "Sand to Silicon Wafer"), Part 2 `/knowledge/india-sand-to-chips/` (the founder's artifact "India Sand to Chips"), Part 3 `/knowledge/how-chips-get-printed/` |
| Chip IP (`/knowledge/chip-ip/`) | Part 1 `/knowledge/what-is-chip-ip/` |
| Chip design (`/knowledge/designing-chips/`) | Part 1 `/knowledge/idea-to-tape-out/`, Part 2 `/knowledge/checking-a-chip/` |
| Who makes what (`/knowledge/who-makes-what/`) | Part 1 `/knowledge/chip-business-map/` |

Facts on these pages follow the knowledge evidence rules: every number has a
free source read on the date shown in the page's "Sources and dates" list;
company names are plain text, alphabetical, with no ranking words; market
shares appear only as a named firm's dated estimate, with a link; no prices or
currency amounts. Each page's claims and sources are listed in
`docs/knowledge-factcheck/`.

To add an explainer: put it in `knowledge/<slug>/index.html` with its script
beside it (start from an existing new-style page: `<body class="explainer ...">`
and `explainer.css`), add its card to its hub, a URL to `sitemap.xml`, and a
fact-check file. Then add it to `PATH` in `scripts/knowledge_nav.py` and run
`python3 scripts/knowledge_nav.py`: it writes the navigation into every knowledge
page (the skip link and topic tabs at the top of each explainer, the "Jump to a
stop" list under its hero, the Previous and Next pager at the end of every
explainer, hub and the overview, the prefetch of the next page, and the folded
Sources count). To add a topic: a hub page from an existing one, its tab in the
tab bar of every hub and the overview (the same markup everywhere), its card on
the overview, and its entry in `TOPICS`. The tests check that every explainer
sits in exactly one hub, that the tab bar matches everywhere, that the generated
navigation is in step with the script (`--check`) and follows the hubs' order,
the explainer contract (sources, dates), the 45 KB page budget, and that no
ranking or hype words appear.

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
| 13 | Color contrast | PASS: Lighthouse accessibility 100 (before the `bac3965` sync; see the note below for the sync) |
| 14 | Mobile responsiveness | PASS: checked at a true 390 px viewport |
| 15 | Custom 404 page | PASS: `404.html` (Vercel serves it with status 404) |
| 16 | Broken links | PASS: every link on the live page returns 200 |
| 17 | Form validation | N/A: no forms |
| 18 | Spam protection | N/A: no forms |
| 19 | Analytics | None, per the brief ("no tracking"). Open for the owner to revisit |
| 20 | Single clear CTA | PASS: "Talk to us" (nirmaan.online contact page). The page links nowhere on GitHub, by the owner's decision |

Shared-layer sync from Nirmaan `bac3965` (Nirmaan #110, 2026-10-18). What the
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
  `docs/knowledge-factcheck/2026-12-06-parts-1-2-main-lines.md`; two of the founder's lines have none and are flagged there.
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
- **Facts:** every claim on the explainer has a row in `docs/knowledge-factcheck/2026-12-06-inside-a-chip.md`.

## Deploying

Deploy on Vercel as its own project with **Root Directory** set to `site`
(`vercel.json` here adds the security headers, including a Report-Only
Content-Security-Policy whose inline-script hashes `tests/test_landing_site.py`
checks; there is no build step). Add
`ip.nirmaan.online` as the project's domain, then a CNAME record for `ip` on
`nirmaan.online` pointing at `cname.vercel-dns.com`. After it is live, re-run
item 12 and add the URL to `pyproject.toml` and the README (see `docs/ROADMAP.md`).
