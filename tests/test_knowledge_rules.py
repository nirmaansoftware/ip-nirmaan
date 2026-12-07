"""The knowledge rules (docs/KNOWLEDGE_RULES.md) that a test can check.

Council record 2026-12-07-knowledge-courses, C12, C16, C19 and C29:

* Copy: no claim words or phrases on any knowledge page (word boundary, the
  generated header and footer excluded); level labels are only "For anyone",
  "For students" and "For engineers".
* Scripts: no network, storage, randomness, clock or code-from-text API in any
  knowledge script (the shared theme bootstrap excepted, and pinned).
* Motion: every animation and transition in knowledge CSS (explainer.css, the
  kit and every page's own styles) is scoped under html.motion; nothing runs
  forever.
* Pictures: every svg[role=img] is drawn in the HTML; nothing that only a
  pointer can reach looks clickable.
* Product: "IP Nirmaan" and "VeriTriage" appear in knowledge content only in
  the one home page line and the affiliation line.
* Evidence: every lesson has docs/knowledge-factcheck/<slug>.md, with the
  verdict words; lessons after the first course record the C16 items.

Today's known defects sit in ALLOWLIST, each naming the Wave 0 pull request
that fixes it. The list may only shrink: an entry whose defect is gone fails
test_allowlist_entries_name_their_fix_and_are_still_needed, so the fix removes
its entry in the same pull request.
"""

from __future__ import annotations

import html as htmllib
import re
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
KNOWLEDGE = ROOT / "site" / "knowledge"
FACTCHECK = ROOT / "docs" / "knowledge-factcheck"

# (check, target): the fix. A target is a page folder's name ("index" for
# /knowledge/ itself) or a shared file's path under site/knowledge/.
ALLOWLIST: dict[tuple[str, str], str] = {
    ("product", "checking-a-chip"): "W0-6d: the VeriTriage line after the triage stop is removed",
}

FIX_ID = re.compile(r"^W0-6[a-d]\b")

GENERATED = re.compile(r"<!-- knav:([\w-]+) -->.*?<!-- /knav:\1 -->", re.S)


def _rel(path: Path) -> str:
    return path.relative_to(KNOWLEDGE).as_posix()


def _target(path: Path) -> str:
    """The page folder a file belongs to, or the shared file's own path."""
    rel = path.relative_to(KNOWLEDGE)
    if rel.name == "index.html" and len(rel.parts) == 1:
        return "index"
    if len(rel.parts) == 2 and (KNOWLEDGE / rel.parts[0] / "index.html").exists():
        return rel.parts[0]
    return rel.as_posix()


PAGES = sorted(KNOWLEDGE.rglob("*.html"))
SCRIPTS = sorted(KNOWLEDGE.rglob("*.js"))
STYLESHEETS = sorted(KNOWLEDGE.rglob("*.css"))


def _read(path: Path) -> str:
    return path.read_text(encoding="utf-8")


def _text(markup: str) -> str:
    """Visible text plus the text in labels and metadata, whitespace collapsed."""
    markup = re.sub(r"<!--.*?-->", " ", markup, flags=re.S)
    markup = re.sub(r"<(style|script)\b.*?</\1>", " ", markup, flags=re.S)
    attrs = re.findall(r'\s(?:aria-label|alt|title|content|placeholder)="([^"]*)"', markup)
    text = re.sub(r"<[^>]+>", " ", markup) + " " + " ".join(attrs)
    return re.sub(r"\s+", " ", htmllib.unescape(text))


def _page_text(path: Path) -> str:
    """The whole page without the regions knowledge_nav.py writes (header, menu, footer, pager)."""
    return _text(GENERATED.sub(" ", _read(path)))


def _main_text(path: Path) -> str:
    """The page's own main content: <main> without generated regions, so no shell or metadata."""
    page = GENERATED.sub(" ", _read(path))
    main = re.search(r"<main\b[^>]*>(.*)</main>", page, re.S)
    return _text(main.group(1)) if main else ""


def _check_allowlisted(check: str, found: dict[str, list[str]]) -> None:
    unexpected = {t: v for t, v in found.items() if (check, t) not in ALLOWLIST}
    assert unexpected == {}, unexpected


