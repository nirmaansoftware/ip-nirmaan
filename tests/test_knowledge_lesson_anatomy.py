"""Lesson anatomy (council record 2026-12-07, C8 lesson order, C9 kit and budgets, C25 item 2) and
`knowledge_nav.py new`, which starts a planned lesson from scripts/knowledge_templates/.

Every lesson page that is a draft or live, other than the twelve "Chips for everyone" explainers, has
the C8 parts in order: the header (generated "Lesson k of N", time and level; the "In one line" lead; 2
or 3 objectives starting with an observable verb; "Before this"), a warm-up from lesson 3 on, the central
picture as exactly one player (a stepper, or a wave or fsm player in predict mode) with a "predict, then
press Next" readout, 3 to 6 stops, a worked example, "Try it", "Check yourself" (4 to 6 questions, each with
its scripts-off reveal), "In one minute" (three ideas), "Words in this lesson" (its <dfn> terms), the
sources fold, then the generated notes lines and pager. Its kit tags are the catalog's components, which
hold quiz and at least one of stepper, wave and fsm; it keeps within 45,000 bytes of its own HTML and script (C9; "own"
is knowledge_nav.own_bytes: the page folder's .html and .js less the site shell the generator copies into
every page alike, its header, menu, tabs and footer) and 4,000 of its own script; an inline <style>, if
any, is layout only (no animation, transition or @keyframes, no colour but the site's tokens); every
drawing its knowledge-src/<slug>/run.toml lists is in the page byte for byte (C10); nothing of the
template's placeholders is left. The checks also run on a lesson of a test course scaffolded into a
temporary copy of the site, so they hold whichever real lessons exist.
"""
from __future__ import annotations

import html
import re
import shutil
import sys
import tomllib
from pathlib import Path

import pytest
from test_knowledge_catalog import NAV, TEST_COURSE, TEST_LESSONS, TEST_TITLE, add_test_course
from test_knowledge_kit import PLAYERS, _kit, parse, quiz_problems, stepper_problems
from test_knowledge_kit_fsm import fsm_problems
from test_knowledge_kit_fsm import predict_lesson as fsm_picture
from test_knowledge_kit_wave import predict_lesson as wave_picture
from test_knowledge_kit_wave import wave_problems

ROOT = Path(__file__).resolve().parent.parent
FIRST_COURSE = "chips-for-everyone"  # the twelve explainers predate the template (C4)
VERBS = {"trace", "predict", "compute", "explain"}  # docs/knowledge-blueprints/README.md, Objectives
PAGE_BUDGET, OWN_SCRIPT = 45_000, 4_000  # C9
SCRIPT_ALLOWLIST: dict[str, str] = {}  # slug: why its own script needs more than 4,000 bytes (C9)
TAIL = ["example", "try-it", "check", "in-one-minute", "words", "sources"]
# A literal colour in a page's own style: hex, a colour function, or a basic named colour (only the site's
# tokens, var(--...), and currentColor or transparent may colour a lesson).
COLOUR = re.compile(r"(?i)#[0-9a-f]{3,8}\b|\b(?:rgba?|hsla?|hwb|lab|lch|oklab|oklch|color)\(|\b(?:black|white|red|"
                    r"green|blue|yellow|orange|purple|pink|brown|gr[ae]y|silver|gold|navy|teal|maroon|olive|lime|"
                    r"aqua|cyan|magenta|fuchsia)\b")


def _text(markup: str) -> str:
    return " ".join(html.unescape(re.sub(r"<[^>]+>", " ", markup)).split())


def _region(page: str, name: str) -> str | None:
    m = re.search(rf"<!-- knav:{name} -->(.*?)<!-- /knav:{name} -->", page, re.S)
    return m.group(1) if m else None


def _h2(body: str) -> list[str]:
    return [_text(h) for h in re.findall(r"<h2\b[^>]*>(.*?)</h2>", body, re.S)]


PLAYER_PROBLEMS = {"stepper": stepper_problems, "wave": wave_problems, "fsm": fsm_problems}
assert tuple(PLAYER_PROBLEMS) == PLAYERS


