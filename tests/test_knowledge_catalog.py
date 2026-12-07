"""The Knowledge catalog (scripts/knowledge_catalog/) and what knowledge_nav.py makes of it (council
record 2026-12-07: C3 slugs, C6 prerequisites, C20 catalog and numbering, C21 drafts and the path guard)."""
from __future__ import annotations

import importlib.util
import re
import shutil
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
SITE = ROOT / "site"
KNOWLEDGE = SITE / "knowledge"


def _knav():
    spec = importlib.util.spec_from_file_location("knowledge_nav", ROOT / "scripts" / "knowledge_nav.py")
    mod = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = mod  # dataclasses look their module up here
    spec.loader.exec_module(mod)
    return mod


NAV = _knav()
CAT = NAV.load_catalog()


def test_catalog_schema_and_every_lesson_folder_is_a_catalog_entry() -> None:
    assert CAT.problems == [] and NAV.site_problems(CAT) == []
    ids = [lesson.id for lesson in CAT.lessons]
    slugs = [t.slug for t in CAT.tracks] + list(CAT.courses) + [lesson.slug for lesson in CAT.lessons]
    assert len(ids) == len(set(ids)) and len(slugs) == len(set(slugs)) and not set(slugs) & NAV.RESERVED
    assert {lesson.status for lesson in CAT.lessons} <= set(NAV.STATUSES)
    assert {lesson.level for lesson in CAT.lessons} <= set(NAV.LEVELS)
    assert set(NAV.LEVELS.values()) == {"For anyone", "For students", "For engineers"}
    published = {c.slug for c in CAT.courses.values() if c.published}
    for folder in (p.parent.name for p in KNOWLEDGE.glob("*/index.html")):
        if folder in NAV.LEARNER:  # the glossary and the A to Z (tests/test_knowledge_learner_pages.py)
            continue
        assert folder in slugs and (folder in published or folder not in CAT.courses), folder


def test_the_whole_curriculum_map_is_seeded() -> None:
    # 37 courses and 241 lessons through Wave 5, 2 later courses (10 lessons), and the 12 live lessons.
    assert len(CAT.courses) == 40
    assert len(list((ROOT / "scripts" / "knowledge_catalog").glob("*.toml"))) == 41
    assert sum(lesson.status == "planned" for lesson in CAT.lessons) == 251
    assert [t.label for t in CAT.tracks] == ["How chips work", "Making chips", "Chip IP", "Chip design",
                                             "Who makes what"]
    design = next(t for t in CAT.tracks if t.slug == "designing-chips")
    assert [name for name, _ in design.groups] == ["Designing", "Checking", "Building"]


def test_the_first_release_courses_are_seeded() -> None:
    assert [lesson.slug for lesson in CAT.lessons if lesson.status == "live"] == [
        "inside-a-chip", "kinds-of-chips", "sand-to-wafer", "india-sand-to-chips", "how-chips-get-printed",
        "wafer-to-chip", "what-is-chip-ip", "how-chips-talk", "idea-to-tape-out", "checking-a-chip",
        "chip-business-map", "india-chip-companies"]
    assert len(CAT.courses["digital-logic"].lessons) == 8
    assert len(CAT.courses["clocks-flip-flops-and-timing"].lessons) == 9


def _catalog(tmp_path: Path, lessons: str, extra: str = "") -> Path:
    (tmp_path / "tracks.toml").write_text(
        'start = []\n[[tracks]]\nslug = "t"\nlabel = "T"\ntagline = "T."\ncourses = ["c"]\n' + extra)
    (tmp_path / "c.toml").write_text(f'title = "C"\nlevel = "S"\nlessons = [\n{lessons}\n]\n')
    return tmp_path


def _lesson(n: int, extra: str = "") -> str:
    return f'  {{id = "c-{n}", slug = "l{n}", title = "L{n}", level = "S", status = "planned"{extra}}},'


def test_a_prerequisite_must_come_earlier_in_the_route(tmp_path: Path) -> None:
    good = "\n".join([_lesson(1), _lesson(2, ', prerequisites = ["c-1"]'), _lesson(3)])
    assert NAV.load_catalog(_catalog(tmp_path, good)).problems == []
    bad = "\n".join([_lesson(1, ', prerequisites = ["c-2"]'), _lesson(2), _lesson(3)])
    assert any("prerequisite c-2" in p for p in NAV.load_catalog(_catalog(tmp_path, bad)).problems)
    unknown = "\n".join([_lesson(1, ', prerequisites = ["nope"]'), _lesson(2), _lesson(3)])
    assert any("prerequisite nope" in p for p in NAV.load_catalog(_catalog(tmp_path, unknown)).problems)