# --- Copy (C29) ---------------------------------------------------------------------------

CLAIM_WORDS = [
    "certificate", "accredited", "accreditation", "diploma", "masterclass", "bootcamp", "job-ready",
    "industry-ready", "guaranteed", "bug-free", "silicon-proven", "simply", "obviously", "professor",
    "faculty",
]
CLAIM_PHRASES = [
    "get certified", "certified course", "course certificate", "course completed", "completed course",
    "zero to hero", "become a chip engineer", "job ready", "industry level", "taught by", "proved correct",
    "syllabus-approved", "earn credits", "course credits", "your grade", "graded", "equivalent to a degree",
    "degree course", "placement guarantee", "placement support", "get placed",
]
LEVEL_LABELS = {"For anyone", "For students", "For engineers"}
CLAIMS = {w: re.compile(r"(?i)(?<![\w-])" + re.escape(w).replace(r"\ ", r"\s+") + r"(?![\w-])")
          for w in CLAIM_WORDS + CLAIM_PHRASES}


def _claim_hits(text: str) -> list[str]:
    return [w for w, pattern in CLAIMS.items() if pattern.search(text)]


@pytest.mark.parametrize("path", PAGES, ids=_rel)
def test_knowledge_pages_make_no_qualification_or_outcome_claims(path: Path) -> None:
    assert _claim_hits(_page_text(path)) == [], _rel(path)


def test_the_claim_word_test_catches_a_planted_word() -> None:
    planted = _text("<main><p>You will simply pass.</p><p>Get   certified today</p></main>")
    assert _claim_hits(planted) == ["simply", "get certified"]


@pytest.mark.parametrize("path", PAGES, ids=_rel)
def test_level_labels_describe_the_reader_never_a_rank(path: Path) -> None:
    page = GENERATED.sub(" ", _read(path))
    for tag, body in re.findall(r'<(\w+)\b[^>]*\bclass="(?:[^"]*\s)?[\w-]*level(?:\s[^"]*)?"[^>]*>(.*?)</\1>',
                                page, re.S):
        assert _text(body).strip().startswith(tuple(LEVEL_LABELS)), (_rel(path), tag, body)
    assert not re.search(r"(?i)\b(?:beginner|intermediate|advanced|expert)\s+level\b", _page_text(path)), _rel(path)


# --- Scripts (C12) ------------------------------------------------------------------------

BANNED_JS = {
    "fetch": r"\bfetch\s*\(",
    "XMLHttpRequest": r"\bXMLHttpRequest\b",
    "WebSocket": r"\bWebSocket\b",
    "sendBeacon": r"\bsendBeacon\b",
    "localStorage": r"\blocalStorage\b",
    "sessionStorage": r"\bsessionStorage\b",
    "indexedDB": r"\bindexedDB\b",
    "document.cookie": r"\bdocument\s*\.\s*cookie\b",
    "Math.random": r"\bMath\s*\.\s*random\b",
    "crypto.getRandomValues": r"\bgetRandomValues\b",
    "Date": r"\bDate\b",
    "eval": r"\beval\s*\(",
    "new Function": r"\bFunction\s*\(",
    "setInterval": r"\bsetInterval\b",
    "dynamic import": r"\bimport\s*\(",
    "document.write": r"\bdocument\s*\.\s*write(?:ln)?\b",
}
RUNNABLE = {"", "text/javascript", "application/javascript", "module"}


def _strip_js_comments(source: str) -> str:
    source = re.sub(r"/\*.*?\*/", " ", source, flags=re.S)
    return re.sub(r"(?m)(?:^|(?<=[\s;{}(),]))//.*$", " ", source)


def _inline_scripts(path: Path) -> list[str]:
    out = []
    for attrs, body in re.findall(r"<script\b([^>]*)>(.*?)</script>", _read(path), re.S):
        kind = re.search(r'\btype="([^"]*)"', attrs)
        if "src=" in attrs or (kind.group(1) if kind else "") not in RUNNABLE or not body.strip():
            continue
        out.append(body.strip())
    return out


def _bootstrap() -> str:
    """The theme bootstrap every knowledge page shares, taken from /knowledge/ itself."""
    found = [s for s in _inline_scripts(KNOWLEDGE / "index.html") if "nirmaan-theme" in s]
    assert len(found) == 1
    return found[0]


