"""Lesson anatomy (council record 2026-12-07, C8 lesson order, C9 kit and budgets, C25 item 2) and
`knowledge_nav.py new`, which starts a planned lesson from scripts/knowledge_templates/.

Every lesson page that is a draft or live, other than the twelve "Chips for everyone" explainers, has
the C8 parts in order: the header (generated "Lesson k of N", time and level; the "In one line" lead; 2
or 3 objectives starting with an observable verb; "Before this"), a warm-up from lesson 3 on, the central
picture as a stepper with a "predict, then press Next" readout, 3 to 6 stops, a worked example, "Try it",
"Check yourself" (4 to 6 questions, each with its scripts-off reveal), "In one minute" (three ideas),
"Words in this lesson" (its <dfn> terms), the sources fold, then the generated notes lines and pager. Its
kit tags are the catalog's components; it keeps within 45,000 bytes of HTML and script and 4,000 of its
own script; nothing of the template's placeholders is left. Until a real lesson exists the check runs on
lessons scaffolded into a temporary copy of the site.
"""
from __future__ import annotations

import html
import re
import shutil
import sys
from pathlib import Path

import pytest
from test_knowledge_catalog import NAV
from test_knowledge_kit import quiz_problems, stepper_problems

ROOT = Path(__file__).resolve().parent.parent
FIRST_COURSE = "chips-for-everyone"  # the twelve explainers predate the template (C4)
VERBS = {"trace", "predict", "compute", "explain"}  # docs/knowledge-blueprints/README.md, Objectives
PAGE_BUDGET, OWN_SCRIPT = 45_000, 4_000  # C9
SCRIPT_ALLOWLIST: dict[str, str] = {}  # slug: why its own script needs more than 4,000 bytes (C9)
TAIL = ["example", "try-it", "check", "in-one-minute", "words", "sources"]


def _text(markup: str) -> str:
    return " ".join(html.unescape(re.sub(r"<[^>]+>", " ", markup)).split())


def _region(page: str, name: str) -> str | None:
    m = re.search(rf"<!-- knav:{name} -->(.*?)<!-- /knav:{name} -->", page, re.S)
    return m.group(1) if m else None


def _h2(body: str) -> list[str]:
    return [_text(h) for h in re.findall(r"<h2\b[^>]*>(.*?)</h2>", body, re.S)]


