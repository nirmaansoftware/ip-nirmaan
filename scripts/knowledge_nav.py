"""Knowledge navigation: one reading path, written into every knowledge page.

    python3 scripts/knowledge_nav.py          # write the navigation into site/knowledge/
    python3 scripts/knowledge_nav.py --check  # exit 1 if any page differs from what it would write

The reading path (PATH) and the topics (TOPICS) are the single source of truth for: the topic tab row
under the site header on every knowledge page, each explainer's breadcrumb, its "Jump to a stop" list
under the hero, the previous and next pager at the end of every explainer, hub and the overview, the
prefetch of the next page, and the Sources count. Names and teasers repeat the hub card texts
(tests/test_landing_site.py checks they agree).

Every explainer also gets the site's own skip link, header, mobile menu and footer, copied from the
overview page (site/knowledge/index.html), so moving between knowledge pages never leaves the site.
"""
from __future__ import annotations

import html
import re
import sys
from pathlib import Path

SITE = Path(__file__).resolve().parent.parent / "site"
KNOWLEDGE = SITE / "knowledge"

# (slug, tab label, overview card tagline)
TOPICS = [
    ("how-chips-work", "How chips work", "What is inside a chip: billions of tiny switches, and how they compute."),
    ("making-chips", "Making chips", "From sand to a printed wafer: the materials, the machines and the chemistry."),
    ("chip-ip", "Chip IP", "The ready-made blocks most chips are built from, and who sells them."),
    ("designing-chips", "Chip design", "How an idea becomes a chip design, and why most of the work is checking it."),
    ("who-makes-what", "Who makes what", "The chip business link by link, and where India stands."),
]

# The reading path, in order: (slug, topic slug, card name, card tagline)
PATH = [
    ("inside-a-chip", "how-chips-work", "What is inside a chip?", "Billions of tiny switches, and how they compute."),
    ("sand-to-wafer", "making-chips", "Sand to wafer", "How plain sand becomes a shiny silicon wafer, in 8 stops."),
    ("india-sand-to-chips", "making-chips", "India to chips", "Where India finds the sand, and how chips get printed."),
    ("how-chips-get-printed", "making-chips", "Printing a chip", "Inside the machine that prints chips with light."),
    ("what-is-chip-ip", "chip-ip", "What is chip IP?", "Most chips are built from ready-made blocks."),
    ("idea-to-tape-out", "designing-chips", "From idea to the factory", "The chip-design subway, stop by stop."),
    ("checking-a-chip", "designing-chips", "Checking a chip", "Why so much of chip design is checking."),
    ("chip-business-map", "who-makes-what", "The chip business map", "Follow a chip down the river, link by link."),
]

LABEL = {slug: label for slug, label, _ in TOPICS}
OVERVIEW = ("/knowledge/", "Knowledge overview", "Every topic and every part, on one page.")
HERO = '<header class="band hero">'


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


def neighbours(i: int):
    prev = PATH[i - 1] if i > 0 else None
    nxt = PATH[i + 1] if i + 1 < len(PATH) else None
    return prev, nxt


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


def crumbs(i: int) -> str:
    _, topic, _, _ = PATH[i]
    part = 1 + [s for s, t, _, _ in PATH if t == topic].index(PATH[i][0])
    return ('<nav aria-label="Breadcrumb" class="crumbs mono"><ol role="list">'
            '<li><a href="/">Home</a></li><li><a href="/knowledge/">Knowledge</a></li>'
            f'<li><a href="{url(topic)}">{html.escape(LABEL[topic])}</a></li>'
            f'<li aria-current="page">Part {part}</li></ol></nav>\n'
            f'<p class="eyebrow">{html.escape(LABEL[topic])} · Part {i + 1} of {len(PATH)} in Knowledge</p>')


def legacy(page: str) -> bool:
    """Parts 1 to 3 keep their former look until they move into the site's shell (next pull request)."""
    return "/nirmaan.css" not in page


