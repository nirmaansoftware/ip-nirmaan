"""Knowledge navigation, written from the catalog into every knowledge page.

    python3 scripts/knowledge_nav.py          # write the navigation into site/knowledge/
    python3 scripts/knowledge_nav.py --check  # exit 1 if any page differs from what it would write
    git diff --name-only origin/main... | python3 scripts/knowledge_nav.py guard  # a lesson PR's paths
    python3 scripts/knowledge_nav.py new <course> <slug>  # start a planned lesson from the template

From the catalog (scripts/knowledge_catalog/, council record 2026-12-07 C20) this writes, between
`<!-- knav:NAME -->` markers, every lesson's shell, tabs, breadcrumb, "Lesson k of N in <course>" (N is the
planned count), jump list, notes lines and in-course pager, and in a lesson built from the template its kit tags,
"Before this" line and "Words in this lesson" list; the track and home cards, the Suggested route,
the course pages and site/sitemap.xml. A lesson is published when its catalog row says `status = "live"`,
and a course is live once one of its lessons is (the founder's decision of 2026-12-07, an addendum to the
council record): its page lists every lesson in order, those not yet live as plain "coming soon" text. A
lesson folder not "live" in the catalog is a draft: noindex, its own navigation only, linked from nowhere (C21).
"""
from __future__ import annotations

import datetime
import html
import json
import re
import sys
import tomllib
from dataclasses import dataclass, field, replace
from pathlib import Path

SITE = Path(__file__).resolve().parent.parent / "site"
KNOWLEDGE = SITE / "knowledge"
CATALOG = Path(__file__).resolve().parent / "knowledge_catalog"
TEMPLATES = Path(__file__).resolve().parent / "knowledge_templates"  # C8, C25: lesson, fact-check file, source README
KIT_VERSION = "v1"  # C9: the kit folder every page names
PLACEHOLDER = re.compile(r"\{\{fill:|<!-- example:")  # what a builder replaces or deletes in a scaffolded lesson
SITE_URL = "https://ip.nirmaan.online"
LEVELS = {"A": "For anyone", "S": "For students", "E": "For engineers"}  # C5, C29
COURSE_LEVELS = {"A", "S", "E", "A/S", "S/E"}
STATUSES = ("planned", "draft", "live")
RESERVED = {"kit", "glossary", "a-z", "notes"}  # C3
SLUG = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*")
WORDS_PER_MINUTE = 200
NOTES = ("Free self-study notes. Not a qualification and not recognised by AICTE, UGC or any university.",
         "Company, product, protocol and tool names are trademarks of their owners.")  # C29
HOME = ("/knowledge/", "Knowledge home", "Every track and course.")
HOME_TAB = "Start"  # the first tab, the Knowledge home
HERO = '<header class="band hero">'


@dataclass(frozen=True)
class Lesson:
    id: str
    slug: str
    title: str
    level: str
    status: str
    course: str
    number: int
    tagline: str = ""
    prerequisites: tuple = ()
    kit: tuple = ()
    module: str = ""  # a heading on the course page; in a Start course, the track that lists the lesson
    summary: str = ""
    glyph: str = ""

    @property
    def url(self) -> str:
        return url(self.slug)


@dataclass(frozen=True)
class Course:
    slug: str
    title: str
    level: str
    track: str  # "" for a course under Start
    lessons: tuple
    tagline: str = ""
    outcomes: str = ""
    start_with: str = ""

    @property
    def published(self) -> bool:  # live once one lesson is (founder's decision 2026-12-07, replacing C7's whole course)
        return any(lesson.status == "live" for lesson in self.lessons)

    @property
    def live(self) -> list:
        return [lesson for lesson in self.lessons if lesson.status == "live"]


@dataclass(frozen=True)
class Track:
    slug: str
    label: str
    tagline: str
    glyph: str
    groups: tuple  # (heading or "", course slugs)


@dataclass
class Catalog:
    start: tuple
    tracks: tuple
    courses: dict  # slug: Course, in suggested-route order
    problems: list = field(default_factory=list)

    @property
    def lessons(self) -> list[Lesson]:
        return [lesson for course in self.courses.values() for lesson in course.lessons]


def slugify(title: str) -> str:
    """A lesson's default slug: its title less any "(... as the example)"."""
    return re.sub(r"[^a-z0-9]+", "-", re.sub(r"\s*\([^)]*\)", "", title).lower().replace("'", "")).strip("-")


def load_catalog(folder: Path | None = None) -> Catalog:
    """A <course>.toml has title, level ("A", "S", "E", "A/S", "S/E"), tagline and outcomes once published,
    start_with, and lessons: id and title, with slug, level and status defaulting to slugify(title), the
    course's first level and "planned", and tagline, prerequisites, kit, module, summary, glyph if known."""
    folder = folder or CATALOG
    data = tomllib.loads((folder / "tracks.toml").read_text(encoding="utf-8"))
    tracks = tuple(Track(t["slug"], t["label"], t["tagline"], t.get("glyph", ""),
                         tuple((g.get("name", ""), tuple(g["courses"])) for g in t.get("groups", []))
                         or (("", tuple(t.get("courses", []))),)) for t in data["tracks"])
    placed = [(c, "") for c in data.get("start", [])] + [(c, t.slug) for t in tracks for _, cs in t.groups for c in cs]
    files = {p.stem for p in folder.glob("*.toml")} - {"tracks"}
    names = [c for c, _ in placed]
    cat = Catalog(tuple(data.get("start", [])), tracks, {})
    cat.problems += [f"tracks.toml: course {c} is placed twice" for c in sorted({c for c in names if names.count(c) > 1})]
    cat.problems += [f"{c}.toml: not placed in tracks.toml" for c in sorted(files - set(names))]
    for slug, track in placed:
        if slug not in files:
            cat.problems.append(f"tracks.toml: course {slug} has no file {slug}.toml")
            continue
        raw = tomllib.loads((folder / f"{slug}.toml").read_text(encoding="utf-8"))
        lessons = []
        for n, item in enumerate(raw.get("lessons", []), 1):
            if not all(isinstance(item.get(k), str) for k in ("id", "title")):
                cat.problems.append(f"{slug}.toml: lesson {n} needs an id and a title")
                continue
            lessons.append(Lesson(item["id"], item.get("slug", slugify(item["title"])), item["title"],
                                  item.get("level", raw.get("level", "")[:1]), item.get("status", "planned"), slug, n,
                                  item.get("tagline", ""), tuple(item.get("prerequisites", [])),
                                  tuple(item.get("kit", [])), item.get("module", ""), item.get("summary", ""),
                                  item.get("glyph", "")))
        cat.courses[slug] = Course(slug, raw.get("title", ""), raw.get("level", ""), track, tuple(lessons),
                                   raw.get("tagline", ""), raw.get("outcomes", ""), raw.get("start_with", ""))
    cat.problems += schema_problems(cat)
    return cat


def schema_problems(cat: Catalog) -> list[str]:
    problems, seen, ids = [], {}, set()
    for kind, slug in ([("track", t.slug) for t in cat.tracks] + [("course", c) for c in cat.courses]
                       + [("lesson", lesson.slug) for lesson in cat.lessons]):
        if not SLUG.fullmatch(slug) or slug in RESERVED:
            problems.append(f"{kind} slug {slug!r} is not allowed")
        if slug in seen:
            problems.append(f"slug {slug} is both a {seen[slug]} and a {kind}")
        seen.setdefault(slug, kind)
    order = {lesson.id: i for i, lesson in enumerate(cat.lessons)}
    for course in cat.courses.values():
        at = f"{course.slug}.toml"
        if not course.title or course.level not in COURSE_LEVELS:
            problems.append(f"{at}: needs a title and a level in {sorted(COURSE_LEVELS)}")
        if course.track and not 3 <= len(course.lessons) <= 10:
            problems.append(f"{at}: a course has 3 to 10 lessons (C1)")
        if course.start_with and course.start_with not in {x.slug for x in cat.lessons}:
            problems.append(f"{at}: start_with {course.start_with} is not a lesson")
        if course.published and not (course.tagline and course.outcomes):
            problems.append(f"{at}: a published course needs a tagline and outcomes")
        for lesson in course.lessons:
            if lesson.id in ids:
                problems.append(f"{at}: {lesson.id}: id used twice")
            ids.add(lesson.id)
            if lesson.status not in STATUSES:
                problems.append(f"{at}: {lesson.id}: status {lesson.status!r} is not one of {STATUSES}")
            if lesson.level not in LEVELS:
                problems.append(f"{at}: {lesson.id}: level {lesson.level!r} is not one of {sorted(LEVELS)}")
            if lesson.status == "live" and not lesson.tagline:
                problems.append(f"{at}: {lesson.id}: a live lesson needs a tagline")
            if not course.track and lesson.module not in {t.slug for t in cat.tracks}:
                problems.append(f"{at}: {lesson.id}: a Start course lesson names its track as module")
            for pre in lesson.prerequisites:  # C6
                if order.get(pre, len(order)) >= order[lesson.id]:
                    problems.append(f"{at}: {lesson.id}: prerequisite {pre} is not an earlier lesson in the route")
    return problems