def test_the_shared_theme_bootstrap_is_one_pinned_script() -> None:
    boot = _bootstrap()
    # Its one use of storage is reading the theme choice, which the privacy page discloses.
    assert re.findall(r"\blocalStorage\.\w+\([^)]*\)", boot) == ["localStorage.getItem('nirmaan-theme')"]
    for path in PAGES:
        for script in _inline_scripts(path):
            if "nirmaan-theme" in script:
                assert script == boot, _rel(path)


def _js_api_violations() -> dict[str, list[str]]:
    boot = _bootstrap()
    sources = [(_target(p), _read(p)) for p in SCRIPTS]
    sources += [(_target(p), s) for p in PAGES for s in _inline_scripts(p) if s != boot]
    found: dict[str, list[str]] = {}
    for target, source in sources:
        code = _strip_js_comments(source)
        for name, pattern in BANNED_JS.items():
            if re.search(pattern, code):
                found.setdefault(target, []).append(name)
    return found


def test_knowledge_scripts_use_no_banned_api() -> None:
    _check_allowlisted("js-api", _js_api_violations())


# --- Motion (C12) -------------------------------------------------------------------------


def _css_sources() -> list[tuple[str, str]]:
    sources = [(_target(p), _read(p)) for p in STYLESHEETS]
    for path in PAGES:
        for css in re.findall(r"<style\b[^>]*>(.*?)</style>", _read(path), re.S):
            sources.append((_target(path), css))
        for css in re.findall(r'\sstyle="([^"]*)"', _read(path)):
            sources.append((_target(path), f"[style]{{{css}}}"))
    return sources


def _css_rules(css: str):
    """Yield (at-rule preludes, selector, declarations) for every style rule."""
    css = re.sub(r"/\*.*?\*/", " ", css, flags=re.S)
    stack: list[str] = []
    buf = ""
    for ch in css:
        if ch == "{":
            stack.append(buf.split(";")[-1].strip())
            buf = ""
        elif ch == "}":
            if buf.strip() and stack and not stack[-1].startswith("@"):
                yield stack[:-1], stack[-1], buf
            if stack:
                stack.pop()
            buf = ""
        else:
            buf += ch


MOTION_PROPERTY = re.compile(r"^\s*(animation|transition)(?:-[a-z-]+)?\s*:\s*(.*?)\s*(?:!important)?\s*$", re.S)
SCOPED = re.compile(r"^(?:html)?\.motion(?![\w-])")


def _unscoped_rules(css: str) -> list[str]:
    """Rules that animate or transition something without html.motion in every selector."""
    out = []
    for preludes, selector, body in _css_rules(css):
        if any(p.startswith("@keyframes") for p in preludes):
            continue
        moving = [m.group(0).strip() for d in body.split(";") if (m := MOTION_PROPERTY.match(d))
                  and m.group(2).strip() not in {"none", "0s", "0"}]
        if moving and not all(SCOPED.match(s.strip()) for s in selector.split(",")):
            out.append(f"{selector} {{ {moving[0]} }}")
    return out


def _motion_scope_violations() -> dict[str, list[str]]:
    found: dict[str, list[str]] = {}
    for target, css in _css_sources():
        if bad := _unscoped_rules(css):
            found.setdefault(target, []).extend(bad)
    return found


def _infinite_violations() -> dict[str, list[str]]:
    found: dict[str, list[str]] = {}
    for target, css in _css_sources():
        if re.search(r"\binfinite\b", re.sub(r"/\*.*?\*/", " ", css, flags=re.S)):
            found.setdefault(target, []).append("infinite")
    for path in SCRIPTS:
        if re.search(r"\bInfinity\b", _strip_js_comments(_read(path))):
            found.setdefault(_target(path), []).append("Infinity")
    return found


def test_every_animation_and_transition_is_scoped_under_html_motion() -> None:
    _check_allowlisted("motion-scope", _motion_scope_violations())


def test_nothing_animates_forever() -> None:
    _check_allowlisted("no-infinite", _infinite_violations())