def legacy_top(topic: str) -> str:
    items = ['<li><a class="ktabs__link" href="/knowledge/">Overview</a></li>']
    for slug, label, _ in TOPICS:
        cur = ' aria-current="true"' if slug == topic else ""
        items.append(f'<li><a class="ktabs__link" href="{url(slug)}"{cur}>{label}</a></li>')
    return ('<a class="skip" href="#main">Skip to the story</a>\n'
            '<nav class="ktabs" aria-label="Knowledge topics"><ul class="ktabs__list" role="list">'
            + "".join(items) + "</ul></nav>")


def explainer_pager(i: int, old: bool = False) -> str:
    slug, topic, _, _ = PATH[i]
    cls = "pager" if old else "kpager"
    prev, nxt = neighbours(i)
    links = []
    if prev:
        label = "Previous" if prev[1] == topic else f"Previous topic: {LABEL[prev[1]]}"
        links.append(pager_link("prev", url(prev[0]), label, prev[2], prev[3], cls))
    else:
        links.append(pager_link("prev", *OVERVIEW[:1], "Back to the start", OVERVIEW[1], OVERVIEW[2], cls))
    if nxt:
        label = "Next" if nxt[1] == topic else f"Next topic: {LABEL[nxt[1]]}"
        links.append(pager_link("next", url(nxt[0]), label, nxt[2], nxt[3], cls))
    else:
        links.append(pager_link("next", OVERVIEW[0], "You read every part", "All topics", OVERVIEW[2], cls))
    wrap, grid = ("pager__wrap", "pager__links") if old else ("wrap", "kpager")
    return (f'<nav class="pager" aria-label="Previous and next part">\n<div class="{wrap}">\n'
            f'<p class="pager__where">Part {i + 1} of {len(PATH)} in Knowledge · {html.escape(LABEL[topic])}</p>\n'
            f'<div class="{grid}">\n' + "\n".join(links) + "\n</div>\n</div>\n</nav>")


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
            found.append((sid, html.unescape(re.sub(r"<[^>]+>", "", h2.group(1))).strip()))
    return found


def jump_list(page: str) -> str | None:
    found = stops(page)
    start, end = hero_span(page)
    header = page[start:end]
    if not found or all(f'href="#{sid}"' in header for sid, _ in found):
        return None  # the hero already links to every stop (part 1's belt)
    items = "".join(f'<li><a href="#{sid}">{html.escape(name, quote=False)}</a></li>' for sid, name in found)
    inner = f'<details><summary>Jump to a stop ({len(found)})</summary><ol>{items}</ol></details>'
    if legacy(page):
        return f'<nav class="jump" aria-label="Stops on this page">{inner}</nav>'
    return f'<nav class="jump" aria-label="Stops on this page"><div class="wrap">{inner}</div></nav>'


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


def write_explainer(i: int, shell: tuple[str, str]) -> tuple[Path, str]:
    slug, topic, _, _ = PATH[i]
    path = KNOWLEDGE / slug / "index.html"
    page = path.read_text(encoding="utf-8")
    page = drop_once(page, slug)
    _, nxt = neighbours(i)
    pre = url(nxt[0]) if nxt else OVERVIEW[0]
    page = put(page, "head", f'<link rel="prefetch" href="{pre}" />', "</head>", before=True)
    body = re.search(r"<body[^>]*>", page).group(0)
    old = legacy(page)
    if old:
        page = put(page, "top", legacy_top(topic), body, before=False)
    else:
        page = put(page, "top", shell[0] + "\n\n" + shell_tabs(url(topic), "true"), body, before=False)
        page = put(page, "crumbs", crumbs(i), HERO + '\n<div class="wrap">', before=False)
    jl = jump_list(page)
    if jl and "<!-- knav:jump -->" in page:
        page = put(page, "jump", jl, "", before=False)
    elif jl:
        end = hero_span(page)[1]
        page = page[:end] + "\n" + block("jump", jl) + page[end:]
    page = put(page, "pager", explainer_pager(i, old), re.search(r'<section[^>]*\bid="sources"', page).group(0),
               before=True)
    page = fold_sources(page)
    if not old:
        page = put(page, "foot", shell[1], "</main>", before=False)
    return path, page