def state(lesson: Lesson) -> str:
    """live; draft (a page, but the lesson is not yet live); or planned (no page)."""
    if lesson.status == "planned" and (KNOWLEDGE / lesson.slug / "index.html").is_file():
        return "draft"
    return lesson.status


def site_problems(cat: Catalog) -> list[str]:
    allowed = {t.slug for t in cat.tracks} | {c.slug for c in published(cat)} | {x.slug for x in cat.lessons}
    problems = [f"site/knowledge/{p.parent.name}/ is not a track, a published course or a catalog lesson"
                for p in sorted(KNOWLEDGE.glob("*/index.html")) if p.parent.name not in allowed | set(LEARNER)]
    problems += [f"site/knowledge/{NOTES_DIR}/{p.parent.name}/ is not a published course"
                 for p in sorted((KNOWLEDGE / NOTES_DIR).glob("*/index.html")) if p.parent.name not in allowed]
    problems += [f"{x.course}.toml: {x.id}: kit component {c} is not in site/knowledge/kit/{KIT_VERSION}/"
                 for x in cat.lessons if state(x) != "planned" for c in x.kit
                 if not (KNOWLEDGE / "kit" / KIT_VERSION / f"{c}.js").is_file()]
    return problems + [f"{x.course}.toml: {x.id} is {x.status} but has no page" for x in cat.lessons
                       if x.status != "planned" and not (KNOWLEDGE / x.slug / "index.html").is_file()]


def lesson_pr_problems(paths: list[str], cat: Catalog | None = None) -> list[str]:
    """C21, C22: a lesson pull request changes only its lessons' own files, for one lesson or two of one course."""
    lessons = {x.slug: x for x in (cat or load_catalog()).lessons}
    problems, slugs = [], set()
    for path in paths:
        m = re.fullmatch(r"site/knowledge/([^/]+)/.+|docs/knowledge-factcheck/([^/]+)\.md|knowledge-src/([^/]+)/.+", path)
        slug = next((g for g in m.groups() if g), None) if m else None
        if slug not in lessons:
            problems.append(f"{path}: not a file of a catalog lesson")
        slugs |= {slug} & set(lessons)
    if len(slugs) > 2:
        problems.append(f"{len(slugs)} lessons in one pull request; the most is two (C22)")
    if len({lessons[s].course for s in slugs}) > 1:
        problems.append("lessons from more than one course (C22)")
    return problems


def url(slug: str) -> str:
    return f"/knowledge/{slug}/"


def block(name: str, body: str) -> str:
    return f"<!-- knav:{name} -->\n{body}\n<!-- /knav:{name} -->"


def put(page: str, name: str, body: str, anchor: str, before: bool) -> str:
    """Replace the marked block, or insert it next to the first `anchor` the first time."""
    new = block(name, body)
    pattern = re.compile(rf"<!-- knav:{name} -->.*?<!-- /knav:{name} -->", re.S)
    if pattern.search(page):
        return pattern.sub(lambda _: new, page, count=1)
    i = page.index(anchor)
    if not before:
        i += len(anchor)
        return page[:i] + "\n" + new + page[i:]
    return page[:i] + new + "\n" + page[i:]


def pager_link(kind: str, href: str, label: str, name: str, teaser: str, cls: str) -> str:
    return (f'<a class="{cls}__link {cls}__{kind}" href="{href}" rel="{kind}">'
            f'<span class="{cls}__dir">{html.escape(label)}</span>'
            f'<b class="{cls}__name">{html.escape(name)}</b>'
            f'<span class="{cls}__teaser">{html.escape(teaser)}</span></a>')


def fill(page: str, name: str, body: str) -> str:
    if f"<!-- knav:{name} -->" not in page:
        raise SystemExit(f"no <!-- knav:{name} --> markers")
    return put(page, name, body, "", before=True)


def esc(text: str) -> str:
    return html.escape(text, quote=False)


def published(cat: Catalog) -> list[Course]:
    return [c for c in cat.courses.values() if c.published]


def track_of(cat: Catalog, lesson: Lesson) -> Track:
    slug = cat.courses[lesson.course].track or lesson.module
    return next(t for t in cat.tracks if t.slug == slug)


def next_course(cat: Catalog, course: Course) -> Course | None:
    route = published(cat)
    return route[route.index(course) + 1] if route.index(course) + 1 < len(route) else None


def minutes(lesson: Lesson) -> int:
    """Reading time from the page's own words: no generated region, picture, drawn table (class
    ``kd-table``, written by knowledge_draw.py), script or sources. A table a person wrote counts."""
    page = (KNOWLEDGE / lesson.slug / "index.html").read_text(encoding="utf-8")
    return reading_minutes(page[page.index("<main"):page.index("</main>")])


def reading_minutes(main: str) -> int:
    main = re.sub(r"<!-- knav:(\w+) -->.*?<!-- /knav:\1 -->|<(svg|script|style)\b.*?</\2>|<section[^>]*"
                  r'\bid="sources".*?</section>|<table\b[^>]*\bclass="(?:[^"]*\s)?kd-table[\s"].*?</table>',
                  " ", main, flags=re.S)
    words = len(re.findall(r"\w+(?:['\u2019]\w+)*", html.unescape(re.sub(r"<[^>]+>", " ", main))))
    return max(1, round(words / WORDS_PER_MINUTE))


def about(n: int) -> str:
    return f"About {n} minute{'s' * (n != 1)}"


def course_meta(course: Course) -> str:
    level = " · ".join(LEVELS[code] for code in course.level.split("/"))
    live, total = len(course.live), len(course.lessons)
    count = f"{total} lessons" if live == total else f"{live} of {total} lessons live"
    return f"{count} · {about(sum(map(minutes, course.live)))} · {level}"  # minutes of live lessons only


def site_shell() -> tuple[str, str]:
    """The overview page's skip link, header and mobile menu, and its footer."""
    page = (KNOWLEDGE / "index.html").read_text(encoding="utf-8")
    top = re.search(r'<a class="skip-link".*?</a>\s*<header class="nav".*?</header>\s*'
                    r'<div class="menu".*?</nav>\s*</div>', page, re.S)
    foot = re.search(r'<footer class="footer">.*?</footer>', page, re.S)
    if not top or not foot:
        raise SystemExit("site/knowledge/index.html: no site header or footer to copy")
    return top.group(0), foot.group(0)


def hero_span(page: str) -> tuple[int, int]:
    start = page.index(HERO)
    return start, page.index("</header>", start) + len("</header>")


def crumbs(cat: Catalog, lesson: Lesson) -> str:
    course = cat.courses[lesson.course]
    trail = '<li><a href="/">Home</a></li><li><a href="/knowledge/">Knowledge</a></li>'
    if course.track:
        trail += f'<li><a href="{url(course.track)}">{esc(track_of(cat, lesson).label)}</a></li>'
    trail += (f'<li><a href="{url(course.slug)}">{esc(course.title)}</a></li>' if course.published
              else f"<li>{esc(course.title)}</li>")
    out = (f'<nav aria-label="Breadcrumb" class="crumbs mono"><ol role="list">{trail}'
           f'<li aria-current="page">{esc(lesson.title)}</li></ol></nav>\n'
           f'<p class="eyebrow">Lesson {lesson.number} of {len(course.lessons)} in {esc(course.title)}'
           f' · {about(minutes(lesson))} · {LEVELS[lesson.level]}</p>')
    if not course.published:  # C21
        out += f'\n<p class="kdraft">Draft: this lesson belongs to {esc(course.title)}, a course that is not yet published.</p>'
    elif lesson.status != "live":
        out += '\n<p class="kdraft">Draft: this lesson is not yet published.</p>'
    return out


def links(prev, nxt) -> str:
    return "\n".join(pager_link(kind, *link, "kpager") for kind, link in (("prev", prev), ("next", nxt)) if link)