def test_the_motion_scope_check_catches_an_unscoped_rule() -> None:
    css = "@layer pages{.a{transition:opacity .2s}.motion .b,html.motion .c{animation:x 1s}" \
          "@media(prefers-reduced-motion:reduce){.b{animation:none}}@keyframes x{to{opacity:1}}}"
    assert _unscoped_rules(css) == [".a { transition:opacity .2s }"]


# --- Pictures (C10, C12) ------------------------------------------------------------------

DRAWN = re.compile(r"<(?:rect|path|circle|line|polyline|polygon|ellipse|text|g|use|image)\b")


def _drawn_svg_violations() -> dict[str, list[str]]:
    found: dict[str, list[str]] = {}
    for path in PAGES:
        for attrs, body in re.findall(r"<svg\b([^>]*)>(.*?)</svg>", _read(path), re.S):
            if re.search(r'\brole="img"', attrs) and not DRAWN.search(body):
                name = re.search(r'\bid="([^"]+)"', attrs)
                found.setdefault(_target(path), []).append(name.group(1) if name else attrs.strip()[:60])
    return found


def test_every_svg_img_is_drawn_in_the_html() -> None:
    _check_allowlisted("drawn-svg", _drawn_svg_violations())


NATIVE = {"a", "button", "summary", "input", "select", "textarea", "label", "option"}


def _pointer_only_violations() -> dict[str, list[str]]:
    """Elements styled with cursor: pointer that a keyboard cannot reach."""
    shared = [css for target, css in _css_sources() if target.endswith(".css")]
    found: dict[str, list[str]] = {}
    for path in PAGES:
        page = _read(path)
        own = re.findall(r"<style\b[^>]*>(.*?)</style>", page, re.S)
        elements = re.findall(r"<([a-zA-Z][\w-]*)\b([^>]*)>", page)
        for css in own + shared:
            for _, selector, body in _css_rules(css):
                if not re.search(r"cursor\s*:\s*pointer", body):
                    continue
                for sel in selector.split(","):
                    last = re.split(r"[\s>+~]+", sel.strip())[-1].split(":")[0]
                    tag = re.match(r"^[a-zA-Z][\w-]*", last)
                    classes = re.findall(r"\.([\w-]+)", last)
                    if (tag and tag.group(0) in NATIVE) or not classes:
                        continue
                    for el_tag, attrs in elements:
                        have = set((re.search(r'\bclass="([^"]*)"', attrs) or [None, ""])[1].split())
                        if (set(classes) <= have and (not tag or el_tag == tag.group(0))
                                and el_tag not in NATIVE and "tabindex=" not in attrs):
                            found.setdefault(_target(path), []).append(f"<{el_tag} class={sorted(have)}>")
    return found


def test_nothing_clickable_is_pointer_only() -> None:
    _check_allowlisted("pointer-only", _pointer_only_violations())


# --- Product mentions (C19) ---------------------------------------------------------------

HOME_LINE = "IP Nirmaan is an early semiconductor IP project. These notes are for anyone curious about chips."
AFFILIATION_LINE = ("IP Nirmaan is not affiliated with any company named here, "
                    "and naming one is not an endorsement.")
PRODUCT = re.compile(r"(?i)\bIP\s+Nirmaan\b|\bVeriTriage\b")


def _product_violations() -> dict[str, list[str]]:
    found: dict[str, list[str]] = {}
    for path in PAGES:
        text = _main_text(path).replace(AFFILIATION_LINE, " ")
        if _target(path) == "index":
            text = text.replace(HOME_LINE, " ", 1)
        hits = PRODUCT.findall(text)
        if hits:
            found[_target(path)] = hits
    return found


def test_the_home_page_keeps_its_one_product_line() -> None:
    assert _read(KNOWLEDGE / "index.html").count(HOME_LINE) == 1


def test_lessons_never_mention_the_product() -> None:
    _check_allowlisted("product", _product_violations())


def test_the_product_check_reads_labels_and_text() -> None:
    planted = _text('<main><p aria-label="About IP  Nirmaan">x</p><p>Try <a href="/">VeriTriage</a></p></main>')
    assert len(PRODUCT.findall(planted)) == 2


# --- Fact-check files (C16) ---------------------------------------------------------------