def picture_problems(picture: str) -> list[str]:
    """The central picture is one player that steps through stored states, and follows its contract.
    A wave or fsm player is in predict mode: its table and drawing show every answer before the first
    step unless the script holds them back. (A stepper's predict mode stays optional, as before.)"""
    roots = parse(picture).find(lambda n: any(_kit(n, k) for k in PLAYERS))
    if len(roots) != 1:
        return [f"one player among {', '.join(PLAYERS)}, found {len(roots)}"]
    name = next(k for k in PLAYERS if _kit(roots[0], k))
    problems = PLAYER_PROBLEMS[name](picture)
    if name != "stepper" and not roots[0].has("data-kit-predict"):
        problems.append(f"a {name} picture is in predict mode (data-kit-predict)")
    return problems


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
    problems += [f"picture: {p}" for p in picture_problems(picture)]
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

    if "quiz" not in lesson.kit or not set(PLAYERS) & set(lesson.kit):
        problems.append(f"catalog kit {list(lesson.kit)} lacks quiz and one of {', '.join(PLAYERS)}")
    used = {k for v in re.findall(r'\bdata-kit="([^"]+)"', own) for k in v.split()} - {"play"}
    if used != set(lesson.kit):
        problems.append(f"kit used on the page {sorted(used)} is not the catalog's {sorted(lesson.kit)}")
    if (_region(page, "kit") or "").strip() != NAV.kit_tags(lesson):
        problems.append("kit tags differ from the catalog's components (run knowledge_nav.py)")
    script = sum(p.stat().st_size for p in folder.glob("*.js"))
    weight = NAV.own_bytes(folder) if lesson.status == "live" else NAV.live_bytes(cat, lesson)
    if weight > PAGE_BUDGET:
        problems.append(f"own HTML and script are {weight} bytes{' once live' * (lesson.status != 'live')},"
                        f" over {PAGE_BUDGET}")
    if script > OWN_SCRIPT and lesson.slug not in SCRIPT_ALLOWLIST:
        problems.append(f"own script is {script} bytes, over {OWN_SCRIPT}")
    problems += style_problems(page)
    left = len(NAV.PLACEHOLDER.findall(page))
    if left:
        problems.append(f"placeholder text left: {left}")
    return problems


def style_problems(page: str) -> list[str]:
    """A lesson's own inline <style> is layout only, and counts in its budget: no animation, transition
    or @keyframes, and no colour but the site's tokens."""
    css = "\n".join(re.findall(r"<style\b[^>]*>(.*?)</style>", re.sub(r"<!--.*?-->", "", page, flags=re.S), re.S))
    css = re.sub(r"/\*.*?\*/", "", css, flags=re.S)
    problems = []
    if re.search(r"(?i)@(?:-\w+-)?keyframes\b|(?<![\w-])(?:-\w+-)?(?:animation|transition)(?:-[\w-]+)?\s*:", css):
        problems.append("page style: animation, transition or @keyframes; a lesson's own style is layout only")
    values = [d.split(":", 1)[1] for body in re.findall(r"\{([^{}]*)\}", css) for d in body.split(";") if ":" in d]
    found = sorted({m.group(0) for v in values for m in COLOUR.finditer(v)})
    if found:
        problems.append(f"page style: literal colours {found}; use the site's tokens, var(--...)")
    return problems


def drawing_problems(page: str, slug: str, root: Path) -> list[str]:
    """C10: every picture or table knowledge-src/<slug>/run.toml lists ([[picture]] out) is in the page
    byte for byte (less the file's last newline), so the page cannot drift from its drawings."""
    recipe = root / "knowledge-src" / slug / "run.toml"
    if not recipe.is_file():
        return []
    problems = []
    for picture in tomllib.loads(recipe.read_text(encoding="utf-8")).get("picture", []):
        drawn = recipe.parent / picture["out"]
        if not drawn.is_file():
            problems.append(f"drawing {picture['out']}: listed in run.toml, not in knowledge-src/{slug}/")
        elif drawn.read_text(encoding="utf-8").removesuffix("\n") not in page:
            problems.append(f"drawing {picture['out']}: not in the page byte for byte (paste it again)")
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
        assert anatomy_problems(page, lesson, cat, folder) + own_file_problems(lesson.slug, ROOT) \
            + drawing_problems(page, lesson.slug, ROOT) == [], lesson.slug


# ---- On lessons scaffolded into a temporary copy ---------------------------------------------

SLUG = TEST_LESSONS[2]  # lesson 3 of the test course, so it has a warm-up
TITLE = "Test lesson 3"
PREREQS = '["cfe-01", "tc-01"]'  # one live lesson, one planned