def notes() -> str:
    return '<div class="knotice">\n<div class="wrap">\n' + "\n".join(f"<p>{n}</p>" for n in NOTES) + "\n</div>\n</div>"


def lesson_end(cat: Catalog, lesson: Lesson) -> tuple[str, str | None]:
    """The notes lines and the in-course pager (C20) over the course's live lessons, and the page to prefetch."""
    course = cat.courses[lesson.course]
    k, n = lesson.number, len(course.lessons)
    if lesson.status == "live":
        here = f'Lesson {k} of {n} in <a href="{url(course.slug)}">{esc(course.title)}</a>'
        p = next((x for x in reversed(course.live) if x.number < k), None)
        q, later = next((x for x in course.live if x.number > k), None), next_course(cat, course)
        prev = (p.url, "Previous", p.title, p.tagline) if p else (url(course.slug), "Course page", course.title, course.tagline)
        nxt = ((q.url, "Next", q.title, q.tagline) if q
               else (url(later.slug), "Next course", later.title, later.tagline) if later
               else (url(course.slug), "Back to the course", course.title, "Every lesson in this course, on one page."))
    else:  # a draft links out to the Knowledge home only; nothing links in
        here, prev, nxt = f"Lesson {k} of {n} in {esc(course.title)}", None, (HOME[0], "Back to", *HOME[1:])
    pager = (f'<nav class="pager" aria-label="Previous and next lesson">\n<div class="wrap">\n'
             f'<p class="pager__where">{here}</p>\n<div class="kpager">\n{links(prev, nxt)}\n</div>\n</div>\n</nav>')
    return notes() + "\n" + pager, nxt[0] if lesson.status == "live" else None


def plain(markup: str) -> str:
    """Markup as plain text on one line; a power or an index keeps its meaning ("2<sup>n</sup>" reads "2^n")."""
    markup = re.sub(r"<sup>(.*?)</sup>", lambda m: "^" + (m[1] if len(m[1]) == 1 else f"({m[1]})"), markup)
    markup = re.sub(r"<sub>(.*?)</sub>", lambda m: "_" + (m[1] if len(m[1]) == 1 else f"({m[1]})"), markup)
    return " ".join(html.unescape(re.sub(r"<[^>]+>", "", markup)).split())


def stops(page: str) -> list[tuple[str, str]]:
    main = page[page.index("<main"):page.index("</main>")]
    found = []
    for opening in re.finditer(r'<section[^>]*\bid="([^"]+)"[^>]*>', main):
        sid = opening.group(1)
        if sid == "sources":
            continue
        nxt = main.find("<section", opening.end())
        body = main[opening.end():nxt if nxt != -1 else len(main)]
        h2 = re.search(r"<h2[^>]*>(.*?)</h2>", body, re.S)
        if h2:
            found.append((sid, plain(h2.group(1))))
    return found


def jump_list(page: str) -> str | None:
    found = stops(page)
    start, end = hero_span(page)
    header = page[start:end]
    if not found or all(f'href="#{sid}"' in header for sid, _ in found):
        return None  # the hero already links to every stop (part 1's belt)
    items = "".join(f'<li><a href="#{sid}">{html.escape(name, quote=False)}</a></li>' for sid, name in found)
    return (f'<nav class="jump" aria-label="Stops on this page"><div class="wrap"><details>'
            f'<summary>Jump to a stop ({len(found)})</summary><ol>{items}</ol></details></div></nav>')


def fold_sources(page: str) -> str:
    m = re.search(r'(<section[^>]*\bid="sources"[^>]*>\s*<div class="wrap">\s*)(.*?)(\s*</div>\s*</section>)', page, re.S)
    if not m:
        raise SystemExit("no sources section")
    inner = m.group(2)
    folded = re.match(r'<details class="srcs">\s*<summary><h2[^>]*>(.*?)</h2>.*?</summary>\s*(.*?)\s*</details>\s*$',
                      inner, re.S)
    if folded:
        title_html, rest = folded.group(1), folded.group(2)
    else:
        h2 = re.match(r"<h2[^>]*>(.*?)</h2>\s*", inner, re.S)
        title_html, rest = (h2.group(1), inner[h2.end():]) if h2 else ("Sources and dates", inner)
    title = html.unescape(re.sub(r"<[^>]+>", "", title_html)).strip()
    n = len(re.findall(r"<li\b", rest))
    out = (f'<details class="srcs">\n<summary><h2>{html.escape(title, quote=False)}</h2>'
              f' <span class="srcs__count">({n})</span></summary>\n{rest}\n</details>')
    return page[:m.start()] + m.group(1) + out + m.group(3) + page[m.end():]


def drop_once(page: str, slug: str) -> str:
    """One-time removals that the pager and tab row replace (no-ops after the first run)."""
    page = re.sub(r'<nav class="topics"[^>]*>.*?</nav>\n?', "", page, flags=re.S)
    page = page.replace("knav:pager -->", "knav:end -->")  # the notes lines and pager, where the pager was
    old = re.search(r'<nav class="band next" aria-label="Keep reading">.*?</nav>\n?', page, re.S)
    if old:
        if 'class="chipfig"' in old.group(0):
            # Part 1 keeps its picture and its teaser about printing; only the links move to the pager.
            band = re.sub(r'<p><a href="[^"]+"[^>]*>[^<]*</a></p>\n?', "", old.group(0))
            band = band.replace('<nav class="band next" aria-label="Keep reading">', '<section class="band next">')
            band = band[: band.rindex("</nav>")] + "</section>" + band[band.rindex("</nav>") + 6:]
            page = page[:old.start()] + band + page[old.end():]
        else:
            page = page[:old.start()] + page[old.end():]
    page = re.sub(r"<main(?![^>]*\bid=)", '<main id="main"', page, count=1)
    return page


def kit_tags(lesson: Lesson) -> str:
    """C9: kit.css and core.js, then each component the catalog names (with its stylesheet, if it has one)."""
    at = f"/knowledge/kit/{KIT_VERSION}/"
    css = ["kit"] + [c for c in lesson.kit if (KNOWLEDGE / "kit" / KIT_VERSION / f"{c}.css").is_file()]
    return "\n".join([f'<link rel="stylesheet" href="{at}{c}.css">' for c in css]
                     + [f'<script src="{at}{c}.js" defer></script>' for c in ("core", *lesson.kit)])


def before_this(cat: Catalog, lesson: Lesson) -> str:
    """C8 item 2: the prerequisites, linked only once live (a draft or planned lesson is linked from nowhere)."""
    lessons = {x.id: x for x in cat.lessons}
    names = [f'<a href="{x.url}">{esc(x.title)}</a>' if x.status == "live" else esc(x.title)
             for x in (lessons[i] for i in lesson.prerequisites)]
    return f"<p><b>Before this:</b> {and_list(names) if names else 'nothing; this lesson starts from the beginning'}.</p>"


def words(page: str) -> str:
    """C8 item 9: the lesson's <dfn> terms in page order, each linked to where it is defined."""
    main = re.sub(r"<!--.*?-->", "", page[page.index("<main"):page.index("</main>")], flags=re.S)
    items, seen = [], set()
    for attrs, term in re.findall(r"<dfn\b([^>]*)>(.*?)</dfn>", main, re.S):
        text = html.unescape(re.sub(r"<[^>]+>", "", term)).strip()
        if text.lower() in seen:
            continue
        seen.add(text.lower())
        anchor = re.search(r'\bid="([^"]+)"', attrs)
        items.append(f'<li><a href="#{anchor.group(1)}">{esc(text)}</a></li>' if anchor else f"<li>{esc(text)}</li>")
    return '<ul class="kwords" role="list">\n' + "\n".join(items) + "\n</ul>"


def write_lesson(cat: Catalog, lesson: Lesson, shell: tuple[str, str]) -> tuple[Path, str]:
    path = KNOWLEDGE / lesson.slug / "index.html"
    page = drop_once(path.read_text(encoding="utf-8"), lesson.slug)
    end, pre = lesson_end(cat, lesson)
    head = f'<link rel="prefetch" href="{pre}" />' if pre else '<meta name="robots" content="noindex" />'
    page = put(page, "head", head, "</head>", before=True)
    if lesson.kit or "<!-- knav:kit -->" in page:
        page = put(page, "kit", kit_tags(lesson), "</head>", before=True)
    if "<!-- knav:before -->" in page:
        page = fill(page, "before", before_this(cat, lesson))
    if "<!-- knav:words -->" in page:
        page = fill(page, "words", words(page))
    body = re.search(r"<body[^>]*>", page).group(0)
    tabs = shell_tabs(cat, url(track_of(cat, lesson).slug), "true")
    page = put(page, "top", shell[0] + "\n\n" + tabs, body, before=False)
    page = put(page, "crumbs", crumbs(cat, lesson), HERO + '\n<div class="wrap">', before=False)
    jl = jump_list(page)
    if jl and "<!-- knav:jump -->" in page:
        page = put(page, "jump", jl, "", before=False)
    elif jl:
        end_ = hero_span(page)[1]
        page = page[:end_] + "\n" + block("jump", jl) + page[end_:]
    page = fold_sources(page)
    page = put(page, "end", end, "</main>", before=True)
    page = put(page, "foot", shell[1], "</main>", before=False)
    return path, page


