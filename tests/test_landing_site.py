"""The landing page (site/) may not claim more than the code can back.

* Every stat tile shows what site/stats.json says. That file is the release
  snapshot scripts/status.py generates from the code (M43), so adding a
  workflow or a skill breaks no test here; the page catches up at release.
* The constitution cards are the constitution: same IDs, same order.
* The copy follows the brief's rules: no dashes, no hype words, no claims the
  project cannot substantiate. The repository README is held to the same
  dash and hype checks.
* Motion is opt-in and switched off under prefers-reduced-motion.
* The launch list (Nirmaan's docs/engineering/list.md) is met: 404 page,
  robots and sitemap, social preview image, icons, and legal links.
* The knowledge section (site/knowledge/), generated from the catalog: every
  live lesson sits on one track page, the tab bar is the same everywhere, every
  page is in the sitemap with its canonical URL and the legal links, one
  numbering per screen, and explainers keep their contract (sources, dates, no
  ranking words).
* The Content-Security-Policy in site/vercel.json allows inline scripts by
  hash only, and has the hash of every inline script on every page.
"""

from __future__ import annotations

import base64
import hashlib
import importlib.util
import json
import re
import sys
from pathlib import Path

import pytest

from nirmaan.company import CONSTITUTION

ROOT = Path(__file__).resolve().parent.parent
SITE = ROOT / "site"
HTML = (SITE / "index.html").read_text(encoding="utf-8")
# The repository's README is public copy too (the GitHub page), so it follows
# the same copy rules as the page.
README = (SITE.parent / "README.md").read_text(encoding="utf-8")


def test_stat_tiles_match_stats_json() -> None:
    stats = json.loads((SITE / "stats.json").read_text(encoding="utf-8"))
    tiles = re.findall(r'data-stat="(\w+)" data-count="(\d+)">(\d+)<', HTML)
    assert [key for key, _, _ in tiles] == [
        "units", "roles", "skills", "workflows", "principles", "knowledge_packs", "tests"]
    for key, count, shown in tiles:
        assert int(count) == int(shown) == stats[key], key


def test_skills_tile_says_defined_and_no_level_tile() -> None:
    # Founder decision, 2026-10-30, gate G8 (recorded in
    # council/records/2026-10-18-capability-buildout.md): the count is skills defined, never read as
    # capability. A practised count or a level tile appears only from
    # committed check records, so none is on the page today.
    tiles = re.findall(
        r'<li class="stat"><span class="stat__num" data-stat="(\w+)"[^>]*>\d+</span>'
        r'<span class="stat__label">([^<]*)</span></li>', HTML)
    assert len(tiles) == HTML.count('class="stat"')
    assert dict(tiles)["skills"] == "skills defined"
    assert "engineering skills" not in HTML
    for key, label in tiles:
        assert not re.search(r"(?i)practi[cs]ed|proven|level|expert", f"{key} {label}"), key


def test_stat_tiles_show_their_final_value_without_javascript() -> None:
    for count, shown in re.findall(r'data-count="(\d+)">(\d+)<', HTML):
        assert count == shown


def test_constitution_cards_are_the_constitution() -> None:
    assert re.findall(r'data-principle="(P\d+)"', HTML) == [p.id for p in CONSTITUTION]


TEXT_SUFFIXES = {".html", ".css", ".js", ".md", ".svg", ".txt", ".xml", ".json"}
# nirmaan.online's own files, copied unchanged so the two sites share every
# component; they follow that repository's conventions, not this one's.
VENDORED = {"nirmaan.css", "site.js", "hero.js"}


# Every page of the site, the knowledge section's included.
PAGES = sorted(p.relative_to(SITE).as_posix() for p in SITE.rglob("*.html"))
# Pages built on the shared shell (nirmaan.online's nav, menu and footer).
SHELL_PAGES = ("index.html", "404.html", "knowledge/index.html")


@pytest.mark.parametrize(
    "path",
    sorted(p.relative_to(SITE).as_posix() for p in SITE.rglob("*")
           if p.is_file() and p.suffix in TEXT_SUFFIXES and p.name not in VENDORED),
)
def test_no_dashes(path: str) -> None:
    text = (SITE / path).read_text(encoding="utf-8")
    assert "\u2014" not in text and "\u2013" not in text


