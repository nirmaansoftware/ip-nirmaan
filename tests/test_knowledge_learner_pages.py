"""The learner pages (council record 2026-12-07: C3 reserved paths, C14 glossary, A to Z and print, G9 the
A to Z ceiling; W0-9): the glossary, the A to Z and its filter, the course notes, the print stylesheet and
the JSON-LD, all written by scripts/knowledge_nav.py from the lessons and the catalog."""
from __future__ import annotations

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
A_Z_CEILING = 45_000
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


def _glossary() -> list[tuple[str, str, str]]:
    """(entry id, word, link back) for every glossary entry."""
    return re.findall(r'<div class="kgloss__item" id="([^"]+)"><dt>([^<]+)</dt><dd>[^<]*<a href="([^"]+)">',
                      _read("/knowledge/glossary/"))


def test_the_learner_paths_are_reserved_and_generated() -> None:
    assert {"glossary", "a-z", "notes"} <= NAV.RESERVED and set(NAV.LEARNER) | {NAV.NOTES_DIR} <= NAV.RESERVED
    written = {path for path, _ in NAV.pages()}
    for url in NAV.learner_urls(CAT):
        assert SITE / url.strip("/") / "index.html" in written, url
    assert NAV.main_check() == [], "run python3 scripts/knowledge_nav.py"


def test_every_live_definition_is_in_the_glossary_once_and_links_back() -> None:
    entries = _glossary()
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
    assert words == sorted(words) and len(words) == len(set(words))


@pytest.fixture
def site_copy(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    site = tmp_path / "site"
    shutil.copytree(KNOWLEDGE, site / "knowledge")
    shutil.copy(SITE / "sitemap.xml", site / "sitemap.xml")
    monkeypatch.setattr(NAV, "SITE", site)
    monkeypatch.setattr(NAV, "KNOWLEDGE", site / "knowledge")
    return site / "knowledge"


def _edit(path: Path, old: str, new: str) -> None:
    text = path.read_text(encoding="utf-8")
    assert old in text
    path.write_text(text.replace(old, new, 1), encoding="utf-8")


def test_a_glossary_entry_carries_its_defining_sentence(site_copy: Path) -> None:
    _edit(site_copy / "wafer-to-chip" / "index.html", "</h1>", '</h1><p>One wafer holds hundreds of chips. Each'
          ' <b><dfn id="term-die">die</dfn></b> is one of them, still part of the wafer. It is cut out later.</p>')
    _edit(site_copy / "sand-to-wafer" / "index.html", "</h1>", '</h1><p>It cools. <dfn id="term-boule">Boule</dfn>'
          " is another word for an ingot.</p>")
    glossary = dict(NAV.pages())[site_copy / "glossary" / "index.html"]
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
    glossary = dict(NAV.pages())[site_copy / "glossary" / "index.html"]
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
            + [(f"/knowledge/glossary/#{gid}", word, "Word") for gid, word, _ in _glossary()])
    assert sorted(listed) == sorted(want)
    names = [name.casefold() for _, name, _ in listed]
    assert names == sorted(names)
    drafts = [x.url for x in CAT.lessons if NAV.state(x) != "live"]
    assert not any(href in drafts for href, _, _ in listed)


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
        terms = [e for e in _glossary() if any(e[2].startswith(x.url) for x in course.live)]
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
    assert re.findall(r'<a href="([^"]+)">', region) == NAV.learner_urls(CAT)
    for url in NAV.learner_urls(CAT):
        page = _read(url)
        assert f"<loc>{SITE_URL}{url}</loc>" in sitemap, url
        assert f'rel="canonical" href="{SITE_URL}{url}"' in page and "noindex" not in page, url
        assert page.count("<h1") == 1 and re.search(r'<meta name="description" content="[^"]+"', page), url
        assert re.search(r'<a class="ktabs__link" href="/knowledge/" aria-current="true">Start</a>', page), url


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