def shell_end(prev, nxt) -> str:
    return (f'<div class="wrap kend">\n<nav class="kpager" aria-label="Previous and next">\n{links(prev, nxt)}\n'
            f'</nav>\n</div>\n{notes()}')


def shell_tabs(cat: Catalog, current: str, state_: str = "page") -> str:
    """The tab row: the Knowledge home and the tracks (C2); `state_` is "page" on the home and
    track pages, "true" on a lesson or course page."""
    items = [("/knowledge/", HOME_TAB)] + [(url(t.slug), t.label) for t in cat.tracks]
    cur = f' aria-current="{state_}"'
    lis = "\n".join(f'      <li><a class="ktabs__link" href="{h}"{cur if h == current else ""}>{label}</a></li>'
                    for h, label in items)
    return ('<nav class="ktabs" aria-label="Knowledge topics">\n  <div class="wrap">\n'
            f'    <ul class="ktabs__list" role="list">\n{lis}\n    </ul>\n  </div>\n</nav>')


def set_tabs(page: str, tabs: str) -> str:
    page = re.sub(r'<nav class="ktabs" aria-label="Knowledge topics">.*?</nav>\n*', "", page, count=1, flags=re.S)
    at = page.index('<main id="main"')
    return page[:at] + tabs + "\n\n" + page[at:]


def card(d: int, href: str, name: str, eyebrow: str, tagline: str, text: str, more: str, cells: str = "") -> str:
    """A product-card; `cells` is its 5x5 picture as "xy" cells in the order its blocks fall."""
    svg = "".join(f'<rect x="{c[0]}" y="{c[1]}" width="1" height="1" style="--i:{i}"/>' for i, c in enumerate(cells.split()))
    svg = (f'          <svg class="glyph product-card__glyph" viewBox="0 0 5 5" aria-hidden="true" focusable="false"'
           f' shape-rendering="crispEdges">{svg}</svg>\n') if svg else ""
    text = f'        <p class="product-card__text">{esc(text)}</p>\n' if text else ""
    return (f'      <li class="product-card" data-reveal style="--d: {d}">\n        <div class="product-card__top">\n{svg}'
            f'          <p class="eyebrow">{esc(eyebrow)}</p>\n        </div>\n'
            f'        <h2 class="product-card__name display">\n          <a href="{href}">{esc(name)}</a>\n        </h2>\n'
            f'        <p class="product-card__tagline">{esc(tagline)}</p>\n{text}'
            f'        <p class="product-card__more mono" aria-hidden="true">{more} →</p>\n      </li>')


def grid(cards: list[str]) -> str:
    return '    <ul class="product-grid" role="list">\n' + "\n".join(cards) + "\n    </ul>"


def and_list(items: list[str]) -> str:
    return items[0] if len(items) == 1 else ", ".join(items[:-1]) + " and " + items[-1]


def in_track(cat: Catalog, track: Track) -> tuple[list[Lesson], list[tuple[str, list[Course]]]]:
    """A track's live Start lessons (listed first, C4) and published courses by group."""
    first = [x for c in cat.start for x in cat.courses[c].lessons if x.module == track.slug and x.status == "live"]
    groups = [(name or "Courses", [cat.courses[c] for c in cs if cat.courses[c].published]) for name, cs in track.groups]
    return first, [(name, cs) for name, cs in groups if cs]


def course_card(d: int, course: Course) -> str:
    return card(d, url(course.slug), course.title, course_meta(course), course.tagline, "", "Open course")


def write_home(cat: Catalog) -> tuple[Path, str]:
    path = KNOWLEDGE / "index.html"
    cards = []
    for d, track in enumerate(cat.tracks):
        first, groups = in_track(cat, track)
        courses = [c for _, cs in groups for c in cs]
        count = len(first) + sum(len(c.live) for c in courses)
        text = f"Courses: {and_list([c.title for c in courses])}. " if courses else ""
        if first:
            text += f"Lessons: {and_list([x.title for x in first])}" + "."[:not first[-1].title.endswith("?")]
        cards.append(card(d, url(track.slug), track.label, f"{count} lesson{'s' * (count != 1)}", track.tagline,
                          text, "Open track", track.glyph))
    route = "\n".join(f'      <li>\n        <h3 class="kroute__course"><a href="{url(c.slug)}">{esc(c.title)}</a></h3>\n'
                      f'        <p class="kroute__meta mono">{course_meta(c)}</p>\n{lesson_list(c.lessons, False, filterable=True)}\n'
                      "      </li>" for c in published(cat))
    page = set_tabs(path.read_text(encoding="utf-8"), shell_tabs(cat, "/knowledge/"))
    page = fill(page, "tracks", grid(cards))
    page = fill(page, "route", '<section class="section" aria-labelledby="route-title">\n  <div class="wrap">\n'
                '    <div class="section__head">\n      <h2 class="section__title display" id="route-title">'
                'Suggested route</h2>\n      <p class="section__text">Every published lesson, course by course, in the'
                ' order we suggest.</p>\n    </div>\n    <div class="route-filter" role="search" data-route-filter hidden>\n'
                '      <label for="route-q">Search lessons<input id="route-q" type="search" autocomplete="off" /></label>\n'
                '      <label for="route-level">Learning level<select id="route-level"><option value="">All levels</option>'
                '<option value="A">Anyone</option><option value="S">Students</option><option value="E">Engineers</option>'
                '</select></label>\n      <output aria-live="polite"></output>\n    </div>\n'
                '    <div class="route-progress" data-route-progress hidden>\n'
                '      <label><input type="checkbox" id="route-progress-toggle" /> Show completion checkboxes</label>\n'
                '      <p>Marks are stored only in this browser, not sent to Nirmaan.</p>\n'
                '      <output aria-live="polite"></output><button type="button" class="replay">Clear marks</button>\n'
                '    </div>\n'
                '    <ol class="kroute" id="lesson-route" role="list">\n' + route
                + "\n    </ol>\n  </div>\n</section>")
    c = next(iter(published(cat)), None)
    first = (url(c.slug), "Start with the first course", c.title, c.tagline) if c else None
    return path, fill(page, "end", shell_end(None, first))


def write_track(cat: Catalog, i: int) -> tuple[Path, str]:
    track = cat.tracks[i]
    path = KNOWLEDGE / track.slug / "index.html"
    first, groups = in_track(cat, track)
    parts = []
    if first and groups:
        parts.append(f'    <h2 class="section__title display">{esc(cat.courses[first[0].course].title)}</h2>')
    if first:
        n = len(cat.courses[first[0].course].lessons)
        parts.append(grid([card(d, x.url, x.title, f"Lesson {x.number} of {n} · {about(minutes(x))}", x.tagline,
                                x.summary, f"Read lesson {x.number}", x.glyph) for d, x in enumerate(first)]))
    for name, courses in groups:
        parts += [f'    <h2 class="section__title display">{esc(name)}</h2>',
                  grid([course_card(d, c) for d, c in enumerate(courses)])]
    page = set_tabs(path.read_text(encoding="utf-8"), shell_tabs(cat, url(track.slug)))
    page = fill(page, "cards", "\n".join(parts))
    p = cat.tracks[i - 1] if i else None
    prev = (url(p.slug), "Previous track", p.label, p.tagline) if p else (HOME[0], "Previous", *HOME[1:])
    n_ = cat.tracks[i + 1] if i + 1 < len(cat.tracks) else None
    c = next(iter(published(cat)), None)
    nxt = (url(n_.slug), "Next track", n_.label, n_.tagline) if n_ else (
        (url(c.slug), "Start with the first course", c.title, c.tagline) if c else None)
    return path, fill(page, "end", shell_end(prev, nxt))