def anatomy_problems(page: str, lesson, cat, folder: Path) -> list[str]:
    """What a lesson page breaks of C8 and C9; [] when it follows them."""
    problems = []
    course = cat.courses[lesson.course]
    main = page[page.index("<main"):page.index("</main>")]
    hero = re.search(r'<header class="band hero">(.*?)</header>', main, re.S)
    hero = hero.group(1) if hero else ""
    at = [hero.find(m) for m in ("<!-- knav:crumbs -->", "<h1", 'class="lead"', 'id="goals"', 'id="before"')]
    if -1 in at or at != sorted(at):
        problems.append("header: crumbs, h1, the In one line lead, You will be able to, Before this, in order")
    eyebrow = _text(_region(hero, "crumbs") or "")
    for want in (f"Lesson {lesson.number} of {len(course.lessons)} in {course.title}", "About ", NAV.LEVELS[lesson.level]):
        if want not in eyebrow:
            problems.append(f"header: no generated {want!r}")
    goals = re.search(r'id="goals".*?</ul>', hero, re.S)
    goals = goals.group(0) if goals else ""
    aims = [_text(li) for li in re.findall(r"<li>(.*?)</li>", goals, re.S)]
    if "You will be able to" not in goals or not 2 <= len(aims) <= 3:
        problems.append("You will be able to: 2 or 3 objectives")
    for aim in aims:
        if "{{fill:" not in aim and aim.split(" ")[0].lower().strip(",:") not in VERBS:
            problems.append(f"objective does not start with {sorted(VERBS)}: {aim[:40]!r}")
    if "Before this:" not in (_region(hero, "before") or ""):
        problems.append("no generated Before this")

    sections = re.findall(r'(<section\b[^>]*\bid="([^"]+)"[^>]*>(.*?)</section>)', main, re.S)
    ids = [sid for _, sid, _ in sections]
    by = {sid: (whole, body) for whole, sid, body in sections}
    head = ids[:2] if ids[:1] == ["warm-up"] else ids[:1]  # the warm-up is required from lesson 3 on
    stops = ids[len(head):-len(TAIL)]
    if head[-1:] != ["picture"] or (lesson.number >= 3 and head[0] != "warm-up") or ids[-len(TAIL):] != TAIL:
        problems.append(f"sections out of C8 order: {ids}")
        return problems
    if not 3 <= len(stops) <= 6 or any(len(_h2(by[s][1])) != 1 for s in stops):
        problems.append(f"3 to 6 stops with one h2 each: {stops}")
    if not any('<details class="deeper">' in by[s][1] for s in stops):
        problems.append("no Go deeper in the stops")
    picture = by["picture"][0]
    problems += [f"picture: {p}" for p in stepper_problems(picture)]
    readout = re.search(r"<p data-kit-readout[^>]*>(.*?)</p>", picture, re.S)
    if not readout or not re.search(r"(?i)\bpredict\b", readout.group(1)) or "Next" not in readout.group(1):
        problems.append("picture: the first readout asks to predict, then press Next")
    titles = {s: _h2(by[s][1]) for s in TAIL}
    if not (titles["example"][:1] and titles["example"][0].startswith("Worked example")):
        problems.append("no Worked example h2")
    for sid, want in (("try-it", "Try it"), ("check", "Check yourself"), ("in-one-minute", "In one minute"),
                      ("words", "Words in this lesson")):
        if titles[sid] != [want]:
            problems.append(f"{sid}: one h2, {want!r}")
    check = by["check"][0]
    if not 4 <= check.count("<fieldset") <= 6:
        problems.append("Check yourself: 4 to 6 questions")
    problems += [f"Check yourself: {p}" for p in quiz_problems(check)]
    if len(re.findall(r"<li\b", by["in-one-minute"][1])) != 3:
        problems.append("In one minute: three key ideas")

    own = re.sub(r"<!-- knav:(\w+) -->.*?<!-- /knav:\1 -->|<!--.*?-->", "", main, flags=re.S)
    dfns = re.findall(r"<dfn\b([^>]*)>(.*?)</dfn>", own, re.S)
    listed = [_text(li) for li in re.findall(r"<li>(.*?)</li>", _region(main, "words") or "", re.S)]
    if not dfns or any('id="' not in attrs for attrs, _ in dfns):
        problems.append("Words in this lesson: at least one <dfn>, each with an id")
    if sorted({_text(t).lower() for _, t in dfns}) != sorted(t.lower() for t in listed):
        problems.append("Words in this lesson does not match the page's <dfn>s (run knowledge_nav.py)")
    sources = by["sources"][1]
    if '<details class="srcs">' not in sources or len(re.findall(r'<li>\s*<a href="https://', sources)) < 2 \
            or "Last checked:" not in sources:
        problems.append("sources: a fold with at least two linked sources and Last checked")
    end = _region(main, "end") or ""
    if main.find("<!-- knav:end -->") < main.find('id="sources"') or not all(n in end for n in NAV.NOTES) \
            or '<nav class="pager"' not in end:
        problems.append("after the sources: the notice and trademark lines, then the pager")

    if not {"stepper", "quiz"} <= set(lesson.kit):
        problems.append(f"catalog kit {list(lesson.kit)} lacks stepper and quiz")
    used = {k for v in re.findall(r'\bdata-kit="([^"]+)"', own) for k in v.split()} - {"play"}
    if used != set(lesson.kit):
        problems.append(f"kit used on the page {sorted(used)} is not the catalog's {sorted(lesson.kit)}")
    if (_region(page, "kit") or "").strip() != NAV.kit_tags(lesson):
        problems.append("kit tags differ from the catalog's components (run knowledge_nav.py)")
    script = sum(p.stat().st_size for p in folder.glob("*.js"))
    if len(page.encode()) + script > PAGE_BUDGET:
        problems.append(f"page and own script are {len(page.encode()) + script} bytes, over {PAGE_BUDGET}")
    if script > OWN_SCRIPT and lesson.slug not in SCRIPT_ALLOWLIST:
        problems.append(f"own script is {script} bytes, over {OWN_SCRIPT}")
    left = len(NAV.PLACEHOLDER.findall(page))
    if left:
        problems.append(f"placeholder text left: {left}")
    return problems


