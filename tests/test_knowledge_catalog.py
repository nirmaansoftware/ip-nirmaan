"""The Knowledge catalog (scripts/knowledge_catalog/) and what knowledge_nav.py makes of it (council
record 2026-12-07: C3 slugs, C6 prerequisites, C20 catalog and numbering, C21 drafts and the path guard; and
the founder's decision of 2026-12-07: a lesson is published on its own, a course is live once one lesson is)."""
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
    # 37 courses and 241 lessons through Wave 5, 2 later courses (10 lessons), and the 12 first-release
    # lessons: 263 in all, each planned or live (lessons are published one at a time, founder 2026-12-07).
    assert len(CAT.courses) == 40
    assert len(list((ROOT / "scripts" / "knowledge_catalog").glob("*.toml"))) == 41
    assert len(CAT.lessons) == 263 and {lesson.status for lesson in CAT.lessons} == {"planned", "live"}
    assert [t.label for t in CAT.tracks] == ["How chips work", "Making chips", "Chip IP", "Chip design",
                                             "Who makes what"]
    design = next(t for t in CAT.tracks if t.slug == "designing-chips")
    assert [name for name, _ in design.groups] == ["Designing", "Checking", "Building"]


def test_the_first_release_courses_are_seeded() -> None:
    live = [lesson for lesson in CAT.lessons if lesson.status == "live"]
    assert [lesson.slug for lesson in live[:12]] == [
        "inside-a-chip", "kinds-of-chips", "sand-to-wafer", "india-sand-to-chips", "how-chips-get-printed",
        "wafer-to-chip", "what-is-chip-ip", "how-chips-talk", "idea-to-tape-out", "checking-a-chip",
        "chip-business-map", "india-chip-companies"]
    # Every lesson published since belongs to a Wave 1 or Wave 2 course
    # (council/records/2026-12-07-knowledge-courses.md, C23).
    wave_1 = {"digital-logic", "clocks-flip-flops-and-timing"}
    wave_2 = {"verilog-and-systemverilog", "testbenches-from-zero", "electricity-for-chips",
              "state-machines-in-rtl", "testing-chips-in-the-factory"}
    assert wave_2 <= set(CAT.courses)
    # Courses published from 2026-12-28 on.
    later = {"buses-on-a-chip", "assertions", "functional-coverage",
             "systemverilog-for-verification", "constrained-random", "reusable-testbenches",
             "regressions-debug-and-triage", "clock-domain-crossing",
             "formal-verification",
             "verification-beyond-simulation",
             "is-it-done"}
    assert {lesson.course for lesson in live[12:]} <= wave_1 | wave_2 | later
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
    # One live lesson makes the course live (founder's decision 2026-12-07), so it needs a tagline and outcomes.
    half = "\n".join([_lesson(1, ', tagline = "T."').replace('"planned"', '"live"'), _lesson(2), _lesson(3)])
    assert NAV.load_catalog(_catalog(tmp_path, half)).problems == ["c.toml: a published course needs a tagline and outcomes"]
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
    live = ["/", "/veritriage/", "/evidence/", "/knowledge/", *(f"/knowledge/{t.slug}/" for t in CAT.tracks)]
    for course in CAT.courses.values():
        if course.published:
            live += [f"/knowledge/{course.slug}/", *(lesson.url for lesson in course.live)]
    live += ["/knowledge/a-z/", "/knowledge/glossary/"]
    live += [f"/knowledge/glossary/{p.parent.name}/" for p in sorted((SITE / "knowledge" / "glossary").glob("*/index.html"))]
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
    # "Coming soon" (no link) appears only where a live course still has lessons that are not live.
    partial = any(x.status != "live" for c in CAT.courses.values() if c.published for x in c.lessons)
    assert ("coming soon" in text.lower()) == partial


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


def _partial_site(tmp_path: Path, monkeypatch: pytest.MonkeyPatch, live: set[int]):
    """A copy of site/knowledge and the catalog with a three-lesson test course, every lesson with a page (a
    copy of an explainer, its <dfn> dropped so the glossary takes no second definition) and `live` lessons
    set to status "live" in the catalog (the founder's decision of 2026-12-07: one lesson is published at a time)."""
    site = tmp_path / "site"
    shutil.copytree(KNOWLEDGE, site / "knowledge")
    shutil.copy(SITE / "sitemap.xml", site / "sitemap.xml")
    shutil.copytree(NAV.CATALOG, tmp_path / "catalog")
    add_test_course(tmp_path / "catalog")
    rows = "\n".join(f'  {{id = "tc-0{n}", slug = "{slug}", title = "Test lesson {n}", tagline = "Tag {n}."'
                     + (', status = "live"' if n in live else "") + "},"
                     for n, slug in enumerate(TEST_LESSONS[:3], 1))
    (tmp_path / "catalog" / f"{TEST_COURSE}.toml").write_text(
        f'title = "{TEST_TITLE}"\nlevel = "S"\ntagline = "A course only the tests publish."\n'
        f'outcomes = "pass the tests."\nlessons = [\n{rows}\n]\n', encoding="utf-8")
    page = re.sub(r"</?dfn\b[^>]*>", "", (KNOWLEDGE / "inside-a-chip" / "index.html").read_text(encoding="utf-8"))
    for slug in TEST_LESSONS[:3]:
        (site / "knowledge" / slug).mkdir()
        (site / "knowledge" / slug / "index.html").write_text(page, encoding="utf-8")
    for name, value in (("CATALOG", tmp_path / "catalog"), ("SITE", site), ("KNOWLEDGE", site / "knowledge")):
        monkeypatch.setattr(NAV, name, value)
    return site, {x.number: x for x in NAV.load_catalog().courses[TEST_COURSE].lessons}