def lesson_list(lessons, detail: bool, indent: str = "        ", filterable: bool = False) -> str:
    """Lessons with their reading time, or "Coming soon" and no link if not yet live; on a course page also
    their level label and tagline."""
    def head(x: Lesson) -> str:
        if x.status != "live":
            return f'{esc(x.title)} <span class="kroute__time">Coming soon'
        return f'<a href="{x.url}">{esc(x.title)}</a> <span class="kroute__time">{about(minutes(x))}'
    def attrs(x: Lesson) -> str:
        return f' data-lesson-level="{x.level}"' if filterable else ""
    items = "\n".join(f"{indent}  <li{attrs(x)}>{head(x)}"
                      + (f' · {LEVELS[x.level]}</span><span class="kroute__tag">{esc(x.tagline)}</span>' if detail
                         else "</span>") + "</li>" for x in lessons)
    return f'{indent}<ol class="kroute__lessons" start="{lessons[0].number}">\n{items}\n{indent}</ol>'


def write_course(cat: Catalog, course: Course, home: str) -> tuple[Path, str]:
    """A published course's page, written whole on the Knowledge home's shell."""
    href, full = url(course.slug), f"{course.title} · IP Nirmaan Knowledge"
    page = home
    for attr, value in (("<title>", full), ('name="description" content="', course.tagline),
                        ('rel="canonical" href="', SITE_URL + href), ('property="og:url" content="', SITE_URL + href),
                        ('property="og:title" content="', full), ('property="og:description" content="', course.tagline)):
        page = re.sub(re.escape(attr) + r'[^"<]*', lambda _, v=attr + html.escape(value, attr != "<title>"): v, page, count=1)
    page = set_tabs(page, shell_tabs(cat, url(course.track) if course.track else "/knowledge/", "true"))
    trail = "".join(f'          <li><a href="{h}">{esc(t)}</a></li>\n' for h, t in [("/", "Home"), ("/knowledge/", "Knowledge")]
                    + [(url(t.slug), t.label) for t in cat.tracks if t.slug == course.track])
    start = next((f'    <p class="section__text">Start with <a href="{x.url}">{esc(x.title)}</a>, from'
                  f' {esc(cat.courses[x.course].title)}.</p>\n' for x in cat.lessons
                  if x.slug == course.start_with and x.status == "live"), "")
    modules: list[tuple[str, list[Lesson]]] = []
    for x in course.lessons:
        if not modules or modules[-1][0] != x.module:
            modules.append((x.module, []))
        modules[-1][1].append(x)
    labels = {t.slug: t.label for t in cat.tracks}
    lists = "\n".join((f'    <h3 class="kroute__course">{esc(labels.get(m, m))}</h3>\n' if m else "")
                      + lesson_list(xs, True, "    ") for m, xs in modules)
    route = published(cat)
    before = route[route.index(course) - 1] if route.index(course) else None
    prev = (url(before.slug), "Previous course", before.title, before.tagline) if before else (HOME[0], "Previous", *HOME[1:])
    one = course.live[0]
    main = (f'<main id="main" tabindex="-1">\n<section class="page-head" aria-labelledby="page-title">\n'
            f'  <div class="page-head__grid" aria-hidden="true"></div>\n  <div class="wrap page-head__inner">\n'
            f'    <div class="page-head__copy">\n      <nav aria-label="Breadcrumb" class="crumbs mono">\n'
            f'        <ol role="list">\n{trail}          <li aria-current="page">{esc(course.title)}</li>\n'
            f'        </ol>\n      </nav>\n      <p class="eyebrow">Course · {course_meta(course)}</p>\n'
            f'      <h1 class="page-head__title display" id="page-title">\n'
            f'        <span class="line"><span class="accent">{esc(course.title)}</span></span>\n      </h1>\n'
            f'      <p class="lede">{esc(course.tagline)}</p>\n    </div>\n  </div>\n</section>\n\n'
            f'<section class="section" aria-labelledby="lessons-title">\n  <div class="wrap">\n'
            f'    <div class="section__head">\n      <h2 class="section__title display" id="lessons-title">The lessons</h2>\n'
            f'      <p class="section__text">You will be able to {esc(course.outcomes)}</p>\n    </div>\n'
            f'{start}  <div class="kroute">\n{lists}\n  </div>\n  </div>\n</section>\n'
            + block("end", shell_end(prev, (one.url, f"Start with lesson {one.number}", one.title, one.tagline))) + "\n</main>")
    page = re.sub(r'<main id="main".*?</main>', lambda _: main, page, count=1, flags=re.S)
    page = re.sub(r'<div class="dock".*?</div>\n\n|  <!--.*?-->\n', "", page, flags=re.S)  # as on the lessons
    return KNOWLEDGE / course.slug / "index.html", page


def write_sitemap(cat: Catalog) -> tuple[Path, str]:
    urls = ["/", "/veritriage/", "/evidence/", "/knowledge/"] + [url(t.slug) for t in cat.tracks]
    urls += [u for c in published(cat) for u in [url(c.slug), *(x.url for x in c.live)]]
    urls += learner_urls(cat)
    return SITE / "sitemap.xml", ('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/'
                                  'schemas/sitemap/0.9">\n' + "".join(f"  <url>\n    <loc>{SITE_URL}{u}</loc>\n  </url>\n"
                                                                       for u in urls) + "</urlset>\n")


# ---- Learner pages (council record 2026-12-07 C14, W0-9) --------------------------------------------------
# The glossary (an index and one page per range of initial letters, so no page outgrows C9's budget), the
# A to Z, one printable notes page per published course, the "Look it up" links on the
# Knowledge home and a course page, and JSON-LD on every knowledge page. Terms come from the live lessons'
# <dfn id> (or a <dfn> whose parent element carries the id); "In one minute" from a lesson's
# <section id="in-one-minute">. The lessons live today predate both: the notes page says what is missing.

LEARNER = {"a-z": ("A to Z", "Every lesson, course and defined word, in one list."),
           "glossary": ("Glossary", "Every word a lesson defines, with the sentence that defines it.")}
NOTES_DIR = "notes"
AZ_SCRIPT = "/knowledge/a-z/filter.js"
JUMP_SCRIPT = "/knowledge/glossary/jump.js"  # moves an old /knowledge/glossary/#<word> link to its range page
# The glossary's pages, each a range of the first character of a word's slug (its entry id): "a-c" holds a to c.
# Together they cover 0 to 9 and a to z once; a range with no word writes no page. When a range page nears the
# 45,000-byte budget (the glossary budget test names it), split that range, and redirect its old address in
# site/vercel.json: jump.js then moves a "#word" link on to the word's new page.
GLOSSARY_RANGES = ("0-9", "a-c", "d-f", "g-l", "m-r", "s-z")
DFN = re.compile(r'(?:<(\w+)\b[^>]*\bid="([^"]+)"[^>]*>\s*)?<dfn\b([^>]*)>(.*?)</dfn>', re.S)
BLOCK = re.compile(r"</?(?:p|li|dd|dt|td|th|h[1-6]|figcaption|div|section|summary|blockquote|ol|ul)\b[^>]*>")
PROVIDER = {"@type": "Organization", "name": "IP Nirmaan", "url": SITE_URL + "/"}


@dataclass(frozen=True)
class Term:
    name: str  # as the lesson writes it
    sentence: str
    lesson: Lesson
    anchor: str

    @property
    def key(self) -> str:
        return " ".join(self.name.split()).casefold()

    @property
    def slug(self) -> str:
        return slugify(self.name)

    @property
    def href(self) -> str:
        return f"{self.lesson.url}#{self.anchor}"

    @property
    def glossary_range(self) -> str:
        """The glossary page the word is on: the range that holds the first character of its slug."""
        return next(r for r in GLOSSARY_RANGES if r[0] <= self.slug[:1] <= r[-1])

    @property
    def glossary_href(self) -> str:
        return f"{url(f'glossary/{self.glossary_range}')}#{self.slug}"


def lesson_main(lesson: Lesson) -> str:
    """A lesson's <main>, less its generated regions."""
    page = (KNOWLEDGE / lesson.slug / "index.html").read_text(encoding="utf-8")
    return re.sub(r"<!-- knav:(\w+) -->.*?<!-- /knav:\1 -->", " ", page[page.index("<main"):page.index("</main>")],
                  flags=re.S)