def _set_row(toml: Path, lesson_id: str, row: str) -> None:
    """Replace one lesson's catalog row whatever it holds now, so the tests do not depend on how
    far the real catalog has been filled in."""
    text = toml.read_text(encoding="utf-8")
    pattern = re.compile(rf'^\s*\{{id = "{lesson_id}".*$', re.M)
    assert len(pattern.findall(text)) == 1, lesson_id
    toml.write_text(pattern.sub(lambda _: "  " + row, text), encoding="utf-8")


@pytest.fixture
def site(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    """A copy of site/knowledge and the catalog with the test course; its lesson 3 gets a full catalog row."""
    shutil.copytree(NAV.KNOWLEDGE, tmp_path / "site" / "knowledge")
    shutil.copy(NAV.SITE / "sitemap.xml", tmp_path / "site" / "sitemap.xml")
    shutil.copytree(NAV.CATALOG, tmp_path / "catalog")
    add_test_course(tmp_path / "catalog")
    _set_row(tmp_path / "catalog" / f"{TEST_COURSE}.toml", "tc-03", (
        f'{{id = "tc-03", slug = "{SLUG}", title = "{TITLE}", tagline = "A lesson only the tests start."'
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


def _lesson():
    cat = NAV.load_catalog()
    return next(x for x in cat.lessons if x.slug == SLUG), cat


def _problems(root: Path) -> list[str]:
    lesson, cat = _lesson()
    folder = NAV.KNOWLEDGE / SLUG
    page = (folder / "index.html").read_text(encoding="utf-8")
    return anatomy_problems(page, lesson, cat, folder) + own_file_problems(SLUG, root) \
        + drawing_problems(page, SLUG, root)


def test_new_writes_the_three_files_runs_the_generator_and_leaves_the_catalog_alone(site, monkeypatch, capsys) -> None:
    before = _snapshot(site)
    assert _new(monkeypatch, TEST_COURSE, SLUG) == 0
    after = _snapshot(site)
    assert sorted(set(after) - set(before)) == [f"docs/knowledge-factcheck/{SLUG}.md", f"knowledge-src/{SLUG}/README.md",
                                                 f"site/knowledge/{SLUG}/index.html"]
    assert {k for k in before if before[k] != after[k]} == set()  # catalog, sitemap and every other page
    assert NAV.main_check() == []  # the generator ran: the page has its generated regions
    page = after[f"site/knowledge/{SLUG}/index.html"].decode()
    assert f"Lesson 3 of 4 in {TEST_TITLE}" in page and '<meta name="robots" content="noindex" />' in page
    assert f"<title>{TITLE} · IP Nirmaan Knowledge</title>" in page
    assert '<meta name="description" content="A lesson only the tests start.">' in page
    assert ('<p><b>Before this:</b> <a href="/knowledge/inside-a-chip/">What is inside a chip?</a> and Test lesson'
            ' 1.</p>') in page  # only the live prerequisite is linked
    assert _region(page, "kit").strip() == "\n".join([
        '<link rel="stylesheet" href="/knowledge/kit/v1/kit.css">',
        '<script src="/knowledge/kit/v1/core.js" defer></script>',
        '<script src="/knowledge/kit/v1/stepper.js" defer></script>',
        '<script src="/knowledge/kit/v1/quiz.js" defer></script>'])
    assert 'id="warm-up"' in page  # lesson 3
    assert page.count("<!-- example:") == 1 and "<!-- example: page style" in page  # no kit component past the core
    factcheck = after[f"docs/knowledge-factcheck/{SLUG}.md"].decode()
    assert factcheck.startswith(f"# Fact check: {TITLE} (/knowledge/{SLUG}/)\n")
    assert "\nCheck pass: pending (independent agent check, never the builder).\n" in factcheck
    assert "created: site/knowledge" in capsys.readouterr().out


def test_the_scaffold_fails_only_on_its_placeholders(site, monkeypatch) -> None:
    _new(monkeypatch, TEST_COURSE, SLUG)
    problems = _problems(site)
    assert problems and all(p.startswith("placeholder text left") for p in problems), problems
    assert len(problems) == 3  # the page, the fact-check file and the sources README


def _filled(site: Path, monkeypatch) -> Path:
    _new(monkeypatch, TEST_COURSE, SLUG)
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
    (lambda p: p.replace("</main>", "<p>" + "x" * 40_000 + "</p></main>"), "over 45000"),
    (lambda p: p.replace("Try it</h2>", "Try it</h2><p>{{fill: more}}</p>"), "placeholder text left: 1"),
    (lambda p: p.replace('id="warm-up"', 'id="warm"'), "sections out of C8 order"),
    (lambda p: p.replace("</head>", "<style>.k { transition: opacity 0.2s; }</style>\n</head>"), "layout only"),
    (lambda p: p.replace("</head>", "<style>@keyframes k { to { opacity: 0; } }</style>\n</head>"), "layout only"),
    (lambda p: p.replace("</head>", "<style>.k { animation-name: k; }</style>\n</head>"), "layout only"),
    (lambda p: p.replace("</head>", "<style>.k { color: #c00; }</style>\n</head>"), "literal colours ['#c00']"),
    (lambda p: p.replace("</head>", "<style>.k { border: 1px solid rgb(0 0 0); }</style>\n</head>"), "literal colours"),
    (lambda p: p.replace("</head>", "<style>@layer pages { .k { background: white; } }</style>\n</head>"),
     "literal colours ['white']"),
])
def test_the_anatomy_check_catches_a_broken_lesson(site, monkeypatch, change, problem) -> None:
    path = _filled(site, monkeypatch)
    path.write_text(change(path.read_text(encoding="utf-8")), encoding="utf-8")
    assert any(problem in p for p in _problems(site)), _problems(site)


STEPPER_PICTURE = re.compile(r'<div class="panel kpic" data-kit="stepper".*?<p data-kit-readout.*?</div>\n</div>\n', re.S)
PICTURES = {"wave": wave_picture, "fsm": fsm_picture}


def _filled_with(site: Path, monkeypatch, player: str) -> Path:
    """A filled lesson whose catalog kit is the player and quiz, and whose central picture is the
    player's predict-mode fixture in place of the template's stepper."""
    _set_row(NAV.CATALOG / f"{TEST_COURSE}.toml", "tc-03", (
        f'{{id = "tc-03", slug = "{SLUG}", title = "{TITLE}", tagline = "A lesson only the tests start."'
        f', prerequisites = {PREREQS}, kit = ["{player}", "quiz"]}},'))
    path = _filled(site, monkeypatch)
    page = path.read_text(encoding="utf-8")
    assert len(STEPPER_PICTURE.findall(page)) == 1
    path.write_text(STEPPER_PICTURE.sub(lambda _: PICTURES[player](), page), encoding="utf-8")
    return path


@pytest.mark.parametrize("player", sorted(PICTURES))
def test_a_wave_or_fsm_picture_in_predict_mode_passes_the_anatomy(site, monkeypatch, player) -> None:
    _filled_with(site, monkeypatch, player)
    assert _problems(site) == []


@pytest.mark.parametrize("player", sorted(PICTURES))
@pytest.mark.parametrize(("change", "problem"), [
    (lambda p: p.replace(" data-kit-predict", "", 1), "picture is in predict mode (data-kit-predict)"),
    (lambda p: re.sub(r' data-kit-answer(="\w+")?', "", p), "data-kit-predict hides at least one data-kit-answer"),
    (lambda p: p.replace("then press Next.", "then look."), "predict, then press Next"),
], ids=["no-predict", "no-answer", "no-next"])
def test_the_anatomy_check_catches_a_broken_wave_or_fsm_picture(site, monkeypatch, player, change, problem) -> None:
    path = _filled_with(site, monkeypatch, player)
    page = path.read_text(encoding="utf-8")
    assert change(page) != page
    path.write_text(change(page), encoding="utf-8")
    assert any(problem in p for p in _problems(site)), _problems(site)


def test_the_picture_holds_exactly_one_player(site, monkeypatch) -> None:
    path = _filled(site, monkeypatch)
    page = path.read_text(encoding="utf-8")
    path.write_text(STEPPER_PICTURE.sub(lambda m: m.group(0) + wave_picture(), page), encoding="utf-8")
    assert "picture: one player among stepper, wave, fsm, found 2" in _problems(site)


def test_the_catalog_kit_needs_quiz_and_a_player(site, monkeypatch) -> None:
    _set_row(NAV.CATALOG / f"{TEST_COURSE}.toml", "tc-03", (
        f'{{id = "tc-03", slug = "{SLUG}", title = "{TITLE}", tagline = "A lesson only the tests start."'
        f', prerequisites = {PREREQS}, kit = ["gates", "quiz"]}},'))
    _filled(site, monkeypatch)
    assert any("lacks quiz and one of stepper, wave, fsm" in p for p in _problems(site))


LAYOUT = """<style>
/* Layout only: the players in a grid (no colour named here, transition or animation in this comment are fine). */
@layer pages {
  .kgrid { display: grid; gap: var(--s2); grid-template-columns: repeat(auto-fill, minmax(15rem, 1fr)); }
  .kgrid :is(th, td) { border-bottom: 1px solid var(--line-2); color: var(--ink-2); background: transparent; }
}
</style>
"""


def test_a_layout_only_page_style_passes_and_counts_in_the_budget(site, monkeypatch) -> None:
    path = _filled(site, monkeypatch)
    before = NAV.own_bytes(path.parent)
    path.write_text(path.read_text(encoding="utf-8").replace("</head>", LAYOUT + "</head>"), encoding="utf-8")
    assert _problems(site) == []
    assert NAV.own_bytes(path.parent) == before + len(LAYOUT.encode())


def test_the_budget_leaves_out_only_the_site_shell(site, monkeypatch) -> None:
    path = _filled(site, monkeypatch)
    page = path.read_text(encoding="utf-8")
    shell = sum(len(m.group(0).encode()) for m in NAV.SHELL.finditer(page))
    assert shell > 5_000 and NAV.own_bytes(path.parent) == len(page.encode()) - shell
    for kept in ("knav:crumbs", "knav:end", "knav:kit", "knav:words"):  # generated, but the lesson's own
        assert kept in NAV.SHELL.sub("", page), kept


def test_a_page_carries_its_drawings_byte_for_byte(site, monkeypatch) -> None:
    path = _filled(site, monkeypatch)
    src = site / "knowledge-src" / SLUG
    table = '<table class="kd-table"><caption>T</caption><tr><th>A</th><th>Y</th></tr></table>\n'
    (src / "t.html").write_text(table, encoding="utf-8")
    (src / "run.toml").write_text('[[picture]]\nout = "t.html"\nargv = ["truth-table"]\n', encoding="utf-8")
    assert any("drawing t.html: not in the page" in p for p in _problems(site))
    path.write_text(path.read_text(encoding="utf-8").replace("<h2>Try it</h2>\n", "<h2>Try it</h2>\n" + table),
                    encoding="utf-8")
    assert _problems(site) == []
    path.write_text(path.read_text(encoding="utf-8").replace("<th>Y</th>", "<th>Z</th>"), encoding="utf-8")
    assert any("drawing t.html: not in the page" in p for p in _problems(site))
    (src / "run.toml").write_text('[[picture]]\nout = "u.svg"\nargv = ["gate"]\n', encoding="utf-8")
    assert any("drawing u.svg: listed in run.toml" in p for p in _problems(site))


def test_a_lessons_own_script_counts_against_its_budget(site, monkeypatch) -> None:
    path = _filled(site, monkeypatch)
    (path.parent / "lesson.js").write_text("//" + "x" * 4_100, encoding="utf-8")
    assert any("own script" in p for p in _problems(site))


def test_lesson_one_has_no_warm_up_and_keeps_only_its_kit_examples(site) -> None:
    _set_row(NAV.CATALOG / f"{TEST_COURSE}.toml", "tc-01", (
        f'{{id = "tc-01", slug = "{TEST_LESSONS[0]}", title = "Test lesson 1", kit = ["stepper", "quiz", "bits"]}},'))
    page = NAV.scaffold(TEST_COURSE, TEST_LESSONS[0], "2026-12-07")[0].read_text(encoding="utf-8")
    assert 'id="warm-up"' not in page and "<!--[" not in page
    assert page.count("<!-- example:") == 2 and "<!-- example: bit register" in page  # and the page style
    assert '<meta name="description" content="{{fill: a tagline, set in the catalog}}">' in page


@pytest.mark.parametrize(("course", "slug", "says"), [
    ("no-such-course", SLUG, "no course"),
    (TEST_COURSE, "no-such-lesson", "no lesson"),
    ("digital-logic", SLUG, "no lesson"),  # a lesson of another course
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
        _new(monkeypatch, TEST_COURSE, SLUG)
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