def own_file_problems(slug: str, root: Path) -> list[str]:
    """The lesson's fact-check file exists, and none of its own files keeps a placeholder."""
    factcheck = root / "docs" / "knowledge-factcheck" / f"{slug}.md"
    problems = [] if factcheck.is_file() else [f"no {factcheck.relative_to(root)}"]
    for path in [factcheck, *sorted((root / "knowledge-src" / slug).glob("*"))]:
        if path.is_file() and NAV.PLACEHOLDER.search(path.read_text(encoding="utf-8")):
            problems.append(f"placeholder text left: {path.relative_to(root)}")
    return problems


def test_every_new_lesson_follows_the_anatomy() -> None:
    # A loop, not a parametrize: no lesson is built from the template yet, and an empty parametrize
    # is skipped in every CI job, which the test-union check refuses.
    cat = NAV.load_catalog()
    for lesson in cat.lessons:
        if lesson.course == FIRST_COURSE or NAV.state(lesson) == "planned":
            continue
        folder = NAV.KNOWLEDGE / lesson.slug
        page = (folder / "index.html").read_text(encoding="utf-8")
        assert anatomy_problems(page, lesson, cat, folder) + own_file_problems(lesson.slug, ROOT) == [], lesson.slug


# ---- On lessons scaffolded into a temporary copy ---------------------------------------------

PREREQS = '["cfe-01", "dl-01"]'  # one live lesson, one planned


def _set_row(toml: Path, lesson_id: str, row: str) -> None:
    """Replace one lesson's catalog row whatever it holds now, so the tests do not depend on how
    far the real catalog has been filled in."""
    text = toml.read_text(encoding="utf-8")
    pattern = re.compile(rf'^\s*\{{id = "{lesson_id}".*$', re.M)
    assert len(pattern.findall(text)) == 1, lesson_id
    toml.write_text(pattern.sub(lambda _: "  " + row, text), encoding="utf-8")