def lesson_terms(lesson: Lesson) -> tuple[list[Term], list[str]]:
    """Every <dfn> in a lesson with its anchor and the sentence around it."""
    main, terms, problems = lesson_main(lesson), [], []
    for m in DFN.finditer(main):
        own = re.search(r'\bid="([^"]+)"', m.group(3))
        anchor = own.group(1) if own else m.group(2)
        name = plain(m.group(4))
        if not anchor or not name:
            problems.append(f"{lesson.slug}: a <dfn> needs its text and an id on it or its parent (C14)")
            continue
        start = m.start() + (m.group(0).index("<dfn") if m.group(2) else 0)
        before = [b.end() for b in BLOCK.finditer(main, 0, start)]
        after = BLOCK.search(main, m.end())
        chunk = main[before[-1] if before else 0:start] + "\x00" + main[m.end():after.start() if after else len(main)]
        sentence = next(s for s in re.split(r"(?<=[.!?])\s+(?=[A-Z0-9\"“\x00])", plain(chunk)) if "\x00" in s)
        terms.append(Term(name, sentence.replace("\x00", name).strip(), lesson, anchor))
    return terms, problems


def glossary_terms(cat: Catalog) -> list[Term]:
    """The live lessons' terms, A to Z; a term defined twice fails the generator (C14)."""
    terms, problems = [], []
    for lesson in (x for x in cat.lessons if x.status == "live"):
        found, bad = lesson_terms(lesson)
        terms += found
        problems += bad
    problems += [f"{t.lesson.slug}#{t.anchor}: the word {t.name!r} needs a letter or digit (its glossary id)"
                 for t in terms if not t.slug]
    by_key: dict[str, list[Term]] = {}
    for term in terms:
        by_key.setdefault(term.key, []).append(term)
    problems += [f"term {k!r} is defined more than once: " + ", ".join(f"{t.lesson.slug}#{t.anchor}" for t in ts)
                 + " (C14: one definition per term)" for k, ts in by_key.items() if len(ts) > 1]
    if problems:
        raise SystemExit("knowledge terms:\n  " + "\n  ".join(problems))
    return sorted(terms, key=lambda t: t.key)


def by_range(terms: list[Term]) -> dict[str, list[Term]]:
    """The glossary's range pages that have words, in GLOSSARY_RANGES order, each with its words A to Z."""
    pages: dict[str, list[Term]] = {r: [] for r in GLOSSARY_RANGES}
    for term in sorted(terms, key=lambda t: t.key):
        pages[term.glossary_range].append(term)
    return {r: ts for r, ts in pages.items() if ts}


def learner_urls(cat: Catalog) -> list[str]:
    return ([url(s) for s in LEARNER] + [url(f"glossary/{k}") for k in by_range(glossary_terms(cat))]
            + [url(f"{NOTES_DIR}/{c.slug}") for c in published(cat)])


def head_block(trail: list[tuple[str, str]], eyebrow: str, title: str, lede: str) -> str:
    items = "".join(f'          <li><a href="{h}">{esc(t)}</a></li>\n' for h, t in trail)
    return (f'<section class="page-head" aria-labelledby="page-title">\n'
            f'  <div class="page-head__grid" aria-hidden="true"></div>\n  <div class="wrap page-head__inner">\n'
            f'    <div class="page-head__copy">\n      <nav aria-label="Breadcrumb" class="crumbs mono">\n'
            f'        <ol role="list">\n{items}          <li aria-current="page">{esc(title)}</li>\n'
            f'        </ol>\n      </nav>\n      <p class="eyebrow">{esc(eyebrow)}</p>\n'
            f'      <h1 class="page-head__title display" id="page-title">\n'
            f'        <span class="line"><span class="accent">{esc(title)}</span></span>\n      </h1>\n'
            f'      <p class="lede">{esc(lede)}</p>\n    </div>\n  </div>\n</section>\n\n')


def shell_page(cat: Catalog, home: str, href: str, title: str, lede: str, main: str, head: str = "") -> str:
    """A learner page on the Knowledge home's shell, as write_course builds a course page."""
    full = f"{title} · IP Nirmaan Knowledge"
    page = home
    for attr, value in (("<title>", full), ('name="description" content="', lede),
                        ('rel="canonical" href="', SITE_URL + href), ('property="og:url" content="', SITE_URL + href),
                        ('property="og:title" content="', full), ('property="og:description" content="', lede)):
        page = re.sub(re.escape(attr) + r'[^"<]*', lambda _, v=attr + html.escape(value, attr != "<title>"): v, page, count=1)
    page = set_tabs(page, shell_tabs(cat, "/knowledge/", "true"))
    page = re.sub(r'<main id="main".*?</main>', lambda _: f'<main id="main" tabindex="-1">\n{main}\n</main>', page,
                  count=1, flags=re.S)
    page = re.sub(r'<div class="dock".*?</div>\n\n|  <!--.*?-->\n|<!-- knav:ld -->.*?<!-- /knav:ld -->\n', "", page,
                  flags=re.S)  # the home's own JSON-LD goes; learner_pass writes this page's after `head`
    return page.replace("</head>", head + "</head>", 1) if head else page


def section(label: str, title: str, text: str, body: str) -> str:
    return (f'<section class="section" aria-labelledby="{label}">\n  <div class="wrap">\n'
            f'    <div class="section__head">\n      <h2 class="section__title display" id="{label}">{title}</h2>\n'
            f'      <p class="section__text">{text}</p>\n    </div>\n{body}\n  </div>\n</section>\n')


def term_list(terms: list[Term], cls: str, ids: bool) -> str:
    items = "".join(f'      <div class="{cls}__item"' + (f' id="{t.slug}"' if ids else "") + ">"
                    f'<dt>{esc(t.name[:1].upper() + t.name[1:])}</dt><dd>{esc(t.sentence)} '
                    f'<a href="{t.href}">From {esc(t.lesson.title)}</a></dd></div>\n' for t in terms)
    return f'    <dl class="{cls}">\n{items}    </dl>'


def learner_end(prev) -> str:
    return block("end", shell_end(prev, None))


def n_words(n: int) -> str:
    return f"{n} word{'s' * (n != 1)}"


def range_label(name: str) -> str:
    return name.upper()  # "0-9" stays as it is


def range_start(name: str) -> str:
    """How a range page's lede names its first characters."""
    if name == "0-9":
        return "a digit"
    return f"{name.upper()}" if len(name) == 1 else f"a letter from {name[0].upper()} to {name[-1].upper()}"


def write_glossary(cat: Catalog, home: str, terms: list[Term]) -> list[tuple[Path, str]]:
    """The glossary: an index of the ranges, and one page per range (GLOSSARY_RANGES) that has words. The index
    carries each range's word ids (data-words) for its own small script, which moves an old
    /knowledge/glossary/#<word> link to the word's range page; with scripts off it is a plain list of ranges."""
    live = [x for x in cat.lessons if x.status == "live"]
    sources = len({t.lesson.slug for t in terms})
    ranges = by_range(terms)
    text = (f"{n_words(len(terms))} from {sources} of the {len(live)} live lessons, a page for each range of"
            " letters, each word with the sentence that defines it and a link to where it is used. A word joins"
            " the glossary when a lesson marks where it defines it." if terms else "No lesson marks a defined word yet.")
    items = "".join(f'      <li><a href="{url(f"glossary/{k}")}" data-words="{" ".join(t.slug for t in ts)}">'
                    f'{range_label(k)}</a> <span class="kaz__kind">{n_words(len(ts))}</span></li>\n'
                    for k, ts in ranges.items())
    body = f'    <ul class="kaz__list" role="list">\n{items}    </ul>' if terms else ""
    main = (head_block([("/", "Home"), ("/knowledge/", "Knowledge")], "Knowledge · Glossary", "Glossary",
                       LEARNER["glossary"][1]) + section("words-title", "Words, A to Z", text, body)
            + learner_end((HOME[0], "Previous", *HOME[1:])))
    head = f'  <script src="{JUMP_SCRIPT}" defer></script>\n'
    out = [(KNOWLEDGE / "glossary" / "index.html", shell_page(cat, home, url("glossary"), "Glossary",
                                                               LEARNER["glossary"][1], main, head))]
    keys = list(ranges)
    for i, (k, ts) in enumerate(ranges.items()):
        name, lessons = f"Glossary: {range_label(k)}", len({t.lesson.slug for t in ts})
        start = range_start(k)
        lede = f"Every word a lesson defines that starts with {start}, with the sentence that defines it."
        prev = ((url(f"glossary/{keys[i - 1]}"), "Previous page", f"Glossary: {range_label(keys[i - 1])}",
                 n_words(len(ranges[keys[i - 1]]))) if i else (url("glossary"), "Back to the glossary", "Glossary",
                                                                "Every range of letters."))
        nxt = ((url(f"glossary/{keys[i + 1]}"), "Next page", f"Glossary: {range_label(keys[i + 1])}",
                n_words(len(ranges[keys[i + 1]]))) if i + 1 < len(keys) else None)
        main = (head_block([("/", "Home"), ("/knowledge/", "Knowledge"), (url("glossary"), "Glossary")],
                           "Knowledge · Glossary", name, lede)
                + section("words-title", f"Words, {range_label(k)}", f"{n_words(len(ts))} from {lessons} lesson"
                          f"{'s' * (lessons != 1)}, each with the sentence that defines it and a link to where it"
                          " is used.", term_list(ts, "kgloss", True))
                + block("end", shell_end(prev, nxt)))
        out.append((KNOWLEDGE / "glossary" / k / "index.html",
                    shell_page(cat, home, url(f"glossary/{k}"), name, lede, main)))
    return out