def test_schema_problems_are_reported(tmp_path: Path) -> None:
    rows = "\n".join([_lesson(1), _lesson(1).replace('"l1"', '"glossary"'),
                      _lesson(3, "").replace('"planned"', '"soon"').replace('"S"', '"Expert"')])
    problems = NAV.load_catalog(_catalog(tmp_path, rows)).problems
    for want in ("id used twice", "'glossary' is not allowed", "status 'soon'", "level 'Expert'"):
        assert any(want in p for p in problems), want
    half = "\n".join([_lesson(1).replace('"planned"', '"live"'), _lesson(2), _lesson(3)])
    assert any("all its lessons or none" in p for p in NAV.load_catalog(_catalog(tmp_path, half)).problems)
    (tmp_path / "stray.toml").write_text('title = "S"\nlevel = "S"\nlessons = []\n')
    assert any("stray.toml: not placed" in p for p in NAV.load_catalog(_catalog(tmp_path, _lesson(1))).problems)


def test_start_with_must_name_a_lesson(tmp_path: Path) -> None:
    rows = "\n".join([_lesson(1), _lesson(2), _lesson(3)])
    for name, ok in (("l2", True), ("c", False), ("t", False)):
        folder = _catalog(tmp_path, rows)
        text = (folder / "c.toml").read_text()
        (folder / "c.toml").write_text(f'start_with = "{name}"\n' + text)
        assert any("start_with" in p for p in NAV.load_catalog(folder).problems) is not ok, name


def test_the_home_builds_when_no_course_is_published(tmp_path: Path) -> None:
    cat = NAV.load_catalog(_catalog(tmp_path, "\n".join([_lesson(1), _lesson(2), _lesson(3)])))
    assert cat.problems == [] and NAV.published(cat) == []
    _, page = NAV.write_home(cat)
    assert "Start with the first course" not in page


def _sitemap_urls() -> list[str]:
    return [u.removeprefix(NAV.SITE_URL) for u in
            re.findall(r"<loc>([^<]+)</loc>", (SITE / "sitemap.xml").read_text(encoding="utf-8"))]


def test_sitemap_is_exactly_the_live_pages() -> None:
    live = ["/", "/knowledge/", *(f"/knowledge/{t.slug}/" for t in CAT.tracks)]
    for course in CAT.courses.values():
        if course.published:
            live += [f"/knowledge/{course.slug}/", *(lesson.url for lesson in course.lessons)]
    live += ["/knowledge/a-z/", "/knowledge/glossary/"]
    live += [f"/knowledge/notes/{c.slug}/" for c in CAT.courses.values() if c.published]
    assert _sitemap_urls() == live
    for url in live[1:]:
        assert (SITE / url.strip("/") / "index.html").is_file(), url


def test_planned_lessons_appear_nowhere() -> None:
    planned = {lesson.url for lesson in CAT.lessons if NAV.state(lesson) == "planned"}
    text = "\n".join(p.read_text(encoding="utf-8") for p in SITE.rglob("*.html"))
    linked = set(re.findall(r'href="(/knowledge/[^"#]+/)', text))
    assert not linked & planned
    unpublished = [c for c in CAT.courses.values() if not c.published]
    assert not linked & {f"/knowledge/{c.slug}/" for c in unpublished}
    assert "coming soon" not in text.lower()


# A course that exists only in a copied catalog, so the tests that draft or start a lesson hold whichever
# real lessons have been built: four planned lessons, ids tc-01 to tc-04, placed first in the first track.
TEST_COURSE, TEST_TITLE = "test-course", "Test course"
TEST_LESSONS = ("test-lesson-one", "test-lesson-two", "test-lesson-three", "test-lesson-four")


def add_test_course(catalog: Path) -> None:
    rows = "\n".join(f'  {{id = "tc-0{n}", slug = "{slug}", title = "Test lesson {n}"}},'
                     for n, slug in enumerate(TEST_LESSONS, 1))
    (catalog / f"{TEST_COURSE}.toml").write_text(f'title = "{TEST_TITLE}"\nlevel = "S"\nlessons = [\n{rows}\n]\n',
                                                 encoding="utf-8")
    tracks = catalog / "tracks.toml"
    text = tracks.read_text(encoding="utf-8")
    assert "\ncourses = [" in text
    tracks.write_text(text.replace("\ncourses = [", f'\ncourses = ["{TEST_COURSE}", ', 1), encoding="utf-8")