def shell_pager(prev, nxt) -> str:
    links = []
    if prev:
        links.append(pager_link("prev", *prev, "kpager"))
    if nxt:
        links.append(pager_link("next", *nxt, "kpager"))
    return ('<nav class="kpager" aria-label="Previous and next topic">\n'
            + "\n".join(links) + "\n</nav>")


def shell_tabs(current: str, state: str = "page") -> str:
    """The topic tab row; `state` is "page" on the overview and hubs, "true" on a topic's explainers."""
    items = [("/knowledge/", "Overview")] + [(url(s), label) for s, label, _ in TOPICS]
    cur = f' aria-current="{state}"'
    lis = "\n".join(f'      <li><a class="ktabs__link" href="{h}"{cur if h == current else ""}>{label}</a></li>'
                    for h, label in items)
    return ('<nav class="ktabs" aria-label="Knowledge topics">\n  <div class="wrap">\n'
            f'    <ul class="ktabs__list" role="list">\n{lis}\n    </ul>\n  </div>\n</nav>')


def write_shell() -> list[tuple[Path, str]]:
    hubs = [(url(s), "Topic", label, tag) for s, label, tag in TOPICS]
    first = PATH[0]
    seq = [("/knowledge/", None)] + [(h[0], h) for h in hubs]
    out = []
    for k, (href, me) in enumerate(seq):
        path = SITE / href.strip("/") / "index.html"
        page = path.read_text(encoding="utf-8")
        if k == 0:
            prev = None
            nxt = (hubs[0][0], "Start with the first topic", hubs[0][2], hubs[0][3])
        else:
            p = seq[k - 1]
            prev = ((OVERVIEW[0], "Previous", OVERVIEW[1], OVERVIEW[2]) if p[1] is None
                    else (p[0], "Previous topic", p[1][2], p[1][3]))
            if k + 1 < len(seq):
                n = seq[k + 1][1]
                nxt = (n[0], "Next topic", n[2], n[3])
            else:
                nxt = (url(first[0]), "Read it all from the start", f"Part 1: {first[2]}", first[3])
        page = re.sub(r'    <p class="section__text knowledge-after"><a class="link-arrow" href="/knowledge/">All topics'
                      r' <span aria-hidden="true">→</span></a></p>\n', "", page)
        # The tab row sits right under the site header, as on the explainers.
        page = re.sub(r'<nav class="ktabs" aria-label="Knowledge topics">.*?</nav>\n*', "", page, count=1, flags=re.S)
        at = page.index('<main id="main"')
        page = page[:at] + shell_tabs(href) + "\n\n" + page[at:]
        anchor = re.search(r"    </ul>\n(?:    <p class=\"section__text knowledge-after\">[^\n]*\n)?", page[page.index('<ul class="product-grid"'):])
        cut = page.index('<ul class="product-grid"') + anchor.end()
        if "<!-- knav:pager -->" in page:
            page = put(page, "pager", shell_pager(prev, nxt), "", before=True)
        else:
            page = page[:cut] + block("pager", shell_pager(prev, nxt)) + "\n" + page[cut:]
        out.append((path, page))
    return out


def pages() -> list[tuple[Path, str]]:
    shell = site_shell()
    return [write_explainer(i, shell) for i in range(len(PATH))] + write_shell()


def main_check() -> list[Path]:
    """The pages that differ from what this script would write (empty when in step)."""
    return [path for path, page in pages() if path.read_text(encoding="utf-8") != page]


def main() -> int:
    if "--check" in sys.argv[1:]:
        stale = main_check()
        for path in stale:
            print(f"differs: {path.relative_to(SITE.parent)}")
        return 1 if stale else 0
    for path, page in pages():
        if path.read_text(encoding="utf-8") != page:
            path.write_text(page, encoding="utf-8")
            print(f"wrote: {path.relative_to(SITE.parent)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