@pytest.fixture
def site(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    """A copy of site/knowledge and the catalog; lesson 3 of Digital logic gets its catalog row."""
    shutil.copytree(NAV.KNOWLEDGE, tmp_path / "site" / "knowledge")
    shutil.copy(NAV.SITE / "sitemap.xml", tmp_path / "site" / "sitemap.xml")
    shutil.copytree(NAV.CATALOG, tmp_path / "catalog")
    _set_row(tmp_path / "catalog" / "digital-logic.toml", "dl-03", (
        '{id = "dl-03", slug = "gates-and-truth-tables", title = "Gates and truth tables",'
        ' tagline = "AND, OR and NOT, and the table that lists every answer."'
        f', prerequisites = {PREREQS}, kit = ["stepper", "quiz"]}},'))
    monkeypatch.setattr(NAV, "SITE", tmp_path / "site")
    monkeypatch.setattr(NAV, "KNOWLEDGE", tmp_path / "site" / "knowledge")
    monkeypatch.setattr(NAV, "CATALOG", tmp_path / "catalog")
    return tmp_path


def _new(monkeypatch: pytest.MonkeyPatch, course: str, slug: str) -> int:
    monkeypatch.setattr(sys, "argv", ["knowledge_nav.py", "new", course, slug])
    return NAV.main()


def _snapshot(root: Path) -> dict[str, bytes]:
    return {p.relative_to(root).as_posix(): p.read_bytes() for p in root.rglob("*") if p.is_file()}


def _fill(text: str) -> str:
    """What a builder does, in the crudest form: each placeholder becomes its own hint; examples go."""
    text = re.sub(r"<!-- example:.*?-->\n?", "", text, flags=re.S)
    return re.sub(r"\{\{fill: (.*?)\}\}", lambda m: m.group(1), text, flags=re.S)


SLUG = "gates-and-truth-tables"


def _lesson():
    cat = NAV.load_catalog()
    return next(x for x in cat.lessons if x.slug == SLUG), cat


def _problems(root: Path) -> list[str]:
    lesson, cat = _lesson()
    folder = NAV.KNOWLEDGE / SLUG
    return anatomy_problems((folder / "index.html").read_text(encoding="utf-8"), lesson, cat, folder) \
        + own_file_problems(SLUG, root)


def test_new_writes_the_three_files_runs_the_generator_and_leaves_the_catalog_alone(site, monkeypatch, capsys) -> None:
    before = _snapshot(site)
    assert _new(monkeypatch, "digital-logic", SLUG) == 0
    after = _snapshot(site)
    assert sorted(set(after) - set(before)) == [f"docs/knowledge-factcheck/{SLUG}.md", f"knowledge-src/{SLUG}/README.md",
                                                 f"site/knowledge/{SLUG}/index.html"]
    assert {k for k in before if before[k] != after[k]} == set()  # catalog, sitemap and every other page
    assert NAV.main_check() == []  # the generator ran: the page has its generated regions
    page = after[f"site/knowledge/{SLUG}/index.html"].decode()
    assert "Lesson 3 of 8 in Digital logic" in page and '<meta name="robots" content="noindex" />' in page
    assert "<title>Gates and truth tables · IP Nirmaan Knowledge</title>" in page
    assert '<meta name="description" content="AND, OR and NOT, and the table that lists every answer.">' in page
    assert ('<p><b>Before this:</b> <a href="/knowledge/inside-a-chip/">What is inside a chip?</a> and Bits, binary'
            ' and hex.</p>') in page  # only the live prerequisite is linked
    assert _region(page, "kit").strip() == "\n".join([
        '<link rel="stylesheet" href="/knowledge/kit/v1/kit.css">',
        '<script src="/knowledge/kit/v1/core.js" defer></script>',
        '<script src="/knowledge/kit/v1/stepper.js" defer></script>',
        '<script src="/knowledge/kit/v1/quiz.js" defer></script>'])
    assert 'id="warm-up"' in page and "<!-- example:" not in page  # lesson 3; no kit component past the core
    factcheck = after[f"docs/knowledge-factcheck/{SLUG}.md"].decode()
    assert factcheck.startswith(f"# Fact check: Gates and truth tables (/knowledge/{SLUG}/)\n")
    assert "created: site/knowledge" in capsys.readouterr().out


def test_the_scaffold_fails_only_on_its_placeholders(site, monkeypatch) -> None:
    _new(monkeypatch, "digital-logic", SLUG)
    problems = _problems(site)
    assert problems and all(p.startswith("placeholder text left") for p in problems), problems
    assert len(problems) == 3  # the page, the fact-check file and the sources README


def _filled(site: Path, monkeypatch) -> Path:
    _new(monkeypatch, "digital-logic", SLUG)
    for path in NAV.lesson_files(SLUG):
        path.write_text(_fill(path.read_text(encoding="utf-8")), encoding="utf-8")
    NAV.write_all()
    return NAV.KNOWLEDGE / SLUG / "index.html"


def test_a_filled_scaffold_passes_the_anatomy(site, monkeypatch) -> None:
    page = _filled(site, monkeypatch)
    assert _problems(site) == []
    assert NAV.main_check() == []
    assert '<li><a href="#term-example">example term</a></li>' in _region(page.read_text(encoding="utf-8"), "words")


@pytest.mark.parametrize(("change", "problem"), [
    (lambda p: re.sub(r'<section class="band" id="stop-2">.*?</section>\n', "", p, flags=re.S), "3 to 6 stops"),
    (lambda p: p.replace("<li>trace", "<li>understand", 1), "objective does not start"),
    (lambda p: re.sub(r"<fieldset.*?</fieldset>\n", "", p, count=1, flags=re.S), "4 to 6 questions"),
    (lambda p: p.replace('<li data-kit-for="b" data-kit-right>', '<li data-kit-for="b">', 1), "data-kit-right"),
    (lambda p: p.replace('id="try-it"', 'id="try"'), "sections out of C8 order"),
    (lambda p: p.replace("then press Next.", "then look."), "predict, then press Next"),
    (lambda p: p.replace("<li>key idea 3</li>\n", ""), "three key ideas"),
    (lambda p: p.replace("example term</dfn>", "example term</dfn> and <dfn>gate</dfn>"), "<dfn>"),
    (lambda p: p.replace('<script src="/knowledge/kit/v1/quiz.js" defer></script>\n', ""), "kit tags differ"),
    (lambda p: p.replace("</main>", "<p>" + "x" * 30_000 + "</p></main>"), "over 45000"),
    (lambda p: p.replace("Try it</h2>", "Try it</h2><p>{{fill: more}}</p>"), "placeholder text left: 1"),
    (lambda p: p.replace('id="warm-up"', 'id="warm"'), "sections out of C8 order"),
])
def test_the_anatomy_check_catches_a_broken_lesson(site, monkeypatch, change, problem) -> None:
    path = _filled(site, monkeypatch)
    path.write_text(change(path.read_text(encoding="utf-8")), encoding="utf-8")
    assert any(problem in p for p in _problems(site)), _problems(site)


def test_a_lessons_own_script_counts_against_its_budget(site, monkeypatch) -> None:
    path = _filled(site, monkeypatch)
    (path.parent / "lesson.js").write_text("//" + "x" * 4_100, encoding="utf-8")
    assert any("own script" in p for p in _problems(site))


def test_lesson_one_has_no_warm_up_and_keeps_only_its_kit_examples(site) -> None:
    _set_row(NAV.CATALOG / "digital-logic.toml", "dl-01", (
        '{id = "dl-01", slug = "bits-binary-and-hex", title = "Bits, binary and hex",'
        ' kit = ["stepper", "quiz", "bits"]},'))
    page = NAV.scaffold("digital-logic", "bits-binary-and-hex", "2026-12-07")[0].read_text(encoding="utf-8")
    assert 'id="warm-up"' not in page and "<!--[" not in page
    assert page.count("<!-- example:") == 1 and "<!-- example: bit register" in page
    assert '<meta name="description" content="{{fill: a tagline, set in the catalog}}">' in page


@pytest.mark.parametrize(("course", "slug", "says"), [
    ("no-such-course", SLUG, "no course"),
    ("digital-logic", "no-such-lesson", "no lesson"),
    ("clocks-flip-flops-and-timing", SLUG, "no lesson"),  # a lesson of another course
    ("chips-for-everyone", "inside-a-chip", "is live"),
])
def test_new_refuses_and_writes_nothing(site, monkeypatch, course, slug, says) -> None:
    before = _snapshot(site)
    with pytest.raises(SystemExit, match=says):
        _new(monkeypatch, course, slug)
    assert _snapshot(site) == before


@pytest.mark.parametrize("started", ["site/knowledge/{}/index.html", "docs/knowledge-factcheck/{}.md",
                                     "knowledge-src/{}/README.md"])
def test_new_refuses_a_lesson_already_started(site, monkeypatch, started) -> None:
    path = site / started.format(SLUG)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("started", encoding="utf-8")
    before = _snapshot(site)
    with pytest.raises(SystemExit, match="already started"):
        _new(monkeypatch, "digital-logic", SLUG)
    assert _snapshot(site) == before


def test_the_filled_fact_check_skeleton_meets_the_rules_format(site, monkeypatch) -> None:
    # docs/KNOWLEDGE_RULES.md section 3, as tests/test_knowledge_rules.py reads a later lesson's file.
    _filled(site, monkeypatch)
    text = (site / "docs" / "knowledge-factcheck" / f"{SLUG}.md").read_text(encoding="utf-8")
    assert re.match(rf"# Fact check: .+ \(/knowledge/{SLUG}/\)\n", text)
    assert re.search(r"^Date: \d{4}-\d{2}-\d{2}\.", text, re.M)
    for line in ("Misconception:", "Figures and code: original", "Check pass:", "Browser check:"):
        assert re.search(rf"^{re.escape(line)}", text, re.M), line
    rows = [[c.strip() for c in line.strip().strip("|").split("|")]
            for line in text.splitlines() if re.match(r"^\|\s*[A-Z]?\d+[a-z]?\s*\|", line)]
    assert rows and all(r[-1].lower().startswith(("holds", "reworded", "removed")) for r in rows)
    assert len([r for r in rows if re.match(r"Check yourself Q\d+:", r[1])]) >= 4
    assert re.search(r"used as: cited", text)
    assert not re.search(r"(?i)\b(?:approved by|signed off|sign[-]off|verified by)\b", text)
