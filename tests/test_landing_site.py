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
* The knowledge section (site/knowledge/): every explainer sits in exactly one
  topic hub, the tab bar is the same on every hub, every page is in the
  sitemap with its own canonical URL and the legal links, and explainers keep
  their contract (sources, dates, no ranking words).
* The Content-Security-Policy in site/vercel.json allows inline scripts by
  hash only, and has the hash of every inline script on every page.
"""

from __future__ import annotations

import base64
import hashlib
import importlib.util
import json
import re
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
    for font in ("archivo", "hanken-grotesk", "jetbrains-mono", "baloo2", "nunito"):
        assert (SITE / "assets" / "fonts" / f"{font}.woff2").is_file(), font


def test_shared_components_come_from_nirmaan_online() -> None:
    # Both pages load nirmaan.online's stylesheet first and this site's own
    # after it, so every shared component is nirmaan.online's, unchanged.
    for name in SHELL_PAGES:
        text = (SITE / name).read_text(encoding="utf-8")
        assert text.index('href="/nirmaan.css"') < text.index('href="/styles.css"'), name
        assert 'src="/site.js"' in text, name


# Parts 1 to 3 move into the site's shell in the next pull request; until then they keep their
# former look (knowledge/explainer-legacy.css) and their own skip link, crumbs and footer.
LEGACY = {"/knowledge/sand-to-wafer/", "/knowledge/india-sand-to-chips/", "/knowledge/how-chips-get-printed/"}


def test_explainers_sit_in_the_site_shell() -> None:
    # Every explainer loads the site's stylesheets and script, and carries the overview page's own
    # skip link, header, mobile menu and footer, byte for byte, so no tab feels like another site.
    overview = (KNOWLEDGE / "index.html").read_text(encoding="utf-8")
    want = {region: pattern.findall(overview) for region, pattern in SHELL_REGIONS.items()}
    want["header"] = re.findall(r'<header class="nav".*?</header>', overview, re.S)
    for url in [u for u in _explainers() if u not in LEGACY]:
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


# The knowledge section: an overview, one hub page per topic (the tabs), and
# the illustrated explainers each hub lists.
KNOWLEDGE = SITE / "knowledge"
CARD_LINK = re.compile(r'<h2 class="product-card__name display">\s*<a href="(/knowledge/[^"]+/)">')
KNOWLEDGE_DIRS = sorted(f"/knowledge/{p.parent.name}/" for p in KNOWLEDGE.glob("*/index.html"))


def _read(url: str) -> str:
    return (SITE / url.strip("/") / "index.html").read_text(encoding="utf-8")


def _hubs() -> list[str]:
    return CARD_LINK.findall(_read("/knowledge/"))


def _hub_parts() -> dict[str, list[str]]:
    return {hub: CARD_LINK.findall(_read(hub)) for hub in _hubs()}


def _explainers() -> list[str]:
    return [part for parts in _hub_parts().values() for part in parts]


def _hub_of(url: str) -> str:
    return next(hub for hub, parts in _hub_parts().items() if url in parts)


def test_knowledge_hubs_list_every_explainer_exactly_once() -> None:
    parts = _hub_parts()
    explainers = _explainers()
    assert parts and all(parts.values()), "no hub may be empty"
    assert len(explainers) == len(set(explainers))
    assert not set(parts) & set(explainers)
    assert sorted([*parts, *explainers]) == KNOWLEDGE_DIRS


KTABS = re.compile(r'<nav class="ktabs" aria-label="Knowledge topics">.*?</nav>', re.S)


def test_knowledge_tab_bar_is_the_same_on_every_shell_page() -> None:
    hubs = _hubs()
    first = None
    for url in ["/knowledge/", *hubs]:
        bars = KTABS.findall(_read(url))
        assert len(bars) == 1, url
        bar = bars[0]
        assert re.findall(r'href="([^"]+)" aria-current="page"', bar) == [url], url
        assert re.findall(r'class="ktabs__link" href="([^"]+)"', bar) == ["/knowledge/", *hubs], url
        plain = bar.replace(' aria-current="page"', "")
        first = first or plain
        assert plain == first, url


def test_knowledge_pages_are_findable_and_carry_the_legal_links() -> None:
    sitemap = (SITE / "sitemap.xml").read_text(encoding="utf-8")
    for url in ["/knowledge/", *_hubs(), *_explainers()]:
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
    shell = [*SHELL_PAGES, *(hub.strip("/") + "/index.html" for hub in _hubs())]
    for name in shell:
        page = (SITE / name).read_text(encoding="utf-8")
        for region, pattern in SHELL_REGIONS.items():
            found = pattern.findall(page)
            assert len(found) == 1, (name, region)
            assert len(re.findall(r'<a href="/knowledge/"', found[0])) == 1, (name, region)


# Parts 1 to 3 predate the rule that a picture's first state is drawn in the HTML: some of their
# pictures are drawn by their script, so the static-picture check skips them.
SCRIPT_DRAWN = {"/knowledge/sand-to-wafer/", "/knowledge/india-sand-to-chips/", "/knowledge/how-chips-get-printed/"}


@pytest.mark.parametrize("url", [u for u in KNOWLEDGE_DIRS if u not in CARD_LINK.findall(
    (KNOWLEDGE / "index.html").read_text(encoding="utf-8"))])
def test_explainer_contract(url: str) -> None:
    page = _read(url)
    assert url in _explainers(), url
    assert page.count("<h1") == 1, url
    assert re.search(r"<title>[^<]+</title>", page), url
    assert re.search(r'<meta name="description" content="[^"]+"', page), url
    crumbs = re.search(r'<nav[^>]*\bclass="crumbs[^"]*"[^>]*>.*?</nav>', page, re.S)
    assert crumbs and 'href="/knowledge/"' in crumbs.group(0), url
    for svg in re.findall(r"<svg[^>]*\brole=\"img\"[^>]*>", page):
        assert re.search(r'aria-label="[^"]+"', svg), (url, svg)
    assert f'href="{_hub_of(url)}"' in crumbs.group(0), url
    sources = re.search(r'<section[^>]*id="sources".*?</section>', page, re.S)
    assert sources and 'href="https://' in sources.group(0) and "Last checked:" in sources.group(0), url
    if '<table class="who"' in page:
        assert "IP Nirmaan is not affiliated with any company named here" in page, url
    assert '<nav class="pager"' in page and '<details class="srcs">' in sources.group(0), url
    css = "explainer-legacy.css" if url in LEGACY else "explainer.css"
    assert f'href="/knowledge/{css}"' in page, url
    assert '<details class="deeper">' in page, url
    if url not in SCRIPT_DRAWN:
        for body in re.findall(r'<svg[^>]*\brole="img"[^>]*>(.*?)</svg>', page, re.S):
            assert re.search(r"<(?:rect|path|circle|line|polyline|polygon|ellipse|text|g|use)\b", body), url
    assert not re.search(r"\son[a-z]+\s*=", page), url


def _knav():
    spec = importlib.util.spec_from_file_location("knowledge_nav", ROOT / "scripts" / "knowledge_nav.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def test_knowledge_navigation_is_generated_from_one_reading_path() -> None:
    nav = _knav()
    assert nav.main_check() == [], "run python3 scripts/knowledge_nav.py"
    # The reading path is the hubs' order, with the hub cards' names and taglines.
    assert [f"/knowledge/{s}/" for s, *_ in nav.PATH] == _explainers()
    assert [f"/knowledge/{s}/" for s, *_ in nav.TOPICS] == _hubs()
    cards = {}
    for page_url in ["/knowledge/", *_hubs()]:
        for href, name, tag in re.findall(r'<a href="(/knowledge/[^"]+/)">([^<]+)</a>\s*</h2>\s*'
                                          r'<p class="product-card__tagline">([^<]+)</p>', _read(page_url)):
            cards[href] = (name, tag)
    for slug, topic, name, tag in nav.PATH:
        assert cards[f"/knowledge/{slug}/"] == (name, tag), slug
        assert f"/knowledge/{slug}/" in CARD_LINK.findall(_read(f"/knowledge/{topic}/")), slug
    for slug, label, tag in nav.TOPICS:
        assert cards[f"/knowledge/{slug}/"] == (label, tag), slug


PAGER = re.compile(r'<nav class="k?pager".*?</nav>', re.S)


def _pager_links(page: str) -> dict[str, str]:
    pager = PAGER.findall(page)
    assert len(pager) == 1
    return {rel: href for href, rel in re.findall(r'href="([^"]+)" rel="(prev|next)"', pager[0])}


def test_every_knowledge_page_ends_with_previous_and_next() -> None:
    path = _explainers()
    for i, url in enumerate(path):
        page = _read(url)
        links = _pager_links(page)
        assert links == {"prev": path[i - 1] if i else "/knowledge/",
                         "next": path[i + 1] if i + 1 < len(path) else "/knowledge/"}, url
        assert f"Part {i + 1} of {len(path)}" in page, url
        assert f'<link rel="prefetch" href="{links["next"]}" />' in page, url
        # The pager comes after the story and before the folded sources.
        assert page.index('<nav class="pager"') < page.index('id="sources"'), url
    hubs = _hubs()
    shell = ["/knowledge/", *hubs]
    for i, url in enumerate(shell):
        links = _pager_links(_read(url))
        want = {"next": shell[i + 1] if i + 1 < len(shell) else path[0]}
        if i:
            want["prev"] = shell[i - 1]
        assert links == want, url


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
    # A page's own HTML and script; the site's shell that knowledge_nav.py copies in (header, menu,
    # tabs and footer, about 10 KB, the same on every page) is not counted.
    shell = re.compile(r"<!-- knav:(top|foot) -->.*?<!-- /knav:\1 -->", re.S)
    for folder in sorted(p.parent for p in KNOWLEDGE.glob("*/index.html")):
        weight = sum(len(shell.sub("", f.read_text(encoding="utf-8")).encode()) if f.suffix == ".html"
                     else f.stat().st_size for f in folder.iterdir() if f.suffix in {".html", ".js"})
        assert weight <= 45_000, (folder.name, weight)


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