@pytest.mark.parametrize(
    "phrase",
    ["revolutionary", "unleash", "supercharge", "10x", "production-ready",
     "AI employee", "verified RTL", "designs chips"],
)
def test_copy_avoids_hype_and_unbacked_claims(phrase: str) -> None:
    assert phrase.lower() not in HTML.lower()
    assert phrase.lower() not in README.lower()


def test_readme_has_no_dashes() -> None:
    assert "\u2014" not in README and "\u2013" not in README


def test_motion_is_opt_in_and_respects_reduced_motion() -> None:
    assert "prefers-reduced-motion: reduce" in HTML
    css = (SITE / "styles.css").read_text(encoding="utf-8")
    motion_layer = re.sub(r"/\*.*?\*/", "", css[css.index("@layer motion {"):], flags=re.S)
    # Every animated rule in the motion layer is scoped to html.motion, or to
    # the pinned scene (.build.is-pinned), which site.js sets only with motion.
    keyframe_step = re.compile(r"^(from|to|[\d%, ]+)$")
    for selector in re.findall(r"^\s*([^@\s{}][^{}]*)\{", motion_layer, re.M):
        selector = selector.strip()
        if not keyframe_step.match(selector):
            assert selector.startswith((".motion", ".build.is-pinned")), selector


def test_launch_list_items_are_present() -> None:
    for name in ("404.html", "robots.txt", "sitemap.xml", "favicon.svg", "apple-touch-icon.png"):
        assert (SITE / name).is_file(), name
    assert "Sitemap: https://ip.nirmaan.online/sitemap.xml" in (SITE / "robots.txt").read_text()
    assert 'name="robots" content="noindex"' in (SITE / "404.html").read_text()

    png = (SITE / "og-image.png").read_bytes()
    width, height = int.from_bytes(png[16:20], "big"), int.from_bytes(png[20:24], "big")
    assert (width, height) == (1200, 630)
    assert 'property="og:image" content="https://ip.nirmaan.online/og-image.png"' in HTML
    assert 'property="og:image:alt"' in HTML

    for link in ("https://www.nirmaan.online/privacy.html", "https://www.nirmaan.online/terms.html"):
        assert f'href="{link}"' in HTML


def test_the_scene_is_written_in_its_finished_state() -> None:
    # Motion only animates toward what the HTML says: each task's visible
    # state is the last one its timeline reaches, and gates end approved.
    import json

    rows = re.findall(
        r"data-states='([^']+)'>.*?<span class=\"order__state task__state\" data-state=\"([^\"]+)\">([^<]+)<",
        HTML, re.S,
    )
    assert len(rows) == 7
    for states, attr, text in rows:
        final = json.loads(states)[-1][1]
        assert attr == text == final
    assert HTML.count('data-state="approved">approved<') == 2


def test_pages_load_nothing_from_third_parties() -> None:
    # Fonts are self-hosted: a third-party stylesheet would block the first
    # paint. Links to other sites are fine; loaded resources are not.
    for name in PAGES:
        text = (SITE / name).read_text(encoding="utf-8")
        assert not re.search(r'src="https?://', text), name
        assert not re.search(r'<link[^>]+href="https?://(?!ip\.nirmaan\.online)', text), name
    for path in SITE.rglob("*.css"):
        assert "url(http" not in path.read_text(encoding="utf-8"), path.name
    for font in ("archivo", "hanken-grotesk", "jetbrains-mono"):
        assert (SITE / "assets" / "fonts" / f"{font}.woff2").is_file(), font


def test_shared_components_come_from_nirmaan_online() -> None:
    # Both pages load nirmaan.online's stylesheet first and this site's own
    # after it, so every shared component is nirmaan.online's, unchanged.
    for name in SHELL_PAGES:
        text = (SITE / name).read_text(encoding="utf-8")
        assert text.index('href="/nirmaan.css"') < text.index('href="/styles.css"'), name
        assert 'src="/site.js"' in text, name