def test_one_live_lesson_publishes_its_course_and_only_itself(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    site, lessons = _partial_site(tmp_path, monkeypatch, live={2})
    cat = NAV.load_catalog()
    assert cat.problems == [] and NAV.site_problems(cat) == []
    assert [NAV.state(lessons[n]) for n in (1, 2, 3)] == ["draft", "live", "draft"]
    written = {path.relative_to(site).as_posix(): page for path, page in NAV.pages()}
    course_url, (one, two, three) = f"/knowledge/{TEST_COURSE}/", (lessons[n].url for n in (1, 2, 3))
    # The course is live: its track's tab lists it, and it has a page and notes.
    assert f'<a href="{course_url}">{TEST_TITLE}</a>' in written["knowledge/how-chips-work/index.html"]
    course = written[f"knowledge/{TEST_COURSE}/index.html"]
    items = re.findall(r"<li>(.*?)</li>", re.search(r'<ol class="kroute__lessons".*?</ol>', course, re.S).group(0))
    assert [re.sub(r"<[^>]+>|\s+·.*", "", i) for i in items] == [
        "Test lesson 1 Coming soon", f"Test lesson 2 {NAV.about(NAV.minutes(lessons[2]))}", "Test lesson 3 Coming soon"]
    assert re.findall(r'href="(/knowledge/test-[^"]+)"', course) == [two, two]  # the list and "Start with lesson 2"
    assert "Start with lesson 2" in course
    # Its count and minutes cover the same lessons: the live one.
    assert f"1 of 3 lessons live · {NAV.about(NAV.minutes(lessons[2]))} · " in course
    assert f"knowledge/notes/{TEST_COURSE}/index.html" in written
    # The live lesson: indexable, no draft line, and its pager steps over the drafts on both sides.
    page = written[f"knowledge/{TEST_LESSONS[1]}/index.html"]
    assert "noindex" not in page and 'class="kdraft"' not in page
    pager = re.search(r'<nav class="pager".*?</nav>', page, re.S).group(0)
    later = NAV.next_course(cat, cat.courses[TEST_COURSE])
    assert re.findall(r'href="([^"]+)" rel="(prev|next)"', pager) == [
        (course_url, "prev"), (f"/knowledge/{later.slug}/" if later else course_url, "next")]
    # The sitemap has the course, its one live lesson and its notes, and no draft.
    sitemap = written["sitemap.xml"]
    for want, there in ((course_url, True), (two, True), (f"/knowledge/notes/{TEST_COURSE}/", True),
                        (one, False), (three, False)):
        assert (f"<loc>{NAV.SITE_URL}{want}</loc>" in sitemap) is there, want
    # The drafts: noindex, a draft line, their own navigation only, and linked from no other page.
    for draft in (lessons[1], lessons[3]):
        page = written[f"knowledge/{draft.slug}/index.html"]
        assert '<meta name="robots" content="noindex" />' in page and "prefetch" not in page
        assert "Draft: this lesson is not yet published." in page
        pager = re.search(r'<nav class="pager".*?</nav>', page, re.S).group(0)
        assert re.findall(r'href="([^"]+)" rel="(?:prev|next)"', pager) == ["/knowledge/"]
        for path, other in written.items():
            if path != f"knowledge/{draft.slug}/index.html":
                assert f'href="{draft.url}"' not in other, (draft.slug, path)


def test_a_course_with_no_live_lesson_stays_hidden(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    site, lessons = _partial_site(tmp_path, monkeypatch, live=set())
    assert not NAV.load_catalog().courses[TEST_COURSE].published
    written = {path.relative_to(site).as_posix(): page for path, page in NAV.pages()}
    assert f"knowledge/{TEST_COURSE}/index.html" not in written
    assert not any(TEST_COURSE in path for path in written)
    for path, page in written.items():
        if not path.startswith("knowledge/test-lesson-"):
            assert f'href="/knowledge/{TEST_COURSE}/"' not in page and "test-lesson-" not in page, path
            assert page == (SITE / path).read_text(encoding="utf-8"), path  # every shared page as it is
    for draft in lessons.values():
        assert (f"Draft: this lesson belongs to {TEST_TITLE}, a course that is not yet published."
                in written[f"knowledge/{draft.slug}/index.html"])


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