@pytest.fixture
def draft_site(tmp_path: Path, monkeypatch: pytest.MonkeyPatch):
    """A copy of site/knowledge with one new lesson folder, as a lesson pull request would add it, for
    lesson 3 of the test course (so it holds whichever real lessons exist)."""
    site = tmp_path / "site"
    shutil.copytree(KNOWLEDGE, site / "knowledge")
    shutil.copy(SITE / "sitemap.xml", site / "sitemap.xml")
    shutil.copytree(NAV.CATALOG, tmp_path / "catalog")
    add_test_course(tmp_path / "catalog")
    monkeypatch.setattr(NAV, "CATALOG", tmp_path / "catalog")
    draft = next(lesson for lesson in NAV.load_catalog().lessons if lesson.slug == TEST_LESSONS[2])
    (site / "knowledge" / draft.slug).mkdir()
    shutil.copy(KNOWLEDGE / "inside-a-chip" / "index.html", site / "knowledge" / draft.slug / "index.html")
    monkeypatch.setattr(NAV, "SITE", site)
    monkeypatch.setattr(NAV, "KNOWLEDGE", site / "knowledge")
    return site, draft


def test_a_draft_is_noindex_unlinked_and_changes_no_other_file(draft_site) -> None:
    site, draft = draft_site
    assert NAV.state(draft) == "draft"
    written = {path: page for path, page in NAV.pages()}
    page = written[site / "knowledge" / draft.slug / "index.html"]
    head = re.search(r"<!-- knav:head -->(.*?)<!-- /knav:head -->", page, re.S).group(1)
    assert '<meta name="robots" content="noindex" />' in head and "prefetch" not in head
    assert f"Lesson 3 of 4 in {TEST_TITLE}" in page
    assert f"Draft: this lesson belongs to {TEST_TITLE}, a course that is not yet published." in page
    assert f'href="/knowledge/{TEST_COURSE}/"' not in page  # the course page does not exist yet
    pager = re.search(r'<nav class="pager".*?</nav>', page, re.S).group(0)
    assert re.findall(r'href="([^"]+)" rel="(?:prev|next)"', pager) == ["/knowledge/"]
    for path, other in written.items():
        if path.parent.name != draft.slug:
            assert draft.url not in other, path
            # A lesson pull request touches only its own folder: every shared page stays as it is.
            assert other == (ROOT / path.relative_to(site.parent)).read_text(encoding="utf-8"), path


def test_lesson_pr_path_guard() -> None:
    ok = ["site/knowledge/gates-and-truth-tables/index.html", "site/knowledge/gates-and-truth-tables/gates.js",
          "docs/knowledge-factcheck/gates-and-truth-tables.md", "knowledge-src/gates-and-truth-tables/and.v"]
    assert NAV.lesson_pr_problems(ok, CAT) == []
    two = ok + ["site/knowledge/bits-binary-and-hex/index.html"]
    assert NAV.lesson_pr_problems(two, CAT) == []
    shared = ok + ["site/sitemap.xml", "scripts/knowledge_catalog/digital-logic.toml", "site/knowledge/index.html"]
    assert [p.split(":")[0] for p in NAV.lesson_pr_problems(shared, CAT)] == shared[4:]
    assert NAV.lesson_pr_problems(["site/knowledge/digital-logic/index.html"], CAT)  # a course page
    assert NAV.lesson_pr_problems(["site/knowledge/no-such-lesson/index.html"], CAT)
    three = two + ["docs/knowledge-factcheck/k-maps.md"]
    assert any("most is two" in p for p in NAV.lesson_pr_problems(three, CAT))
    mixed = ok + ["site/knowledge/latches/index.html"]
    assert any("more than one course" in p for p in NAV.lesson_pr_problems(mixed, CAT))


def test_headings_keep_powers_and_indexes_as_plain_text() -> None:
    assert NAV.plain("A truth table lists every row: 2<sup>n</sup> of them") == (
        "A truth table lists every row: 2^n of them")
    assert NAV.plain("2<sup>10</sup> and t<sub>PD</sub> &amp; more") == "2^(10) and t_(PD) & more"


def test_reading_time_skips_drawn_tables_and_counts_written_ones(tmp_path: Path, monkeypatch) -> None:
    prose = "<p>" + "word " * 400 + "</p>"
    cells = "".join(f"<tr><td>{n}</td><td>row {n}</td></tr>" for n in range(200))
    drawn = f'<table class="kd-table kd-states-table" id="r-table"><caption>All</caption>{cells}</table>'
    written = f'<table class="facts"><caption>All</caption>{cells}</table>'
    monkeypatch.setattr(NAV, "KNOWLEDGE", tmp_path)
    lesson = NAV.Lesson(id="t", slug="t", title="T", level="S", status="draft", course="c", number=1)
    (tmp_path / "t").mkdir()
    for table, want in ((drawn, 2), (written, 5)):  # 400 words; 400 plus 601 in the written table
        (tmp_path / "t" / "index.html").write_text(f"<main>{prose}{table}</main>", encoding="utf-8")
        assert NAV.minutes(lesson) == want