def test_explainers_sit_in_the_site_shell() -> None:
    # Every explainer loads the site's stylesheets and script, and carries the overview page's own
    # skip link, header, mobile menu and footer, byte for byte, so no tab feels like another site.
    overview = (KNOWLEDGE / "index.html").read_text(encoding="utf-8")
    want = {region: pattern.findall(overview) for region, pattern in SHELL_REGIONS.items()}
    want["header"] = re.findall(r'<header class="nav".*?</header>', overview, re.S)
    for url in _explainers():
        page = _read(url)
        assert page.index('href="/nirmaan.css"') < page.index('href="/styles.css"') < page.index(
            'href="/knowledge/explainer.css"'), url
        assert 'src="/site.js"' in page and '<a class="skip-link" href="#main">' in page, url
        assert '<body class="page page--knowledge explainer" id="top">' in page, url
        for region, found in want.items():
            pattern = SHELL_REGIONS.get(region) or re.compile(r'<header class="nav".*?</header>', re.S)
            assert pattern.findall(page) == found and len(found) == 1, (url, region)
        assert page.index("</header>") < page.index('<nav class="ktabs"') < page.index('<main id="main"'), url
        assert "Nunito" not in page and "Baloo" not in page, url
    for name in VENDORED:
        assert (SITE / name).is_file(), name


# The vendored files are byte for byte the files of one named Nirmaan commit
# (nirmaansoftware/Nirmaan, website/src/static/: styles.css as nirmaan.css,
# site.js, hero.js). site/README.md records the same commit. To update them,
# change Nirmaan first, copy the three files from the new commit, and change
# this commit and these hashes together.
VENDORED_SOURCE_COMMIT = "bac3965b2d98388df7cb29a34e95992c86140ec0"
VENDORED_SHA256 = {
    "nirmaan.css": "822a3e76d2b003e7791256f58a05216a27be9cb1bbeaa9d0601d5956a8547abf",
    "site.js": "228cc15dc4bc58f3ed7e82b3d3809a0d6f640b8fbd8064613537fc437f68412d",
    "hero.js": "eab31c549dc91cbfe224b6b03e03e2071b51911b5ca1af80543be57b20b0ae1b",
}


def _sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


@pytest.mark.parametrize("name", sorted(VENDORED))
def test_vendored_file_is_the_pinned_nirmaan_commit(name: str) -> None:
    assert set(VENDORED_SHA256) == VENDORED
    actual = _sha256((SITE / name).read_bytes())
    assert actual == VENDORED_SHA256[name], (
        f"site/{name} is not Nirmaan {VENDORED_SOURCE_COMMIT}'s copy; "
        "change Nirmaan first, then copy the file unchanged and update the pin"
    )


def test_vendored_commit_is_recorded_in_the_readme() -> None:
    readme = (SITE / "README.md").read_text(encoding="utf-8")
    assert VENDORED_SOURCE_COMMIT in readme