# The twelve explainers of "Chips for everyone" were checked under the 2026-12-06 rules (E1 to
# E12). Their files are kept as they were; every later lesson's file records the C16 items.
FIRST_COURSE = {
    "inside-a-chip", "kinds-of-chips", "sand-to-wafer", "india-sand-to-chips", "how-chips-get-printed",
    "wafer-to-chip", "what-is-chip-ip", "how-chips-talk", "idea-to-tape-out", "checking-a-chip",
    "chip-business-map", "india-chip-companies",
}
VERDICTS = ("holds", "kept", "reworded", "removed")


def _lessons() -> list[str]:
    """Every page with a Sources section is a lesson (hubs and course pages have none)."""
    return sorted(p.parent.name for p in KNOWLEDGE.glob("*/index.html")
                  if re.search(r'<section\b[^>]*\bid="sources"', _read(p)))


def _claim_rows(text: str) -> list[list[str]]:
    rows = []
    for line in text.splitlines():
        if re.match(r"^\|\s*[A-Z]?\d+[a-z]?\s*\|", line):
            rows.append([c.strip() for c in line.strip().strip("|").split("|")])
    return rows


def test_the_twelve_explainers_are_lessons() -> None:
    assert FIRST_COURSE <= set(_lessons())


@pytest.mark.parametrize("slug", _lessons())
def test_every_lesson_has_its_fact_check_file(slug: str) -> None:
    path = FACTCHECK / f"{slug}.md"
    assert path.exists(), slug
    text = _read(path)
    assert re.match(rf"# Fact check: .+ \(/knowledge/{re.escape(slug)}/\)\n", text), slug
    assert re.search(r"^Date: \d{4}-\d{2}-\d{2}\.", text, re.M), slug
    rows = _claim_rows(text)
    assert rows, slug
    for row in rows:
        assert row[-1].lower().startswith(VERDICTS), (slug, row[0], row[-1][:40])
    assert not re.search(r"(?i)\b(?:approved by|signed off|sign[-]off|verified by)\b", text), slug


def test_later_lessons_record_the_c16_items() -> None:
    # A loop, not a parametrize: there are no later lessons yet, and an empty
    # parametrize is skipped in every CI job, which the test-union check refuses.
    for slug in [s for s in _lessons() if s not in FIRST_COURSE]:
        text = _read(FACTCHECK / f"{slug}.md")
        for line in ("Misconception:", "Figures and code: original", "Check pass:", "Browser check:"):
            assert re.search(rf"^{re.escape(line)}", text, re.M), (slug, line)
        for row in _claim_rows(text):
            assert not row[-1].lower().startswith("kept"), (slug, row[0])
        assert len([r for r in _claim_rows(text) if re.match(r"Check yourself Q\d+:", r[1])]) >= 4, slug
        assert re.search(r"used as: cited", text), slug


# Section 6, quoting (council record 2026-12-07, addendum on quoting, A2). The 80, 800 and 60 word
# limits wait until rows tag which source each quote comes from; reviewers check them until then.
CARVE_OUT = ("Quoted words belong to their authors and stay under the licence named for their source; "
             "this repository's LICENSE does not cover them.")
SOURCE_LINE = re.compile(r"^- (S\d+): (.*)$", re.M)
USED_AS = re.compile(r"used as: cited, (not )?quoted\b")
NOT_OPEN = re.compile(r"(?i:noncommercial|noderivatives|not stated|all rights reserved)|\b(?:NC|ND)\b")
QUOTED = re.compile(r'"([^"]*)"|“([^”]*)”')


def _quoting_problems(text: str) -> list[str]:
    problems, closed = [], set()
    for sid, line in SOURCE_LINE.findall(text):
        used = USED_AS.search(line)
        if not used:
            problems.append(f"{sid}: no 'used as: cited, quoted' or 'used as: cited, not quoted'")
            continue
        licence = line.split("Licence:", 1)[1].split("used as:", 1)[0] if "Licence:" in line else "not stated"
        if NOT_OPEN.search(licence):
            closed.add(sid)
            if not used.group(1):
                problems.append(f"{sid}: a source not open for reuse says 'cited, quoted'")
    if CARVE_OUT not in text:
        problems.append("the carve-out line is missing")
    for row in _claim_rows(text):
        sources = set(re.findall(r"\bS\d+\b", row[2])) if len(row) > 3 else set()
        if sources and sources <= closed:
            for quote in QUOTED.findall(row[3]):
                words = "".join(quote).split()
                if len(words) > 6:
                    problems.append(f"row {row[0]}: a quoted run of {len(words)} words from a source not open for reuse")
    return problems