def write_a_z(cat: Catalog, home: str, terms: list[Term]) -> tuple[Path, str]:
    """Every live lesson and course and every glossary word; a small own script filters it in place (G9)."""
    entries = ([(x.title, x.url, "Lesson") for x in cat.lessons if x.status == "live"]
               + [(c.title, url(c.slug), "Course") for c in published(cat)]
               + [(t.name[:1].upper() + t.name[1:], t.glossary_href, "Word") for t in terms])
    entries.sort(key=lambda e: (e[0].casefold(), e[2]))
    items = "".join(f'      <li><a href="{h}">{esc(name)}</a> <span class="kaz__kind">{kind}</span></li>\n'
                    for name, h, kind in entries)
    counts = {k: sum(e[2] == k for e in entries) for k in ("Lesson", "Course", "Word")}
    text = (f"{counts['Lesson']} lessons, {counts['Course']} course{'s' * (counts['Course'] != 1)} and "
            f"{counts['Word']} word{'s' * (counts['Word'] != 1)}. Type to narrow the list, or use your browser's find.")
    body = ('    <div class="kaz" role="search" data-az hidden>\n      <label for="az-q">Filter the list</label>\n'
            '      <input id="az-q" type="search" autocomplete="off" spellcheck="false" />\n'
            '      <output for="az-q" aria-live="polite"></output>\n    </div>\n'
            f'    <ul class="kaz__list" id="az-list" role="list">\n{items}    </ul>')
    main = (head_block([("/", "Home"), ("/knowledge/", "Knowledge")], "Knowledge · A to Z", "A to Z", LEARNER["a-z"][1])
            + section("az-title", "Everything, A to Z", text, body) + learner_end((HOME[0], "Previous", *HOME[1:])))
    head = f'  <script src="{AZ_SCRIPT}" defer></script>\n'
    return KNOWLEDGE / "a-z" / "index.html", shell_page(cat, home, url("a-z"), "A to Z", LEARNER["a-z"][1], main, head)


def one_minute(lesson: Lesson) -> str | None:
    """The body of a lesson's "In one minute" section, its heading and ids dropped, its own links made whole."""
    m = re.search(r'<section[^>]*\bid="in-one-minute"[^>]*>(.*?)</section>', lesson_main(lesson), re.S)
    if not m:
        return None
    body = re.sub(r"<h2\b.*?</h2>|\sid=\"[^\"]*\"", "", m.group(1), flags=re.S)
    body = re.sub(r'</?div\b[^>]*>', "", body).replace('href="#', f'href="{lesson.url}#')
    return "\n".join(line.strip() for line in body.strip().splitlines() if line.strip())


def write_notes(cat: Catalog, home: str, course: Course, terms: list[Term]) -> tuple[Path, str]:
    """A course's notes: each live lesson's "In one minute" and its words, generated from what the lessons hold."""
    parts, have_recap, have_words = [], 0, 0
    for x in course.live:
        recap, words = one_minute(x), [t for t in terms if t.lesson == x]
        have_recap += recap is not None
        have_words += bool(words)
        parts.append(
            f'    <article class="knotes__lesson" aria-labelledby="n-{x.slug}">\n'
            f'      <h2 class="kroute__course" id="n-{x.slug}">{x.number}. <a href="{x.url}">{esc(x.title)}</a></h2>\n'
            f'      <p class="kroute__tag">{esc(x.tagline)}</p>\n      <h3>In one minute</h3>\n'
            + (f"      {recap}\n" if recap else '      <p class="knotes__missing">This lesson has no "In one minute"'
               " section yet.</p>\n")
            + "      <h3>Words in this lesson</h3>\n"
            + (term_list(sorted(words, key=lambda t: t.key), "kgloss", False) + "\n" if words
               else '      <p class="knotes__missing">This lesson marks no defined words yet.</p>\n')
            + "    </article>")
    n = len(course.live)
    text = (f'{have_recap} of {n} lessons have an "In one minute" section and {have_words} of {n} mark their words.'
            " Lessons written before these sections show only their title and link here.")
    lede = f"Every lesson of {course.title} on one page, to read or print."
    href = url(f"{NOTES_DIR}/{course.slug}")
    main = (head_block([("/", "Home"), ("/knowledge/", "Knowledge"), (url(course.slug), course.title)],
                       f"Course notes · {n} lessons", "Course notes", lede)
            + section("notes-title", esc(course.title), text, '    <div class="knotes">\n' + "\n".join(parts)
                      + "\n    </div>")
            + learner_end((url(course.slug), "Back to the course", course.title, course.tagline)))
    return (KNOWLEDGE / NOTES_DIR / course.slug / "index.html",
            shell_page(cat, home, href, f"Course notes: {course.title}", lede, main))


def learner_pages(cat: Catalog, home: str) -> list[tuple[Path, str]]:
    terms = glossary_terms(cat)
    return ([write_a_z(cat, home, terms), *write_glossary(cat, home, terms)]
            + [write_notes(cat, home, c, terms) for c in published(cat)])


def look_it_up(cat: Catalog) -> str:
    """The Knowledge home's links to the learner pages."""
    links_ = [(url(s), title, text) for s, (title, text) in LEARNER.items()]
    links_ += [(url(f"{NOTES_DIR}/{c.slug}"), f"Course notes: {c.title}", "Every lesson's summary and words on one"
                " page, ready to print.") for c in published(cat)]
    items = "".join(f'        <li><a href="{h}">{esc(t)}</a><span class="kroute__tag">{esc(x)}</span></li>\n'
                    for h, t, x in links_)
    return section("lookup-title", "Look it up", "Find a lesson or a word, or print a course's notes.",
                   f'    <div class="kroute">\n      <ul class="kroute__lessons klookup" role="list">\n{items}      </ul>\n'
                   "    </div>").rstrip("\n")


def structured_data(cat: Catalog, path: Path, page: str) -> str:
    """JSON-LD: a BreadcrumbList from the page's own breadcrumb; a Course or a LearningResource where it is one.
    Free to read; no credential, rating, review or price field (C29, W0-9)."""
    here = "/" + path.parent.relative_to(SITE).as_posix() + "/"
    crumbs_ = re.search(r'<nav aria-label="Breadcrumb" class="crumbs mono">(.*?)</nav>', page, re.S).group(1)
    trail = [(h, plain(t)) for h, t in re.findall(r'<li><a href="([^"]+)">(.*?)</a></li>', crumbs_)]
    trail.append((here, plain(re.search(r'<li aria-current="page">(.*?)</li>', crumbs_).group(1))))
    graph = [{"@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": i, "name": name, "item": SITE_URL + h} for i, (h, name) in enumerate(trail, 1)]}]
    lesson = next((x for x in cat.lessons if x.url == here), None)
    course = cat.courses.get(here.strip("/").removeprefix("knowledge/"))
    common = {"inLanguage": "en-IN", "isAccessibleForFree": True, "provider": PROVIDER}
    if lesson:
        whole = cat.courses[lesson.course]
        graph.append({"@type": "LearningResource", "name": lesson.title, "description": lesson.tagline,
                      "url": SITE_URL + here, "educationalLevel": LEVELS[lesson.level],
                      "timeRequired": f"PT{minutes(lesson)}M", **common,
                      **({"isPartOf": {"@type": "Course", "name": whole.title, "url": SITE_URL + url(whole.slug)}}
                         if lesson.status == "live" else {})})
    elif course and course.published:
        graph.append({"@type": "Course", "name": course.title, "description": course.tagline, "url": SITE_URL + here,
                      "educationalLevel": " · ".join(LEVELS[c] for c in course.level.split("/")),
                      "timeRequired": f"PT{sum(map(minutes, course.live))}M", **common,
                      "hasPart": [{"@type": "LearningResource", "name": x.title, "url": SITE_URL + x.url}
                                  for x in course.live]})
    data = json.dumps({"@context": "https://schema.org", "@graph": graph}, ensure_ascii=False, separators=(",", ":"))
    return f'<script type="application/ld+json">{data.replace("<", chr(92) + "u003c")}</script>'