@pytest.mark.parametrize("name", sorted(VENDORED))
def test_vendored_pin_catches_a_one_byte_change(name: str) -> None:
    data = bytearray((SITE / name).read_bytes())
    for index in (0, len(data) // 2, len(data) - 1):
        changed = bytearray(data)
        changed[index] ^= 0x01
        assert _sha256(bytes(changed)) != VENDORED_SHA256[name], index


def test_github_is_one_quiet_footer_link() -> None:
    # Founder decision 2026-10-16 (council record of that date): the source is
    # linked once, in the footer, never from the hero, the navigation or a
    # call to action.
    for name in SHELL_PAGES:
        page = (SITE / name).read_text(encoding="utf-8")
        assert page.lower().count("github.com") == 1, name
        footer = page.split('class="footer__base', 1)[1]
        assert "github.com/nirmaansoftware/ip-nirmaan" in footer, name


def test_partner_offer_stays_early_and_unpriced() -> None:
    # Council record 2026-10-16: the design-partner offer shows no price and
    # claims no partner until one has signed.
    section = HTML.split('id="partners"', 1)[1].split('class="cta-band"', 1)[0]
    assert "early" in section.lower()
    for mark in ("\u20b9", "$", "usd", "lakh"):
        assert mark not in section.lower(), mark
    assert "We have no design partners yet." in HTML


# Content-Security-Policy (council item I4, the ip copy of Nirmaan's N14). It
# ships as Report-Only; enforcing it is a later change after a preview check.
CSP_KEYS = ("content-security-policy", "content-security-policy-report-only")
RUNNABLE_TYPES = {"", "text/javascript", "application/javascript", "module", "speculationrules"}


def _csp() -> dict[str, list[str]]:
    # The one CSP header on /(.*). Enforcing it renames the Report-Only header;
    # two at once would let one go unchecked, so that fails here.
    config = json.loads((SITE / "vercel.json").read_text(encoding="utf-8"))
    values = [header["value"]
              for rule in config["headers"] if rule["source"] == "/(.*)"
              for header in rule["headers"] if header["key"].lower() in CSP_KEYS]
    assert len(values) == 1, "site/vercel.json needs exactly one CSP header on /(.*)"
    directives = (d.split() for d in values[0].split(";") if d.strip())
    return {name: sources for name, *sources in directives}


def _inline_script_hashes(page: str) -> set[str]:
    page = re.sub(r"<!--.*?-->", "", page, flags=re.S)
    hashes = set()
    for attrs, body in re.findall(r"<script(\s[^>]*)?>(.*?)</script\s*>", page, re.S | re.I):
        if re.search(r"\ssrc\s*=", attrs, re.I):
            continue
        kind = re.search(r'\stype\s*=\s*"([^"]*)"', attrs, re.I)
        if (kind.group(1).strip().lower() if kind else "") not in RUNNABLE_TYPES:
            continue
        digest = base64.b64encode(hashlib.sha256(body.encode("utf-8")).digest()).decode()
        hashes.add(f"'sha256-{digest}'")
    return hashes


def test_csp_script_src_has_exactly_the_inline_script_hashes() -> None:
    # A changed inline script (the theme bootstrap) changes its hash: put the
    # new one in site/vercel.json and drop the old one.
    used = set()
    for path in sorted(SITE.rglob("*.html")):
        used |= _inline_script_hashes(path.read_text(encoding="utf-8"))
    assert used, "expected the inline theme bootstrap"
    allowed = {s for s in _csp()["script-src"] if s.startswith("'sha256-")}
    assert allowed == used


def test_csp_hash_catches_a_one_byte_change() -> None:
    page = "<script>a</script>"
    assert _inline_script_hashes(page) != _inline_script_hashes(page.replace(">a<", ">b<"))
    assert _inline_script_hashes('<script src="/x.js"></script><script type="application/ld+json">{}</script>') == set()


def test_csp_is_strict_where_this_site_allows() -> None:
    csp = _csp()
    assert "'unsafe-inline'" not in csp["script-src"]
    assert "'unsafe-eval'" not in csp["script-src"]
    assert csp["default-src"] == ["'self'"]
    assert csp["frame-ancestors"] == ["'none'"]
    assert csp["object-src"] == ["'none'"]
    assert csp["base-uri"] == ["'self'"]
    # This site posts no form and calls no third party (no Web3Forms).
    assert csp["connect-src"] == ["'self'"]
    assert csp["form-action"] == ["'self'"]


# The knowledge section: home, track pages (the tabs), course pages and lessons (scripts/knowledge_nav.py).
KNOWLEDGE = SITE / "knowledge"
CARD_LINK = re.compile(r'<h2 class="product-card__name display">\s*<a href="(/knowledge/[^"]+/)">')
KNOWLEDGE_DIRS = sorted(f"/knowledge/{p.parent.name}/" for p in KNOWLEDGE.glob("*/index.html"))


def _knav():
    spec = importlib.util.spec_from_file_location("knowledge_nav", ROOT / "scripts" / "knowledge_nav.py")
    mod = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = mod  # dataclasses look their module up here
    spec.loader.exec_module(mod)
    return mod


NAV = _knav()
CATALOG = NAV.load_catalog()
LIVE = [lesson for lesson in CATALOG.lessons if lesson.status == "live"]
COURSES = [f"/knowledge/{c.slug}/" for c in CATALOG.courses.values() if c.published]


def _read(url: str) -> str:
    return (SITE / url.strip("/") / "index.html").read_text(encoding="utf-8")


def _hubs() -> list[str]:
    """The track pages, as the Knowledge home's cards list them."""
    return CARD_LINK.findall(_read("/knowledge/"))


def _hub_parts() -> dict[str, list[str]]:
    return {hub: CARD_LINK.findall(_read(hub)) for hub in _hubs()}


def _explainers() -> list[str]:
    """Every live lesson, in the suggested route's order."""
    return [lesson.url for lesson in LIVE]


def _hub_of(url: str) -> str:
    lesson = next(lesson for lesson in LIVE if lesson.url == url)
    return f"/knowledge/{NAV.track_of(CATALOG, lesson).slug}/"


def test_track_pages_list_every_live_lesson_and_course_once() -> None:
    parts = _hub_parts()
    listed = [part for found in parts.values() for part in found]
    assert _hubs() == [f"/knowledge/{t.slug}/" for t in CATALOG.tracks]
    assert parts and all(parts.values()), "no track page may be empty"
    assert len(listed) == len(set(listed))
    # A track page lists the Start courses' live lessons and every other published course, whose own lessons
    # are listed on the course page (knowledge_nav.in_track).
    starts = {f"/knowledge/{c}/" for c in CATALOG.start}
    first = [x.url for c in CATALOG.start for x in CATALOG.courses[c].live]
    assert sorted(listed) == sorted({*first, *COURSES} - starts)
    for hub, found in parts.items():
        assert all(_hub_of(u) == hub for u in found if u in _explainers()), hub
    drafts = [lesson.url for lesson in CATALOG.lessons if NAV.state(lesson) == "draft"]
    learner = [f"/knowledge/{slug}/" for slug in NAV.LEARNER]  # glossary and A to Z
    assert KNOWLEDGE_DIRS == sorted([*parts, *COURSES, *_explainers(), *drafts, *learner])


KTABS = re.compile(r'<nav class="ktabs" aria-label="Knowledge topics">.*?</nav>', re.S)


def test_knowledge_tab_bar_is_the_same_on_every_shell_page() -> None:
    hubs = _hubs()
    first = None
    for url in ["/knowledge/", *hubs, *COURSES]:
        bars = KTABS.findall(_read(url))
        assert len(bars) == 1, url
        bar = bars[0]
        current = re.findall(r'href="([^"]+)" aria-current="(page|true)"', bar)
        # A course page marks its track (or Start) as "true"; the home and track pages are the tab itself.
        assert len(current) == 1 and (url in COURSES or current == [(url, "page")]), url
        assert re.findall(r'class="ktabs__link" href="([^"]+)"', bar) == ["/knowledge/", *hubs], url
        assert re.findall(r'class="ktabs__link" href="/knowledge/"[^>]*>([^<]+)<', bar) == ["Start"], url
        plain = re.sub(r' aria-current="(page|true)"', "", bar)
        first = first or plain
        assert plain == first, url


def test_knowledge_pages_are_findable_and_carry_the_legal_links() -> None:
    sitemap = (SITE / "sitemap.xml").read_text(encoding="utf-8")
    for url in ["/knowledge/", *_hubs(), *COURSES, *_explainers()]:
        page = _read(url)
        assert f"<loc>https://ip.nirmaan.online{url}</loc>" in sitemap, url
        assert f'rel="canonical" href="https://ip.nirmaan.online{url}"' in page, url
        assert "noindex" not in page, url
        for link in ("https://www.nirmaan.online/privacy.html", "https://www.nirmaan.online/terms.html"):
            assert f'href="{link}"' in page, (url, link)
        # Every local script and stylesheet the page loads exists.
        for ref in re.findall(r'(?:src|href)="(/[^"]+\.(?:js|css|woff2))"', page):
            assert (SITE / ref.lstrip("/")).is_file(), (url, ref)


SHELL_REGIONS = {
    "nav": re.compile(r'<nav class="nav__links".*?</nav>', re.S),
    "menu": re.compile(r'<ul class="menu__links".*?</ul>', re.S),
    "footer": re.compile(r'<footer class="footer">.*?</footer>', re.S),
}


def test_every_shell_page_links_to_knowledge_in_nav_menu_and_footer() -> None:
    shell = [*SHELL_PAGES, *(url.strip("/") + "/index.html" for url in [*_hubs(), *COURSES])]
    for name in shell:
        page = (SITE / name).read_text(encoding="utf-8")
        for region, pattern in SHELL_REGIONS.items():
            found = pattern.findall(page)
            assert len(found) == 1, (name, region)
            assert len(re.findall(r'<a href="/knowledge/"', found[0])) == 1, (name, region)


# Every picture's first state is drawn in the HTML; no page is skipped by the static-picture check.
SCRIPT_DRAWN: set[str] = set()


@pytest.mark.parametrize("url", [lesson.url for lesson in CATALOG.lessons if NAV.state(lesson) != "planned"])
def test_explainer_contract(url: str) -> None:
    page = _read(url)
    assert page.count("<h1") == 1, url
    assert re.search(r"<title>[^<]+</title>", page), url
    assert re.search(r'<meta name="description" content="[^"]+"', page), url
    crumbs = re.search(r'<nav aria-label="Breadcrumb" class="crumbs mono">.*?</nav>', page, re.S)
    assert crumbs and 'href="/knowledge/"' in crumbs.group(0), url
    for svg in re.findall(r"<svg[^>]*\brole=\"img\"[^>]*>", page):
        assert re.search(r'aria-label="[^"]+"', svg), (url, svg)
    course = CATALOG.courses[next(lesson.course for lesson in CATALOG.lessons if lesson.url == url)]
    assert (f'href="/knowledge/{course.slug}/"' in crumbs.group(0)) == course.published, url
    sources = re.search(r'<section[^>]*id="sources".*?</section>', page, re.S)
    assert sources and 'href="https://' in sources.group(0) and "Last checked:" in sources.group(0), url
    if '<table class="who"' in page:
        assert "IP Nirmaan is not affiliated with any company named here" in page, url
    assert '<nav class="pager"' in page and '<details class="srcs">' in sources.group(0), url
    assert 'href="/knowledge/explainer.css"' in page, url
    assert '<details class="deeper">' in page, url
    if url not in SCRIPT_DRAWN:
        for body in re.findall(r'<svg[^>]*\brole="img"[^>]*>(.*?)</svg>', page, re.S):
            assert re.search(r"<(?:rect|path|circle|line|polyline|polygon|ellipse|text|g|use)\b", body), url
    assert not re.search(r"\son[a-z]+\s*=", page), url


def test_knowledge_navigation_is_generated_from_the_catalog() -> None:
    assert NAV.main_check() == [], "run python3 scripts/knowledge_nav.py"
    # The cards repeat the catalog's names and taglines.
    cards = {}
    for page_url in ["/knowledge/", *_hubs()]:
        for href, name, tag in re.findall(r'<a href="(/knowledge/[^"]+/)">([^<]+)</a>\s*</h2>\s*'
                                          r'<p class="product-card__tagline">([^<]+)</p>', _read(page_url)):
            cards[href] = (name, tag)
    for lesson in LIVE:
        if lesson.course in CATALOG.start:
            assert cards[lesson.url] == (lesson.title, lesson.tagline), lesson.slug
    for track in CATALOG.tracks:
        assert cards[f"/knowledge/{track.slug}/"] == (track.label, track.tagline), track.slug


def test_knowledge_home_has_the_portal_line_and_the_suggested_route() -> None:
    home = _read("/knowledge/")
    # C28's line less "Free to read, ": the notes line says "Free" once (C29).
    assert ('<p class="lede">Learn how chips work, are made and are designed, one picture at a time.'
            ' No sign-up.</p>') in home
    route = re.search(r'<section class="section" aria-labelledby="route-title">.*?</section>', home, re.S).group(0)
    assert "Suggested route" in route
    assert re.findall(r'<a href="(/knowledge/[^"]+/)">', route) == [
        u for c in CATALOG.courses.values() if c.published
        for u in [f"/knowledge/{c.slug}/", *(lesson.url for lesson in c.live)]]


NOTES = ("Free self-study notes. Not a qualification and not recognised by AICTE, UGC or any university.",
         "Company, product, protocol and tool names are trademarks of their owners.")


def test_every_knowledge_page_carries_the_two_generated_notes_lines() -> None:
    for path in sorted(KNOWLEDGE.glob("**/index.html")):
        page = path.read_text(encoding="utf-8")
        end = re.search(r"<!-- knav:end -->(.*?)<!-- /knav:end -->", page, re.S)
        assert end, path.parent.name
        for line in NOTES:
            assert page.count(line) == 1 and line in end.group(1), (path.parent.name, line)


PAGER = re.compile(r'<nav class="k?pager".*?</nav>', re.S)


def _pager_links(page: str) -> dict[str, str]:
    pager = PAGER.findall(page)
    assert len(pager) == 1
    return {rel: href for href, rel in re.findall(r'href="([^"]+)" rel="(prev|next)"', pager[0])}


def test_every_knowledge_page_ends_with_previous_and_next() -> None:
    # Previous and Next stay inside a course and step over lessons not yet live; the first live lesson goes
    # back to the course page, the last one on to the next published course (or back to its own course page).
    for course in CATALOG.courses.values():
        if not course.published:
            continue
        home = f"/knowledge/{course.slug}/"
        later = NAV.next_course(CATALOG, course)
        lessons = [lesson.url for lesson in course.live]
        for i, lesson in enumerate(course.live):
            page = _read(lesson.url)
            links = _pager_links(page)
            last = f"/knowledge/{later.slug}/" if later else home
            assert links == {"prev": lessons[i - 1] if i else home,
                             "next": lessons[i + 1] if i + 1 < len(lessons) else last}, lesson.url
            assert f'<link rel="prefetch" href="{links["next"]}" />' in page, lesson.url
            assert (f'Lesson {lesson.number} of {len(course.lessons)} in <a href="{home}">'
                    in PAGER.findall(page)[0]), lesson.url
            assert page.index(NOTES[0]) < page.index('<nav class="pager"'), url
        assert _pager_links(_read(home))["next"] == lessons[0], home
    shell = ["/knowledge/", *_hubs()]
    for i, url in enumerate(shell):
        want = {"next": shell[i + 1] if 0 < i < len(shell) - 1 else COURSES[0]}
        if i:
            want["prev"] = shell[i - 1]
        assert _pager_links(_read(url)) == want, url


def test_one_numbering_per_screen() -> None:
    # A lesson shows only "Lesson k of N in <course>", N being the course's planned count, and its
    # breadcrumb ends with its own title; no generated region writes the old "Part k".
    generated = re.compile(r"<!-- knav:(\w+) -->(.*?)<!-- /knav:\1 -->", re.S)
    for lesson in CATALOG.lessons:
        if NAV.state(lesson) == "planned":
            continue
        page = _read(lesson.url)
        course = CATALOG.courses[lesson.course]
        numbers = re.findall(r"Lesson (\d+) of (\d+)", page)
        assert numbers and set(numbers) == {(str(lesson.number), str(len(course.lessons)))}, lesson.slug
        crumbs = re.search(r'<nav aria-label="Breadcrumb" class="crumbs mono">.*?</nav>', page, re.S).group(0)
        assert crumbs.endswith(f'<li aria-current="page">{lesson.title}</li></ol></nav>'), lesson.slug
    for path in sorted(KNOWLEDGE.glob("**/index.html")):
        page = path.read_text(encoding="utf-8")
        regions = "".join(body for _, body in generated.findall(page))
        assert not re.search(r"(?i)\bpart \d+\b", regions), path.parent.name
        assert not re.search(r"Part \d+ of \d+", page), path.parent.name


def test_explainers_carry_topic_tabs_and_jump_list() -> None:
    hubs = _hubs()
    for url in _explainers():
        page = _read(url)
        hero = page[page.index('<header class="band hero">'):]
        hero = hero[:hero.index("</header>")]
        tabs = re.search(r'<nav class="ktabs" aria-label="Knowledge topics">.*?</nav>', page, re.S)
        assert tabs, url
        assert re.findall(r'class="ktabs__link" href="([^"]+)"', tabs.group(0)) == ["/knowledge/", *hubs], url
        assert re.findall(r'href="([^"]+)" aria-current="true"', tabs.group(0)) == [_hub_of(url)], url
        assert '<nav class="topics"' not in page and '<nav class="band next"' not in page, url
        ids = set(re.findall(r'\bid="([^"]+)"', page))
        jump = re.search(r'<nav class="jump".*?</nav>', page, re.S)
        targets = re.findall(r'href="#([^"]+)"', jump.group(0) if jump else hero)
        assert targets and set(targets) <= ids, url
        sources = re.search(r'<section[^>]*id="sources".*?</section>', page, re.S).group(0)
        count = re.search(r'class="srcs__count">\((\d+)\)<', sources)
        assert count and int(count.group(1)) == len(re.findall(r"<li\b", sources)), url


def test_knowledge_pages_stay_within_the_weight_budget() -> None:
    # A page's own HTML and script (knowledge_nav.own_bytes, the measure the lesson anatomy test uses too):
    # the site's shell that knowledge_nav.py copies in (header, menu, tabs and footer, about 10 KB, the same
    # on every page) is not counted.
    for folder in sorted(p.parent for p in KNOWLEDGE.glob("*/index.html")):
        weight = NAV.own_bytes(folder)
        # The A to Z page lists every lesson and word, so it grows with each course.
        assert weight <= (150_000 if folder.name == "a-z" else 45_000), (folder.name, weight)


BANNED_ON_KNOWLEDGE = [
    "leader", "leaders", "leading", "best", "dominant", "dominates", "world-class", "cutting-edge",
    "revolutionary", "guarantee", "guaranteed", "seamless", "game-changing", "next-gen",
    "unparalleled", "designs chips", "AI verifies", "AI designs", "proved correct", "silicon-proven",
    "design partner", "design partners",
]


def test_knowledge_pages_avoid_ranking_and_hype_words() -> None:
    for path in sorted(KNOWLEDGE.rglob("*.html")):
        page = path.read_text(encoding="utf-8")
        text = re.sub(r"<(style|script)\b.*?</\1>", " ", page, flags=re.S)
        text = re.sub(r"<[^>]+>", " ", text)
        text = text.replace("best friends", "")  # part 1's "It's like", not a ranking
        for word in BANNED_ON_KNOWLEDGE:
            assert not re.search(rf"(?i)\b{re.escape(word)}\b", text), (path.name, path.parent.name, word)


def test_who_makes_it_tables_and_shares_are_dated() -> None:
    for path in sorted(KNOWLEDGE.rglob("*.html")):
        page = path.read_text(encoding="utf-8")
        for tag in re.findall(r'<table class="who"[^>]*>', page):
            assert re.search(r'data-asof="\d{4}-\d{2}"', tag), (path.parent.name, tag)
        for tag, body in re.findall(r'(<p class="share"[^>]*>)(.*?)</p>', page, re.S):
            assert re.search(r'data-asof="\d{4}-\d{2}"', tag), (path.parent.name, tag)
            assert 'href="https://' in body, (path.parent.name, body)


def test_knowledge_tabs_style_sits_in_the_pages_layer() -> None:
    css = (SITE / "styles.css").read_text(encoding="utf-8")
    motion = css.index("@layer motion {")
    assert css.index("@layer pages {") < css.index(".ktabs {") < motion
    assert ".ktabs" not in css[motion:]


def test_vercel_deploys_main_only():
    """Every push to a branch built a Vercel preview, and the account's daily deployment limit then refused
    main's own deploys ("retry in 24 hours"). Previews are not a required check, so only main deploys: any
    true rule wins in Vercel, and `**` (minimatch) also matches branch names with a slash."""
    config = json.loads((SITE / "vercel.json").read_text(encoding="utf-8"))
    assert config["git"]["deploymentEnabled"] == {"main": True, "**": False}


def test_own_bytes_leaves_out_the_site_shell_on_learner_pages_too() -> None:
    # The glossary and A to Z are built on the Knowledge home's shell without knav markers; the header,
    # menu and footer they carry are the same bytes as every page's and are not the page's own (C9).
    top, foot = NAV.site_shell()
    for name in ("a-z", "glossary"):
        folder = KNOWLEDGE / name
        page = (folder / "index.html").read_text(encoding="utf-8")
        assert top in page and foot in page, name
        scripts = sum(p.stat().st_size for p in folder.glob("*.js"))
        assert NAV.own_bytes(folder) == len(page.encode()) - len(top.encode()) - len(foot.encode()) + scripts, name
