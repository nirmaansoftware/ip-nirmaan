"""The learner pages (council record 2026-12-07: C3 reserved paths, C14 glossary, A to Z and print, G9 the
A to Z ceiling; W0-9): the glossary (an index and one page per range of first letters, so that no page
outgrows the 45,000-byte budget as lessons publish), the A to Z and its filter, the course notes, the print
stylesheet and the JSON-LD, all written by scripts/knowledge_nav.py from the lessons and the catalog."""
from __future__ import annotations

import html
import importlib.util
import json
import re
import shutil
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
SITE = ROOT / "site"
KNOWLEDGE = SITE / "knowledge"
SITE_URL = "https://ip.nirmaan.online"

# The council gives the A to Z "its own byte ceiling" (C14) without a number, and outgrowing it is gate G9
# (a new meeting before any fetched index). Until that meeting sets one, it is the lesson budget (C9):
# the page's own HTML and script, less the shared shell, within 45,000 bytes; its script within 4,000.
A_Z_CEILING = 150_000
PAGE_BUDGET = 45_000  # C9, every glossary page alike
OWN_SCRIPT_CEILING = 4_000
BANNED_FIELDS = ("credential", "rating", "review", "offer", "price")


def _load(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = mod  # dataclasses look their module up here
    spec.loader.exec_module(mod)
    return mod


NAV = _load("knowledge_nav", ROOT / "scripts" / "knowledge_nav.py")
BANNED_JS = _load("knowledge_kit_rules", ROOT / "tests" / "test_knowledge_kit.py").BANNED_JS
CAT = NAV.load_catalog()
LIVE = [x for x in CAT.lessons if x.status == "live"]
PUBLISHED = [c for c in CAT.courses.values() if c.published]
DFN_ID = re.compile(r'<dfn\b[^>]*\bid="([^"]+)"[^>]*>(.*?)</dfn>', re.S)


def _read(url: str) -> str:
    return (SITE / url.strip("/") / "index.html").read_text(encoding="utf-8")


def _main(page: str) -> str:
    main = page[page.index("<main"):page.index("</main>")]
    return re.sub(r"<!-- knav:(\w+) -->.*?<!-- /knav:\1 -->", "", main, flags=re.S)


RANGE = re.compile(r'<li><a href="(/knowledge/glossary/([^/"]+)/)" data-words="([^"]*)">([^<]+)</a> '
                    r'<span class="kaz__kind">(\d+) words?</span></li>')
ENTRY = re.compile(r'<div class="kgloss__item" id="([^"]+)"><dt>([^<]+)</dt><dd>[^<]*<a href="([^"]+)">')


def _ranges(page: str | None = None) -> list[tuple[str, str, list[str], str, int]]:
    """(page url, range, the word ids its link carries, label, count) for every range the index lists."""
    return [(u, k, ids.split(), label, int(n))
            for u, k, ids, label, n in RANGE.findall(page or _read("/knowledge/glossary/"))]


def _glossary() -> list[tuple[str, str, str, str]]:
    """(range page, entry id, word, link back) for every glossary entry, range by range."""
    return [(u, *e) for u, *_ in _ranges() for e in ENTRY.findall(_read(u))]


def _glossary_over_budget(knowledge: Path) -> list[str]:
    """Every glossary page (the index and each range page) over the budget, named, with its weight."""
    folders = [knowledge / "glossary", *sorted(p.parent for p in (knowledge / "glossary").glob("*/index.html"))]
    return [f"/{f.relative_to(knowledge.parent).as_posix()}/ is {NAV.own_bytes(f)} bytes, over {PAGE_BUDGET}:"
            " split its range (GLOSSARY_RANGES) in a pull request of its own (C9)" for f in folders if NAV.own_bytes(f) > PAGE_BUDGET]


def test_the_learner_paths_are_reserved_and_generated() -> None:
    assert {"glossary", "a-z", "notes"} <= NAV.RESERVED and set(NAV.LEARNER) | {NAV.NOTES_DIR} <= NAV.RESERVED
    written = {path for path, _ in NAV.pages()}
    for url in NAV.learner_urls(CAT):
        assert SITE / url.strip("/") / "index.html" in written, url
    assert NAV.main_check() == [], "run python3 scripts/knowledge_nav.py"


def test_every_live_definition_is_in_the_glossary_once_and_links_back() -> None:
    entries = [e[1:] for e in _glossary()]
    links = [href for _, _, href in entries]
    assert len(links) == len(set(links)) and len({e[0] for e in entries}) == len(entries)
    want = []
    for lesson in LIVE:
        page = _read(lesson.url)
        for anchor, word in DFN_ID.findall(_main(page)):
            want.append(f"{lesson.url}#{anchor}")
            entry = next(e for e in entries if e[2] == f"{lesson.url}#{anchor}")
            assert entry[1].casefold() == re.sub(r"<[^>]+>", "", word).casefold(), entry
            assert page.count(f'id="{anchor}"') == 1, (lesson.slug, anchor)
    assert sorted(links) == sorted(want), "the glossary is exactly the live lessons' <dfn>s"
    words = [word.casefold() for _, word, _ in entries]
    assert len(words) == len(set(words))


def test_the_glossary_ranges_cover_every_first_character_once() -> None:
    chars = [c for r in NAV.GLOSSARY_RANGES for c in map(chr, range(ord(r[0]), ord(r[-1]) + 1))]
    assert chars == list("0123456789abcdefghijklmnopqrstuvwxyz")


def test_the_glossary_is_one_page_per_range_of_ranges() -> None:
    ranges = _ranges()
    keys = [k for _, k, *_ in ranges]
    assert keys and keys == [r for r in NAV.GLOSSARY_RANGES if r in keys]
    # A page for each range that has words and for no other, nothing stale left behind.
    assert sorted(p.parent.name for p in (KNOWLEDGE / "glossary").glob("*/index.html")) == sorted(keys)
    for page, key, ids, label, count in ranges:
        entries = ENTRY.findall(_read(page))
        found = [gid for gid, _, _ in entries]
        assert found and found == ids and count == len(found), page  # the index's map is the page's words
        assert all(key[0] <= gid[0] <= key[-1] for gid in found) and label == key.upper(), page
        words = [word.casefold() for _, word, _ in entries]
        assert words == sorted(words), page
        assert f"{count} word{'s' * (count != 1)} from" in _read(page), page


def test_the_glossary_index_lists_the_ranges_and_sends_an_old_link_on() -> None:
    index = _read("/knowledge/glossary/")
    assert "kgloss__item" not in index, "the index holds the ranges only"
    total = sum(n for *_, n in _ranges())
    assert f"{total} words from " in index and total == len(_glossary())
    # With scripts off every range is a plain link; with scripts on an old /knowledge/glossary/#<word>
    # link moves to its range page, from the map the index carries (data-words). Nothing is fetched.
    assert '<script src="/knowledge/glossary/jump.js" defer></script>' in index
    script = (KNOWLEDGE / "glossary" / "jump.js").read_text(encoding="utf-8")
    assert len(script.encode()) <= OWN_SCRIPT_CEILING
    for label, pattern in BANNED_JS.items():
        assert not re.search(pattern, script), label
    assert "data-words" in script and "location.replace" in script
    assert sorted(p.name for p in (KNOWLEDGE / "glossary").iterdir() if p.is_file()) == ["index.html", "jump.js"]


def test_every_glossary_page_stays_within_the_page_budget() -> None:
    assert _glossary_over_budget(KNOWLEDGE) == []


def test_the_budget_guard_names_a_range_page_that_outgrows_it(site_copy: Path) -> None:
    _edit(site_copy / "wafer-to-chip" / "index.html", "</h1>", '</h1><p>A <dfn id="term-zz">zz top</dfn> is '
          + "very " * 9_500 + "long.</p>")
    for path, page in NAV.pages():
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(page, encoding="utf-8")
    over = _glossary_over_budget(site_copy)
    assert len(over) == 1 and over[0].startswith(f"/knowledge/glossary/{NAV.GLOSSARY_RANGES[-1]}/ is "), over


def test_a_word_that_starts_with_a_digit_is_on_the_0_9_page(site_copy: Path) -> None:
    _edit(site_copy / "wafer-to-chip" / "index.html", "</h1>", '</h1><p>An <dfn id="t8">8b/10b code</dfn> sends'
          " 8 bits as 10.</p>")
    out = dict(NAV.pages())
    digits = out[site_copy / "glossary" / "0-9" / "index.html"]
    assert '<div class="kgloss__item" id="8b-10b-code"><dt>8b/10b code</dt>' in digits
    assert "<title>Glossary: 0-9 · IP Nirmaan Knowledge</title>" in digits and "starts with a digit" in digits
    index = out[site_copy / "glossary" / "index.html"]
    assert _ranges(index)[0][:4] == ("/knowledge/glossary/0-9/", "0-9", ["8b-10b-code"], "0-9")
    assert '<a href="/knowledge/glossary/0-9/#8b-10b-code">8b/10b code</a>' in out[site_copy / "a-z" / "index.html"]


def test_a_range_page_no_longer_needed_is_stale(site_copy: Path) -> None:
    stale = site_copy / "glossary" / "q" / "index.html"
    stale.parent.mkdir()
    stale.write_text("old", encoding="utf-8")
    assert NAV.main_check() == [stale]


@pytest.fixture
def site_copy(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    site = tmp_path / "site"
    shutil.copytree(KNOWLEDGE, site / "knowledge")
    shutil.copy(SITE / "sitemap.xml", site / "sitemap.xml")
    monkeypatch.setattr(NAV, "SITE", site)
    monkeypatch.setattr(NAV, "KNOWLEDGE", site / "knowledge")
    return site / "knowledge"


def _built_glossary(knowledge: Path) -> str:
    """Every glossary range page as the generator would write it, run together."""
    return "".join(page for path, page in NAV.pages() if path.parent.parent == knowledge / "glossary")


def _edit(path: Path, old: str, new: str) -> None:
    text = path.read_text(encoding="utf-8")
    assert old in text
    path.write_text(text.replace(old, new, 1), encoding="utf-8")


def test_a_glossary_entry_carries_its_defining_sentence(site_copy: Path) -> None:
    _edit(site_copy / "wafer-to-chip" / "index.html", "</h1>", '</h1><p>One wafer holds hundreds of chips. Each'
          ' <b><dfn id="term-die">die</dfn></b> is one of them, still part of the wafer. It is cut out later.</p>')
    _edit(site_copy / "sand-to-wafer" / "index.html", "</h1>", '</h1><p>It cools. <dfn id="term-boule">Boule</dfn>'
          " is another word for an ingot.</p>")
    glossary = _built_glossary(site_copy)
    assert ('<div class="kgloss__item" id="die"><dt>Die</dt><dd>Each die is one of them, still part of the wafer. '
            '<a href="/knowledge/wafer-to-chip/#term-die">From From wafer to finished chip</a></dd></div>') in glossary
    # A sentence that starts with its word is cut at the sentence before it.
    assert "<dd>Boule is another word for an ingot. <a" in glossary


def test_two_definitions_of_one_word_fail_the_generator(site_copy: Path) -> None:
    for slug in ("wafer-to-chip", "sand-to-wafer"):
        _edit(site_copy / slug / "index.html", "</h1>", '</h1><p>A <dfn id="x">Die</dfn> is one chip.</p>')
    with pytest.raises(SystemExit, match=r"term 'die' is defined more than once"):
        NAV.pages()


def test_a_definition_needs_an_anchor(site_copy: Path) -> None:
    _edit(site_copy / "wafer-to-chip" / "index.html", "</h1>", "</h1><p>A <dfn>die</dfn> is one chip on the wafer.</p>")
    with pytest.raises(SystemExit, match=r"needs its text and an id"):
        NAV.pages()


def test_an_id_on_the_parent_anchors_a_definition(site_copy: Path) -> None:
    _edit(site_copy / "wafer-to-chip" / "index.html", "</h1>", '</h1><p>A <b id="die"><dfn>die</dfn></b> is one chip.</p>')
    glossary = _built_glossary(site_copy)
    assert '<dt>Die</dt><dd>A die is one chip. <a href="/knowledge/wafer-to-chip/#die">' in glossary


def test_check_covers_the_learner_pages(site_copy: Path) -> None:
    _edit(site_copy / "glossary" / "index.html", "Words, A to Z", "Words")
    (site_copy / "a-z" / "index.html").unlink()
    _edit(site_copy / "notes" / "chips-for-everyone" / "index.html", "Course notes", "Notes")
    assert sorted(p.relative_to(site_copy).as_posix() for p in NAV.main_check()) == [
        "a-z/index.html", "glossary/index.html", "notes/chips-for-everyone/index.html"]


def test_a_to_z_lists_exactly_the_live_lessons_courses_and_words() -> None:
    page = _read("/knowledge/a-z/")
    listed = re.findall(r'<li><a href="([^"]+)">([^<]+)</a> <span class="kaz__kind">(\w+)</span></li>', page)
    want = ([(x.url, x.title, "Lesson") for x in LIVE] + [(f"/knowledge/{c.slug}/", c.title, "Course") for c in PUBLISHED]
            + [(f"{page}#{gid}", word, "Word") for page, gid, word, _ in _glossary()])
    assert sorted(listed) == sorted(want)
    names = [name.casefold() for _, name, _ in listed]
    assert names == sorted(names)
    drafts = [x.url for x in CAT.lessons if NAV.state(x) != "live"]
    assert not any(href in drafts for href, _, _ in listed)
    # Every word links to its range page, never to the index (C14: the A to Z links into the glossary).
    assert not any(href.startswith("/knowledge/glossary/#") for href, _, _ in listed)


def test_a_to_z_works_without_scripts_and_stays_within_its_ceiling() -> None:
    page = _read("/knowledge/a-z/")
    # With scripts off the filter is hidden and every entry shows; nothing is fetched (G9).
    assert re.search(r'<div class="kaz" role="search" data-az hidden>', page)
    entries = re.search(r'<ul class="kaz__list" id="az-list" role="list">(.*?)</ul>', page, re.S).group(1)
    assert "hidden" not in entries and entries.count("<li>") >= len(LIVE) + len(PUBLISHED)
    assert '<script src="/knowledge/a-z/filter.js" defer></script>' in page
    script = (KNOWLEDGE / "a-z" / "filter.js").read_text(encoding="utf-8")
    shell = re.compile(r"<!-- knav:(top|foot) -->.*?<!-- /knav:\1 -->", re.S)
    weight = len(shell.sub("", page).encode()) + len(script.encode())
    assert len(script.encode()) <= OWN_SCRIPT_CEILING and weight <= A_Z_CEILING, weight
    assert sorted(p.name for p in (KNOWLEDGE / "a-z").iterdir()) == ["filter.js", "index.html"]


@pytest.mark.parametrize("label", sorted(BANNED_JS))
def test_the_filter_script_uses_no_banned_api(label: str) -> None:
    script = (KNOWLEDGE / "a-z" / "filter.js").read_text(encoding="utf-8")
    assert not re.search(BANNED_JS[label], script), label
    assert "document.write" not in script


def test_notes_pages_exist_only_for_published_courses() -> None:
    folders = sorted(p.parent.name for p in (KNOWLEDGE / "notes").glob("*/index.html"))
    assert folders == sorted(c.slug for c in PUBLISHED)
    assert not (KNOWLEDGE / "notes" / "index.html").exists()
    for course in PUBLISHED:
        page = _read(f"/knowledge/notes/{course.slug}/")
        main = _main(page)
        assert re.findall(r'<h2 class="kroute__course" id="n-[^"]+">\d+\. <a href="([^"]+)">', main) == [
            x.url for x in course.live]
        recaps = sum(bool(re.search(r'<section[^>]*\bid="in-one-minute"', _read(x.url))) for x in course.live)
        missing = main.count('This lesson has no "In one minute" section yet.')
        assert missing == len(course.live) - recaps
        assert f'{recaps} of {len(course.live)} lessons have an "In one minute" section' in main
        terms = [e for e in _glossary() if any(e[3].startswith(x.url) for x in course.live)]
        assert main.count('<div class="kgloss__item"><dt>') == len(terms)
        assert f'<a href="/knowledge/notes/{course.slug}/">Course notes</a>' in _read(f"/knowledge/{course.slug}/")


def test_notes_carry_a_lesson_s_in_one_minute_section(site_copy: Path) -> None:
    _edit(site_copy / "inside-a-chip" / "index.html", '<section class="band alt sources" id="sources"',
          '<section class="band" id="in-one-minute"><div class="wrap"><h2>In one minute</h2>'
          '<ul><li>Chips are <a href="#s1">switches</a>.</li></ul></div></section>\n<section class="band alt sources" id="sources"')
    notes = dict(NAV.pages())[site_copy / "notes" / "chips-for-everyone" / "index.html"]
    assert '<ul><li>Chips are <a href="/knowledge/inside-a-chip/#s1">switches</a>.</li></ul>' in notes
    assert "1 of 12 lessons have" in notes


def _ld(page: str) -> dict:
    blocks = re.findall(r'<script type="application/ld\+json">(.*?)</script>', page, re.S)
    assert len(blocks) == 1 and "</" not in blocks[0]
    return json.loads(blocks[0])


def _fields(node, out: list) -> list:
    if isinstance(node, dict):
        for key, value in node.items():
            out.append(key)
            if key == "@type":
                out.append(value)
            _fields(value, out)
    elif isinstance(node, list):
        for value in node:
            _fields(value, out)
    return out


KNOWLEDGE_PAGES = sorted("/" + p.parent.relative_to(SITE).as_posix() + "/" for p in KNOWLEDGE.glob("**/index.html"))


@pytest.mark.parametrize("url", KNOWLEDGE_PAGES)
def test_structured_data_parses_and_never_claims_a_credential_rating_or_price(url: str) -> None:
    page = _read(url)
    data = _ld(page)
    assert data["@context"] == "https://schema.org"
    graph = {node["@type"]: node for node in data["@graph"]}
    crumbs = re.search(r'<nav aria-label="Breadcrumb" class="crumbs mono">(.*?)</nav>', page, re.S).group(1)
    visible = re.findall(r'<a href="([^"]+)">([^<]+)</a>', crumbs)
    names = [(item["item"], item["name"]) for item in graph["BreadcrumbList"]["itemListElement"]]
    assert names[:-1] == [(SITE_URL + h, n) for h, n in visible] and names[-1][0] == SITE_URL + url
    assert [i["position"] for i in graph["BreadcrumbList"]["itemListElement"]] == list(range(1, len(names) + 1))
    lesson = next((x for x in CAT.lessons if x.url == url), None)
    course = next((c for c in PUBLISHED if f"/knowledge/{c.slug}/" == url), None)
    kinds = {"BreadcrumbList"} | ({"LearningResource"} if lesson else set()) | ({"Course"} if course else set())
    assert set(graph) == kinds, url
    for kind in kinds - {"BreadcrumbList"}:
        assert graph[kind]["isAccessibleForFree"] is True and graph[kind]["url"] == SITE_URL + url
    if course:
        assert [p["url"] for p in graph["Course"]["hasPart"]] == [SITE_URL + x.url for x in course.live]
    if lesson and lesson.status == "live":
        assert graph["LearningResource"]["isPartOf"]["url"] == f"{SITE_URL}/knowledge/{lesson.course}/"
    elif lesson:  # a draft names no course it is part of
        assert "isPartOf" not in graph["LearningResource"], url
    fields = [str(f).casefold() for f in _fields(data, [])]
    assert not [f for f in fields if any(b in f for b in BANNED_FIELDS)], url


def test_the_learner_pages_are_findable_and_linked_from_the_knowledge_home() -> None:
    sitemap = (SITE / "sitemap.xml").read_text(encoding="utf-8")
    home = _read("/knowledge/")
    region = re.search(r"<!-- knav:lookup -->(.*?)<!-- /knav:lookup -->", home, re.S).group(1)
    ranges = [u for u, *_ in _ranges()]
    assert ranges and set(ranges) <= set(NAV.learner_urls(CAT))
    assert re.findall(r'<a href="([^"]+)">', region) == [u for u in NAV.learner_urls(CAT) if u not in ranges]
    for url in NAV.learner_urls(CAT):
        page = _read(url)
        assert f"<loc>{SITE_URL}{url}</loc>" in sitemap, url
        assert f'rel="canonical" href="{SITE_URL}{url}"' in page and "noindex" not in page, url
        assert f'property="og:url" content="{SITE_URL}{url}"' in page, url
        title = re.search(r"<title>([^<]+)</title>", page).group(1)
        assert re.search(rf'property="og:title" content="{re.escape(html.escape(title))}"', page), url
        assert page.count("<h1") == 1 and re.search(r'<meta name="description" content="[^"]+"', page), url
        assert re.search(r'<a class="ktabs__link" href="/knowledge/" aria-current="true">Start</a>', page), url
    for url, key, _, label, _ in _ranges():
        page = _read(url)
        crumbs = re.search(r'<nav aria-label="Breadcrumb" class="crumbs mono">(.*?)</nav>', page, re.S).group(1)
        assert re.findall(r'<a href="([^"]+)">', crumbs) == ["/", "/knowledge/", "/knowledge/glossary/"], url
        assert f'<li aria-current="page">Glossary: {label}</li>' in crumbs, url
        assert f"<title>Glossary: {label} · IP Nirmaan Knowledge</title>" in page, url


def test_print_hides_navigation_opens_folds_and_shows_source_addresses() -> None:
    css = (SITE / "styles.css").read_text(encoding="utf-8")
    pages_layer = css[:css.index("@layer motion {")]
    rule = re.search(r"@media print \{(.*?)\n  \}", pages_layer, re.S).group(1)
    for part in (".nav", ".menu", ".ktabs", ".crumbs", ".jump", ".pager", ".kend", ".footer", ".kaz", "button"):
        assert re.search(rf"{re.escape(part)}\b", rule.split("display: none")[0]), part
    assert "details::details-content" in rule
    assert re.search(r'#sources a\[href\^="http"\]::after \{ content: " \(" attr\(href\) "\)"', rule)
    # Printed pages are light whatever the theme; the kit opens Go deeper too where a page loads it.
    assert re.search(r"@media print \{\s*:root:has\(> body\.page--knowledge\) \{[^}]*--paper: #FFFFFF", css)
    assert "beforeprint" in (KNOWLEDGE / "kit" / "v1" / "core.js").read_text(encoding="utf-8")