def learner_pass(cat: Catalog, path: Path, page: str) -> str:
    """The learner additions on every generated knowledge page: JSON-LD in the head, "Look it up" on the
    Knowledge home, the course notes link on a course page."""
    if path.suffix != ".html":
        return page
    page = put(page, "ld", structured_data(cat, path, page), "</head>", before=True)
    if path == KNOWLEDGE / "index.html":
        page = put(page, "lookup", look_it_up(cat), "<!-- knav:end -->", before=True)
    course = cat.courses.get(path.parent.name)
    if course and course.published and path.parent.parent == KNOWLEDGE:
        page = re.sub(r'(<p class="section__text">You will be able to [^<]*</p>\n)', lambda m: m.group(1) + (
            f'      <p class="section__text"><a href="{url(f"{NOTES_DIR}/{course.slug}")}">Course notes</a>:'
            " every lesson's summary and words on one page, ready to print.</p>\n"), page, count=1)
    return page


def pages() -> list[tuple[Path, str]]:
    cat = load_catalog()
    problems = cat.problems + site_problems(cat)
    if problems:
        raise SystemExit("knowledge catalog:\n  " + "\n  ".join(problems))
    shell = site_shell()
    home = write_home(cat)
    out = ([write_lesson(cat, x, shell) for x in cat.lessons if state(x) != "planned"] + [home]
           + [write_track(cat, i) for i in range(len(cat.tracks))]
           + [write_course(cat, c, home[1]) for c in published(cat)] + learner_pages(cat, home[1])
           + [write_sitemap(cat)])
    return [(path, learner_pass(cat, path, page)) for path, page in out]


def stale(written: set[Path]) -> list[Path]:
    """Glossary range pages this script no longer writes (a range's last word went, or the ranges changed)."""
    return sorted(p for p in (KNOWLEDGE / "glossary").glob("*/index.html") if p not in written)


def main_check() -> list[Path]:
    """The files that differ from what this script would write, or that it would remove (empty when in step)."""
    out = pages()
    return ([path for path, page in out if not path.is_file() or path.read_text(encoding="utf-8") != page]
            + stale({path for path, _ in out}))


SHELL = re.compile(r"<!-- knav:(top|foot) -->.*?<!-- /knav:\1 -->", re.S)


def own_bytes(folder: Path) -> int:
    """C9's "own HTML and script" of a page folder: its .html and .js files, less the site shell this script
    copies into every page alike (knav:top, the skip link, header, menu and tabs; knav:foot, the footer).
    The learner pages (glossary, A to Z) are built on the Knowledge home without those markers, so the same
    header and footer (site_shell) are left out there too. Everything else counts: the head, any inline
    <style>, the drawings, and the generated crumbs, jump list, Words list, notes lines and pager. The kit
    is budgeted on its own (C9)."""
    top, foot = site_shell()

    def html(text: str) -> int:
        return len(SHELL.sub("", text).replace(top, "", 1).replace(foot, "", 1).encode())
    return sum(html(f.read_text(encoding="utf-8")) if f.suffix == ".html"
               else f.stat().st_size for f in folder.iterdir() if f.suffix in {".html", ".js"})


def live_bytes(cat: Catalog, lesson: Lesson) -> int:
    """own_bytes of a lesson's folder with its page as this script writes it once the lesson is live. Going
    live adds the prefetch, crumb, pager and JSON-LD links (600 to 720 bytes on the first five lessons), so a
    draft is held to the budget its live page will have (C9)."""
    row, course = replace(lesson, status="live"), cat.courses[lesson.course]
    lessons = tuple(row if x.id == lesson.id else x for x in course.lessons)
    live = replace(cat, courses={**cat.courses, course.slug: replace(course, lessons=lessons)})
    path, page = write_lesson(live, row, site_shell())
    now = len(SHELL.sub("", path.read_text(encoding="utf-8")).encode())
    return own_bytes(path.parent) - now + len(SHELL.sub("", learner_pass(live, path, page)).encode())


def lesson_files(slug: str) -> tuple[Path, Path, Path]:
    """A lesson's own files (C21): its page, its fact-check file and its simulation sources' README."""
    root = SITE.parent
    return (KNOWLEDGE / slug / "index.html", root / "docs" / "knowledge-factcheck" / f"{slug}.md",
            root / "knowledge-src" / slug / "README.md")


def scaffold(course_slug: str, slug: str, today: str) -> list[Path]:
    """Start a planned lesson from the templates (C8, C25 item 2); never edits the catalog. A lesson folder
    whose catalog status is still "planned" is a draft (C21). Refuses, writing nothing, unless the course and a
    planned lesson with that slug exist and none of the lesson's files does."""
    cat = load_catalog()
    if cat.problems:
        raise SystemExit("knowledge catalog:\n  " + "\n  ".join(cat.problems))
    course = cat.courses.get(course_slug)
    if course is None:
        raise SystemExit(f"no course {course_slug!r} in scripts/knowledge_catalog/")
    lesson = next((x for x in course.lessons if x.slug == slug), None)
    if lesson is None:
        raise SystemExit(f"no lesson {slug!r} in {course_slug}.toml")
    if lesson.status != "planned":
        raise SystemExit(f"{slug} is {lesson.status} in {course_slug}.toml; new starts a planned lesson only")
    files = lesson_files(slug)
    if any(f.exists() for f in (files[0].parent, *files[1:])):
        raise SystemExit(f"{slug} is already started: " + ", ".join(
            str(f.relative_to(SITE.parent)) for f in (files[0].parent, *files[1:]) if f.exists()))
    page = (TEMPLATES / "lesson.html").read_text(encoding="utf-8")
    keep = {"warm-up"} if lesson.number >= 3 else set()  # C8 item 3: a warm-up from lesson 3 on
    keep |= {f"kit:{c}" for c in lesson.kit}
    page = re.sub(r"<!--\[([\w:-]+)\]-->(.*?)<!--\[/\1\]-->\n?",
                  lambda m: m.group(2) + "\n" if m.group(1) in keep else "", page, flags=re.S)
    page = (page.replace("[[title]]", esc(lesson.title)).replace("[[slug]]", slug)
            .replace("[[tagline]]", html.escape(lesson.tagline) or "{{fill: a tagline, set in the catalog}}"))
    texts = [page] + [(TEMPLATES / name).read_text(encoding="utf-8").replace("[[title]]", lesson.title)
                      .replace("[[slug]]", slug).replace("[[date]]", today) for name in ("factcheck.md", "src-readme.md")]
    for path, text in zip(files, texts):
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
    return list(files)


def write_all() -> int:
    out = pages()
    for path, page in out:
        if not path.is_file() or path.read_text(encoding="utf-8") != page:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(page, encoding="utf-8")
            print(f"wrote: {path.relative_to(SITE.parent)}")
    for path in stale({path for path, _ in out}):
        path.unlink()
        if not any(path.parent.iterdir()):
            path.parent.rmdir()
        print(f"removed: {path.relative_to(SITE.parent)}")
    return 0


def main() -> int:
    if sys.argv[1:2] == ["new"]:
        if len(sys.argv) != 4:
            raise SystemExit("usage: python3 scripts/knowledge_nav.py new <course> <slug>")
        for path in scaffold(sys.argv[2], sys.argv[3], datetime.date.today().isoformat()):
            print(f"created: {path.relative_to(SITE.parent)}")
        lesson = next(x for x in load_catalog().lessons if x.slug == sys.argv[3])
        if "quiz" not in lesson.kit or not {"stepper", "wave", "fsm"} & set(lesson.kit):
            print(f"note: the catalog's kit for {lesson.id} is {list(lesson.kit)}; every lesson uses quiz and, for"
                  " its central picture, at least one of stepper, wave and fsm, set in the catalog by its own"
                  " change, never by a lesson pull request")
        return write_all()
    if sys.argv[1:2] == ["guard"]:
        problems = lesson_pr_problems([line.strip() for line in sys.stdin if line.strip()])
        for problem in problems:
            print(problem)
        return 1 if problems else 0
    if "--check" in sys.argv[1:]:
        stale = main_check()
        for path in stale:
            print(f"differs: {path.relative_to(SITE.parent)}")
        return 1 if stale else 0
    return write_all()


if __name__ == "__main__":
    raise SystemExit(main())