def test_later_lessons_follow_the_quoting_rule() -> None:
    # A loop, as above: every lesson after the first course, however many there are.
    for slug in [s for s in _lessons() if s not in FIRST_COURSE]:
        assert _quoting_problems(_read(FACTCHECK / f"{slug}.md")) == [], slug


SEEDED = f"""## Sources

- S1: Lessons in Electric Circuits, Tony R. Kuphaldt, https://example.org/a. Licence: CC BY https://creativecommons.org/licenses/by/4.0/; used as: cited, quoted.
- S2: Computation Structures, MIT OpenCourseWare, https://example.org/b. Licence: CC BY-NC-SA 4.0 https://creativecommons.org/licenses/by-nc-sa/4.0/; used as: cited, not quoted.

{CARVE_OUT}

## Claims

| # | Claim as on the page | Source | Where in the source | Verdict |
|---|---|---|---|---|
| 1 | A truth table lists every row | S1, S2 | S1 "Digital signals and gates": "listing all the possible input logic level combinations with their respective output logic levels." S2 #1 "Functional Specifications", paragraph 2: a table of every output for each set of inputs. | holds |
| 2 | Rows in counting order miss none | S2 | S2 #1 "Functional Specifications", paragraph 2: listing the combinations in order guards against leaving one out. | holds |
"""
FULL_QUOTE = ('"It\'s straightforward to systematically enumerate the 8 combinations, which makes it easy to ensure '
              'that no combination is omitted when building the specification."')


def test_the_quoting_check_passes_a_seeded_good_file() -> None:
    assert _quoting_problems(SEEDED) == []


@pytest.mark.parametrize(("change", "problem"), [
    (lambda t: t.replace("paragraph 2: listing the combinations in order guards against leaving one out.",
                         "paragraph 2: " + FULL_QUOTE), "row 2: a quoted run"),
    (lambda t: t.replace("by-nc-sa/4.0/; used as: cited, not quoted.", "by-nc-sa/4.0/; used as: cited, quoted."),
     "S2: a source not open for reuse"),
    (lambda t: t.replace("CC BY-NC-SA 4.0 https://creativecommons.org/licenses/by-nc-sa/4.0/; used as: cited, not",
                         "not stated; used as: cited,"), "S2: a source not open for reuse"),
    (lambda t: t.replace("; used as: cited, quoted.", "; used as: cited."), "S1: no 'used as"),
    (lambda t: t.replace(CARVE_OUT, ""), "carve-out line is missing"),
], ids=["full-quote-from-a-closed-source", "nc-quoted", "not-stated-quoted", "bare-used-as", "no-carve-out"])
def test_the_quoting_check_fails_a_full_quote_from_a_closed_source(change, problem) -> None:
    assert any(problem in p for p in _quoting_problems(change(SEEDED))), _quoting_problems(change(SEEDED))


def test_fact_check_files_are_named_by_slug() -> None:
    names = {p.stem for p in FACTCHECK.glob("*.md") if p.name != "README.md"}
    assert names <= set(_lessons()), sorted(names - set(_lessons()))


# --- The allowlist ------------------------------------------------------------------------

CHECKS = {
    "js-api": _js_api_violations,
    "motion-scope": _motion_scope_violations,
    "no-infinite": _infinite_violations,
    "drawn-svg": _drawn_svg_violations,
    "pointer-only": _pointer_only_violations,
    "product": _product_violations,
}


def test_allowlist_entries_name_their_fix_and_are_still_needed() -> None:
    found = {name: check() for name, check in CHECKS.items()}
    for (check, target), fix in ALLOWLIST.items():
        assert FIX_ID.match(fix), (check, target, fix)
        assert check in CHECKS, check
        assert target in found[check], f"{check} {target} is fixed: remove its ALLOWLIST entry ({fix})"
