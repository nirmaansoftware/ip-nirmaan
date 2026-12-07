"""The knowledge kit: shared lesson scripts in site/knowledge/kit/ (council record
council/records/2026-12-07-knowledge-courses.md, C9 to C12).

* Every kit file has its own byte ceiling (3,000 per file, applied to core.js and kit.css
  too), the kit stays
  within 30,000 bytes and one page loads at most 12,000 of them.
* The path is versioned and served with an immutable cache rule (site/vercel.json).
* Kit scripts call no network, storage, clock or random API, carry no lesson text, and only
  move between states the page already holds.
* kit.css animates only under html.motion, only transform and opacity, never forever.
* kit.css gives knowledge_draw.py drawings (.kd) and tables (.kd-table) base styles on the site's
  colour tokens at zero specificity, so a component's own CSS always wins inside its player.
* Predict mode (data-kit-predict, data-kit-answer) on a stepper, wave or fsm player: core.js hides
  the answers once the player is set up, through a class it sets, and the player shows them at the
  first step; the HTML hides nothing, so with scripts off the picture is complete.
* The markup a lesson writes for a stepper or a quiz is checked here against small HTML
  fixtures (not deployed): the stepper contract, and the quiz's scripts-off fallback.

Not expressible here, and not measured yet: that the readout is announced, that focus stays
on a button at either end, and that nothing animates under reduced motion. No page uses the
kit yet; the first lesson that does records these browser checks in its fact-check file.
"""

from __future__ import annotations

import json
import re
from html.parser import HTMLParser
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
SITE = ROOT / "site"
KNOWLEDGE = SITE / "knowledge"
KIT = KNOWLEDGE / "kit"
VERSION = "v1"
CURRENT = KIT / VERSION

# One ceiling per file. A new kit file needs its own line here. A component that needs styles
# of its own keeps them in <name>.css, so a page loads only the styles of the components it uses.
CEILINGS = {"core.js": 3_000, "stepper.js": 3_000, "quiz.js": 3_000, "kit.css": 3_000,
            "gates.js": 3_000, "gates.css": 3_000, "bits.js": 3_000, "bits.css": 3_000,
            "wave.js": 3_000, "wave.css": 3_000, "fsm.js": 3_000, "fsm.css": 3_000}
KIT_TOTAL = 30_000
PAGE_KIT = 12_000
KIT_JS = sorted(n for n in CEILINGS if n.endswith(".js"))

# Banned in knowledge JS. Matched anywhere in the file, comments included.
BANNED_JS = {
    "fetch": r"\bfetch\b",
    "XMLHttpRequest": r"\bXMLHttpRequest\b",
    "WebSocket": r"\bWebSocket\b",
    "sendBeacon": r"\bsendBeacon\b",
    "localStorage": r"\blocalStorage\b",
    "sessionStorage": r"\bsessionStorage\b",
    "indexedDB": r"\bindexedDB\b",
    "document.cookie": r"\bcookie\b",
    "Math.random": r"\bMath\s*\.\s*random\b",
    "crypto.getRandomValues": r"\bgetRandomValues\b",
    "Date": r"\bDate\b",
    "eval": r"\beval\b",
    "new Function": r"\bFunction\s*\(",
    "setInterval": r"\bsetInterval\b",
    "dynamic import": r"\bimport\s*\(",
    # The kit writes text only, never markup.
    "innerHTML": r"\b(?:inner|outer)HTML\b|\binsertAdjacentHTML\b|\bdocument\.write\b",
}


def _read(path: Path) -> str:
    return path.read_text(encoding="utf-8")


# ---- Files, budgets, version, cache ----------------------------------------------------


def test_kit_holds_only_versioned_folders() -> None:
    assert CURRENT.is_dir()
    for child in KIT.iterdir():
        assert child.is_dir() and re.fullmatch(r"v\d+", child.name), child.name
    assert sorted(p.name for p in CURRENT.iterdir()) == sorted(CEILINGS)


@pytest.mark.parametrize("name", sorted(CEILINGS))
def test_kit_file_stays_within_its_ceiling(name: str) -> None:
    size = (CURRENT / name).stat().st_size
    assert size <= CEILINGS[name], (name, size)


def test_kit_stays_within_its_total() -> None:
    total = sum(p.stat().st_size for p in KIT.rglob("*") if p.suffix in {".js", ".css"})
    assert total <= KIT_TOTAL, total


KIT_REF = re.compile(r'(?:src|href)="/knowledge/kit/(v\d+)/([^"]+)"')


def _kit_load(page: str) -> list[tuple[str, str]]:
    return KIT_REF.findall(page)


def test_a_lesson_with_stepper_and_quiz_loads_within_the_page_kit_budget() -> None:
    load = sum((CURRENT / n).stat().st_size for n in ("core.js", "stepper.js", "quiz.js", "kit.css"))
    assert load <= PAGE_KIT, load


@pytest.mark.parametrize("path", sorted(p.relative_to(SITE).as_posix() for p in KNOWLEDGE.rglob("*.html")))
def test_pages_name_the_current_kit_and_stay_within_the_page_kit_budget(path: str) -> None:
    page = _read(SITE / path)
    refs = _kit_load(page)
    if not refs:
        return
    assert {v for v, _ in refs} == {VERSION}, (path, refs)
    names = [n for _, n in refs]
    assert all((CURRENT / n).is_file() for n in names), (path, names)
    assert "kit.css" in names and names.count("core.js") == 1, (path, names)
    scripts = [n for n in names if n.endswith(".js")]
    assert scripts[0] == "core.js", (path, scripts)
    assert sum((CURRENT / n).stat().st_size for n in set(names)) <= PAGE_KIT, path
    for tag in re.findall(r'<script[^>]*src="/knowledge/kit/[^"]+"[^>]*>', page):
        assert re.search(r"\sdefer\b", tag), (path, tag)


def test_vercel_serves_the_kit_with_an_immutable_cache_rule() -> None:
    config = json.loads(_read(SITE / "vercel.json"))
    rules = [r for r in config["headers"] if r["source"] == "/knowledge/kit/(.*)"]
    assert len(rules) == 1
    cache = {h["key"].lower(): h["value"] for h in rules[0]["headers"]}["cache-control"]
    assert "immutable" in cache and "public" in cache
    assert int(re.search(r"max-age=(\d+)", cache).group(1)) >= 31_536_000


def _readme_kit_section() -> str:
    readme = _read(SITE / "README.md")
    start = readme.index("### Knowledge kit")
    end = readme.find("\n## ", start)
    return readme[start:end if end != -1 else None]


def test_every_kit_file_is_in_the_documented_component_list() -> None:
    section = _readme_kit_section()
    listed = re.findall(r"^\| `(v\d+)/([^`]+)` \|.*\| ([\d,]+) \|$", section, re.M)
    assert sorted(n for v, n, _ in listed if v == VERSION) == sorted(CEILINGS)
    for _, name, ceiling in listed:
        assert int(ceiling.replace(",", "")) == CEILINGS[name], name


def test_every_registered_component_is_documented() -> None:
    section = _readme_kit_section()
    for name in KIT_JS:
        for component in re.findall(r"""\bwire\(\s*['"]([\w-]+)['"]""", _read(CURRENT / name)):
            assert f'data-kit="{component}"' in section, (name, component)


# ---- Scripts ---------------------------------------------------------------------------


@pytest.mark.parametrize("name", KIT_JS)
def test_kit_script_uses_no_banned_api(name: str) -> None:
    js = _read(CURRENT / name)
    for label, pattern in BANNED_JS.items():
        assert not re.search(pattern, js), (name, label)


STRING = re.compile(r"""'(?:[^'\\\n]|\\.)*'|"(?:[^"\\\n]|\\.)*"|`(?:[^`\\]|\\.)*`""")


def _code(js: str) -> str:
    """The script without its comments (line comments only start a line here, as kit style)."""
    js = re.sub(r"/\*.*?\*/", " ", js, flags=re.S)
    return re.sub(r"^\s*//.*$", " ", js, flags=re.M)


@pytest.mark.parametrize("name", KIT_JS)
def test_kit_script_carries_no_lesson_text(name: str) -> None:
    # Words a learner reads come from the page; a string with two words in a row is prose.
    for literal in STRING.findall(_code(_read(CURRENT / name))):
        assert not re.search(r"[A-Za-z]{2,}\s+[A-Za-z]{2,}", literal), (name, literal)


@pytest.mark.parametrize("name", KIT_JS)
def test_kit_script_is_motion_gated_and_plays_once(name: str) -> None:
    code = _code(_read(CURRENT / name))
    # Only core.js observes the screen, and only behind its motion gate.
    if "IntersectionObserver" in code:
        assert name == "core.js"
        assert re.search(r"if \(!motion\(\)\) return;\s*const io = new IntersectionObserver", code)
        assert "io.disconnect()" in code
    assert "requestAnimationFrame" not in code
    assert not re.search(r"\.animate\(", code)
    assert not re.search(r"\.on[a-z]+\s*=", code)


def test_core_reads_the_motion_class_set_by_the_shared_bootstrap() -> None:
    core = _code(_read(CURRENT / "core.js"))
    assert "classList.contains('motion')" in core
    assert "beforeprint" in core and "details.deeper" in core


# ---- Styles ----------------------------------------------------------------------------

KIT_CSS = re.sub(r"/\*.*?\*/", " ", _read(CURRENT / "kit.css"), flags=re.S)
# Every kit stylesheet, kit.css first: the motion and colour rules hold for component stylesheets too.
KIT_STYLES = re.sub(r"/\*.*?\*/", " ", "\n".join(_read(CURRENT / n) for n in sorted(
    (n for n in CEILINGS if n.endswith(".css")), key=lambda n: n != "kit.css")), flags=re.S)
KEYFRAMES = re.compile(r"@keyframes\s+([\w-]+)\s*\{((?:[^{}]*\{[^{}]*\})*[^{}]*)\}")
INNER_RULE = re.compile(r"([^{};]+)\{([^{}]*)\}")
STEP = re.compile(r"^(from|to|[\d.%, ]+)$")
MOVING = {"transform", "opacity"}


def _declarations(body: str) -> list[tuple[str, str]]:
    return [(p.strip().lower(), v.strip()) for p, _, v in
            (d.partition(":") for d in body.split(";") if ":" in d)]


def test_kit_css_never_animates_forever() -> None:
    for name in CEILINGS:
        assert "infinite" not in _read(CURRENT / name), name


def test_kit_css_scopes_every_animation_and_transition_under_motion() -> None:
    found = 0
    for selector, body in INNER_RULE.findall(KIT_STYLES):
        selector = selector.strip()
        if STEP.match(selector):
            continue
        props = {p for p, _ in _declarations(body)}
        if props & {"animation", "animation-name", "transition", "transition-property"}:
            found += 1
            for part in selector.split(","):
                assert part.strip().startswith((".motion ", "html.motion ")), part
    assert found


def test_kit_css_moves_only_transform_and_opacity() -> None:
    names = dict(KEYFRAMES.findall(KIT_STYLES))
    assert names
    for name, body in names.items():
        for _, steps in INNER_RULE.findall(body):
            for prop, _ in _declarations(steps):
                assert prop in MOVING, (name, prop)
    for _, body in INNER_RULE.findall(KIT_STYLES):
        for prop, value in _declarations(body):
            if prop in {"transition", "transition-property"} and value != "none":
                for item in value.split(","):
                    assert item.split()[0] in MOVING, (prop, value)
            if prop in {"animation", "animation-name"} and value != "none":
                assert any(n in value.split() for n in names), value


def test_kit_css_turns_motion_off_under_reduced_motion() -> None:
    block = re.search(r"@media \(prefers-reduced-motion: reduce\)\s*\{(.*?\})\s*\}", KIT_CSS, re.S)
    assert block
    decls = dict(_declarations(INNER_RULE.search(block.group(1)).group(2)))
    assert decls.get("animation") == "none" and decls.get("transition") == "none"


@pytest.mark.parametrize("selector", ["[data-kit] button", ".kit-q label", ".kit-reveal > summary"])
def test_kit_targets_are_at_least_44_px(selector: str) -> None:
    rules = [b for s, b in INNER_RULE.findall(KIT_CSS) if s.strip() == selector]
    assert rules, selector
    decls = dict(_declarations(rules[0]))
    assert decls.get("min-height") in {"2.75rem", "44px"}, selector


def test_kit_css_uses_the_site_tokens_for_colour() -> None:
    for prop, value in (d for _, b in INNER_RULE.findall(KIT_STYLES) for d in _declarations(b)):
        if "color" in prop or prop in {"fill", "stroke"} or prop.startswith(("background", "border")):
            assert not re.search(r"#[0-9a-fA-F]{3,8}\b|\brgb|\bhsl|\b(?:black|white)\b", value), (prop, value)
        if prop in {"fill", "stroke"}:
            assert value in {"none", "currentColor"} or re.fullmatch(r"var\(--[\w-]+\)", value), (prop, value)


def test_drawings_get_base_styles_that_a_component_always_overrides() -> None:
    # knowledge_draw.py writes no colours, so a drawing or table outside a player needs these;
    # :where() keeps them at zero specificity, so any component or page rule wins.
    rules = {s.strip(): dict(_declarations(b)) for s, b in INNER_RULE.findall(KIT_CSS)}
    assert rules[":where(.kd)"] == {"fill": "none", "stroke": "currentColor", "stroke-width": "2"}
    assert rules[":where(.kd text, .kd-head, .kd-wh-head, .kd-dot)"] == {"fill": "currentColor", "stroke": "none"}
    assert "border-collapse" in rules[":where(.kd-table)"]
    drawing = [s for s in rules if re.search(r"\.kd\b|\.kd-", s)]
    assert len(drawing) >= 5
    for selector in drawing:
        assert selector.startswith(":where(") and selector.endswith(")") and selector.count(":where(") == 1, selector


# ---- Markup contract, on fixtures ------------------------------------------------------

VOID = {"input", "br", "img", "meta", "link", "hr", "source", "wbr", "area", "col", "embed", "track"}


class Node:
    def __init__(self, tag: str, attrs: dict[str, str | None], parent: Node | None) -> None:
        self.tag, self.attrs, self.parent = tag, attrs, parent
        self.children: list[Node] = []
        self.text = ""

    def walk(self):
        yield self
        for child in self.children:
            yield from child.walk()

    def find(self, test) -> list[Node]:
        return [n for n in self.walk() if n is not self and test(n)]

    def has(self, name: str) -> bool:
        return name in self.attrs

    def classes(self) -> set[str]:
        return set((self.attrs.get("class") or "").split())

    def words(self) -> str:
        return " ".join(n.text for n in self.walk()).strip()

    def inside(self, test) -> bool:
        node = self.parent
        while node:
            if test(node):
                return True
            node = node.parent
        return False


class _Tree(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.root = Node("#root", {}, None)
        self.at = self.root

    def handle_starttag(self, tag, attrs):
        node = Node(tag, dict(attrs), self.at)
        self.at.children.append(node)
        if tag not in VOID:
            self.at = node

    def handle_startendtag(self, tag, attrs):
        self.at.children.append(Node(tag, dict(attrs), self.at))

    def handle_endtag(self, tag):
        node = self.at
        while node.parent and node.tag != tag:
            node = node.parent
        if node.parent:
            self.at = node.parent

    def handle_data(self, data):
        self.at.text += data


def parse(html: str) -> Node:
    tree = _Tree()
    tree.feed(html)
    return tree.root


def _kit(node: Node, name: str) -> bool:
    return name in (node.attrs.get("data-kit") or "").split()


def _is_button(node: Node) -> bool:
    return node.tag == "button" and node.attrs.get("type") == "button"


def stepper_problems(html: str) -> list[str]:
    """What a page's stepper markup breaks; [] when it follows the contract."""
    problems = []
    doc = parse(html)
    roots = doc.find(lambda n: _kit(n, "stepper"))
    if not roots:
        return ["no data-kit=stepper"]
    for root in roots:
        lists = root.find(lambda n: n.has("data-kit-steps"))
        if len(lists) != 1 or lists[0].tag not in {"ol", "ul"}:
            problems.append("one ol or ul with data-kit-steps")
            continue
        steps = [c for c in lists[0].children if c.tag == "li"]
        if len(steps) < 2 or any(not s.words() for s in steps):
            problems.append("at least two steps, each with words")
        for attr in ("data-kit-back", "data-kit-next"):
            found = root.find(lambda n, a=attr: n.has(a))
            if len(found) != 1 or not _is_button(found[0]) or not found[0].words():
                problems.append(f"one native button with {attr} and a label")
            elif not found[0].inside(lambda n: "kit-ctl" in n.classes()):
                problems.append(f"{attr} sits inside .kit-ctl (hidden with scripts off)")
        out = root.find(lambda n: n.has("data-kit-readout"))
        if len(out) != 1 or out[0].attrs.get("aria-live") != "polite" or not out[0].words():
            problems.append("one data-kit-readout, aria-live=polite, with its first words")
        parts = root.find(lambda n: n.has("data-kit-at"))
        at = [p.attrs["data-kit-at"] for p in parts]
        if any(not (a or "").isdigit() or int(a) >= len(steps) for a in at):
            problems.append("every data-kit-at names a step")
        if {str(k) for k in range(len(steps))} - set(at):
            problems.append("every step has a part in the picture")
        for part in parts:
            if part.tag != "button" and not part.inside(lambda n: n.tag == "svg"):
                problems.append("a tappable part outside the picture is a native button")
            if part.tag == "button" and not _is_button(part):
                problems.append("a jump button has type=button")
        for svg in root.find(lambda n: n.tag == "svg" and n.attrs.get("role") == "img"):
            if not svg.attrs.get("aria-label") or not svg.children:
                problems.append("the picture has an aria-label and is drawn in the HTML")
        if any(k.startswith("on") for n in root.walk() for k in n.attrs):
            problems.append("no on* attributes")
        problems += answer_problems(root, doc)
    return problems + predict_problems(doc)


# The players that step through stored states and so can hold a "predict, then press Next" moment.
PLAYERS = ("stepper", "wave", "fsm")


def answer_problems(root: Node, doc: Node) -> list[str]:
    """A player in predict mode: what its answers break; [] when it is not in predict mode."""
    if not root.has("data-kit-predict"):
        return []
    problems = []
    ident = root.attrs.get("id")
    answers = root.find(lambda n: n.has("data-kit-answer"))
    answers += [n for n in doc.find(lambda n: bool(ident) and n.attrs.get("data-kit-answer") == ident)
                if n not in answers]
    if not answers:
        problems.append("data-kit-predict hides at least one data-kit-answer")
    if any(n.has(a) for ans in answers for n in ans.walk()
           for a in ("data-kit-next", "data-kit-back", "data-kit-readout")):
        problems.append("an answer never holds Next, Back or the readout")
    return problems


HIDING_STYLE = re.compile(r"display\s*:\s*none|visibility\s*:\s*hidden|opacity\s*:\s*0(?![.\d])")


def predict_problems(doc: Node) -> list[str]:
    """Predict mode on a whole page: every answer belongs to a player (stepper, wave or fsm) in
    predict mode, and the HTML hides nothing, so with scripts off the picture is complete."""
    problems = []

    def predicting(n: Node) -> bool:
        return any(_kit(n, k) for k in PLAYERS) and n.has("data-kit-predict")

    ids = {n.attrs.get("id") for n in doc.find(predicting)} - {None, ""}
    for ans in doc.find(lambda n: n.has("data-kit-answer")):
        named = ans.attrs.get("data-kit-answer")
        if named and named not in ids:
            problems.append("every data-kit-answer=<id> names a player with data-kit-predict")
        if not named and not ans.inside(predicting):
            problems.append("a bare data-kit-answer sits inside a player with data-kit-predict")
        for n in ans.walk():
            if n.has("hidden") or HIDING_STYLE.search(n.attrs.get("style") or ""):
                problems.append("the HTML hides no answer: the script hides it, so scripts off shows it")
    if any("kit-hidden" in n.classes() for n in doc.walk()):
        problems.append("kit-hidden is set only by the script, never in the HTML")
    return problems


def quiz_problems(html: str) -> list[str]:
    """What a page's Check yourself markup breaks; [] when it follows the contract."""
    problems = []
    roots = parse(html).find(lambda n: _kit(n, "quiz"))
    if not roots:
        return ["no data-kit=quiz"]
    names: list[str] = []
    for root in roots:
        questions = root.find(lambda n: n.tag == "fieldset")
        if not questions:
            problems.append("one fieldset per question")
        for fs in questions:
            legend = [c for c in fs.children if c.tag == "legend"]
            if len(legend) != 1 or not legend[0].words():
                problems.append("a legend holds the question")
            radios = fs.find(lambda n: n.tag == "input" and n.attrs.get("type") == "radio")
            group = {r.attrs.get("name") for r in radios}
            values = [r.attrs.get("value") for r in radios]
            if len(radios) < 2 or len(group) != 1 or None in group or None in values or len(set(values)) != len(values):
                problems.append("two or more radios, one name, distinct values")
            names.extend(group)
            if any(not r.inside(lambda n: n.tag == "label") for r in radios):
                problems.append("every radio sits in its label")
            check = fs.find(lambda n: n.has("data-kit-check"))
            if len(check) != 1 or not _is_button(check[0]) or not check[0].words():
                problems.append("one native Check button with a label")
            elif not check[0].inside(lambda n: "kit-ctl" in n.classes()):
                problems.append("the Check button sits inside .kit-ctl")
            out = fs.find(lambda n: n.has("data-kit-feedback"))
            if len(out) != 1 or out[0].attrs.get("aria-live") != "polite" or not out[0].attrs.get("data-kit-empty"):
                problems.append("one data-kit-feedback, aria-live=polite, with data-kit-empty words")
            elif not out[0].inside(lambda n: "kit-ctl" in n.classes()):
                problems.append("the feedback sits inside .kit-ctl")
            reveal = fs.find(lambda n: n.tag == "details" and "kit-reveal" in n.classes())
            if len(reveal) != 1 or not any(c.tag == "summary" and c.words() for c in reveal[0].children):
                problems.append("one details.kit-reveal with a summary (the scripts-off answer)")
                continue
            why = reveal[0].find(lambda n: n.has("data-kit-for"))
            if sorted(w.attrs["data-kit-for"] or "" for w in why) != sorted(v or "" for v in values):
                problems.append("one explanation per option, inside the reveal")
            if sum(w.has("data-kit-right") for w in why) != 1:
                problems.append("exactly one option is marked data-kit-right")
            if any(not w.words() for w in why):
                problems.append("every explanation has words")
    if len(names) != len(set(names)):
        problems.append("radio names are unique on the page")
    return problems


STEPPER = """
<div class="stepper" data-kit="stepper" data-kit-count="Stop {k} of {n}." data-kit-dim>
<svg role="img" aria-label="Three stations in a row: wafer, saw, package." viewBox="0 0 300 80">
<g data-kit-at="0"><rect x="10" y="10" width="80" height="60"/><text x="50" y="45">Wafer</text></g>
<g data-kit-at="1"><rect x="110" y="10" width="80" height="60"/><text x="150" y="45">Saw</text></g>
<g data-kit-at="2"><rect x="210" y="10" width="80" height="60"/><text x="250" y="45">Package</text></g>
</svg>
<ol data-kit-steps>
<li><b>Wafer:</b> many chips side by side.</li>
<li><b>Saw:</b> cut the wafer into single chips.</li>
<li><b>Package:</b> each chip gets a case and pins.</li>
</ol>
<div class="kit-ctl">
<div class="kit-btns" role="group" aria-label="Walk through the stops">
<button type="button" data-kit-back>Back</button>
<button type="button" class="go" data-kit-next>Next</button>
</div>
<p data-kit-readout aria-live="polite">Predict what the saw does, then press Next.</p>
</div>
</div>
"""

QUIZ = """
<section data-kit="quiz" aria-labelledby="check">
<h2 id="check">Check yourself</h2>
<fieldset class="kit-q">
<legend>An AND gate has inputs 1 and 0. What is its output?</legend>
<label><input type="radio" name="q1" value="a"> 1</label>
<label><input type="radio" name="q1" value="b"> 0</label>
<div class="kit-ctl"><button type="button" data-kit-check>Check</button>
<p data-kit-feedback aria-live="polite" data-kit-empty="Choose an answer, then press Check."></p></div>
<details class="kit-reveal"><summary>Show the answer</summary>
<ul>
<li data-kit-for="a">Not quite: AND gives 1 only when every input is 1.</li>
<li data-kit-for="b" data-kit-right>Yes: one input is 0, so AND gives 0.</li>
</ul>
</details>
</fieldset>
</section>
"""


PREDICT = STEPPER.replace(
    'data-kit="stepper" data-kit-count', 'id="saw" data-kit="stepper" data-kit-predict data-kit-count').replace(
    '<text x="150" y="45">Saw</text>', '<text x="150" y="45" data-kit-answer>Saw</text>') + (
    '<p data-kit-answer="saw">The saw cuts the wafer into single chips.</p>\n')


def test_the_stepper_fixture_follows_the_contract() -> None:
    assert stepper_problems(STEPPER) == []


def test_the_predict_fixture_follows_the_contract() -> None:
    assert PREDICT != STEPPER and PREDICT.count("data-kit-answer") == 2
    assert stepper_problems(PREDICT) == []


@pytest.mark.parametrize(("change", "problem"), [
    ((" data-kit-predict ", " "), "a bare data-kit-answer sits inside a player with data-kit-predict"),
    (('data-kit-answer="saw"', 'data-kit-answer="cut"'),
     "every data-kit-answer=<id> names a player with data-kit-predict"),
    (('id="saw" ', ''), "every data-kit-answer=<id> names a player with data-kit-predict"),
    (('<div class="kit-ctl">', '<div class="kit-ctl" data-kit-answer>'), "an answer never holds Next, Back or the readout"),
    (('<p data-kit-readout', '<p data-kit-answer data-kit-readout'), "an answer never holds Next, Back or the readout"),
    ((' data-kit-answer>Saw', ' data-kit-answer hidden>Saw'),
     "the HTML hides no answer: the script hides it, so scripts off shows it"),
    (('<p data-kit-answer="saw">', '<p data-kit-answer="saw" style="visibility: hidden">'),
     "the HTML hides no answer: the script hides it, so scripts off shows it"),
    (('<p data-kit-answer="saw">', '<p data-kit-answer="saw" class="kit-hidden">'),
     "kit-hidden is set only by the script, never in the HTML"),
])
def test_the_predict_contract_catches_a_broken_page(change: tuple[str, str], problem: str) -> None:
    broken = PREDICT.replace(*change)
    assert broken != PREDICT
    assert problem in stepper_problems(broken)


def test_a_predict_stepper_needs_an_answer() -> None:
    bare = PREDICT.replace(" data-kit-answer>Saw", ">Saw").replace('<p data-kit-answer="saw">', "<p>")
    assert "data-kit-predict hides at least one data-kit-answer" in stepper_problems(bare)


def test_only_a_stepper_wave_or_fsm_player_takes_predict_mode() -> None:
    gates = predict_problems(parse(PREDICT.replace('data-kit="stepper"', 'data-kit="gates"')))
    assert "a bare data-kit-answer sits inside a player with data-kit-predict" in gates
    assert "every data-kit-answer=<id> names a player with data-kit-predict" in gates
    for player in PLAYERS:
        assert predict_problems(parse(PREDICT.replace('data-kit="stepper"', f'data-kit="{player}"'))) == []


def test_predict_mode_hides_only_through_the_class_the_script_sets() -> None:
    # Scripts off: no rule hides an answer by its attribute, so the picture stays whole.
    for selector, _ in INNER_RULE.findall(KIT_CSS):
        assert "data-kit-answer" not in selector and "data-kit-predict" not in selector, selector
    rules = {s.strip(): dict(_declarations(b)) for s, b in INNER_RULE.findall(KIT_CSS)}
    assert rules[".kit-hidden"] == {"visibility": "visible"}  # the last one, inside @media print
    assert ".kit-hidden { visibility: hidden; }" in KIT_CSS
    # core.js hides and shows; a player asks it to hold its answers only once it is set up (its
    # last line, so a player that fails part way hides nothing) and shows them at every step.
    code = _code(_read(CURRENT / "core.js"))
    assert code.count("kit-hidden") == 2
    assert re.search(r"hasAttribute\('data-kit-predict'\) \?.*?\[data-kit-answer\].*?: \[\];\s*"
                     r"held\.forEach\(a => a\.classList\.add\('kit-hidden'\)\)", code, re.S)
    assert "return () => held.splice(0).forEach(a => a.classList.remove('kit-hidden'))" in code
    for name in (n for n in KIT_JS if n != "core.js"):
        player = _code(_read(CURRENT / name))
        if name[:-3] in PLAYERS:
            assert "kit-hidden" not in player, name
            assert player.rstrip().endswith("const reveal = NKit.hold(el);\n});"), name
            show = re.search(r"const show = i => \{(.*?)\n\};", player, re.S).group(1)
            assert "\nreveal();" in show, name
        else:
            assert "NKit.hold" not in player and "kit-hidden" not in player, name


@pytest.mark.parametrize("path", sorted(p.relative_to(SITE).as_posix() for p in KNOWLEDGE.rglob("*.html")))
def test_pages_hide_no_predict_answer_in_their_html(path: str) -> None:
    assert predict_problems(parse(_read(SITE / path))) == [], path


@pytest.mark.parametrize(("change", "problem"), [
    (('<g data-kit-at="2">', '<g data-kit-at="3">'), "every data-kit-at names a step"),
    (('<g data-kit-at="2">', '<g data-kit-at="1">'), "every step has a part in the picture"),
    (('<button type="button" data-kit-back>', '<button data-kit-back>'), "one native button with data-kit-back and a label"),
    (('<div class="kit-ctl">', '<div>'), "data-kit-next sits inside .kit-ctl (hidden with scripts off)"),
    (('aria-live="polite">Predict', '>Predict'), "one data-kit-readout, aria-live=polite, with its first words"),
    (("<li><b>Saw:</b> cut the wafer into single chips.</li>\n<li><b>Package:</b> each chip gets a case and pins.</li>", ""),
     "at least two steps, each with words"),
    (('<button type="button" class="go" data-kit-next>', '<button type="button" class="go" data-kit-next onclick="x()">'),
     "no on* attributes"),
])
def test_the_stepper_contract_catches_a_broken_page(change: tuple[str, str], problem: str) -> None:
    broken = STEPPER.replace(*change)
    assert broken != STEPPER
    assert problem in stepper_problems(broken)


def test_the_quiz_fixture_follows_the_contract_and_works_with_scripts_off() -> None:
    assert quiz_problems(QUIZ) == []
    # Scripts off: kit.css hides .kit-ctl and keeps .kit-reveal, so the reveal holds every answer.
    reveal = parse(QUIZ).find(lambda n: n.tag == "details" and "kit-reveal" in n.classes())[0]
    assert "Yes:" in reveal.words() and "Not quite:" in reveal.words()
    assert ".kit-ctl { display: none; }" in KIT_CSS and ".js .kit-ctl { display: block; }" in KIT_CSS
    assert "[data-kit-ready] .kit-reveal { display: none; }" in KIT_CSS


@pytest.mark.parametrize(("change", "problem"), [
    (('<li data-kit-for="a">', '<li>'), "one explanation per option, inside the reveal"),
    ((' data-kit-right>', '>'), "exactly one option is marked data-kit-right"),
    (('<li data-kit-for="a">', '<li data-kit-for="a" data-kit-right>'), "exactly one option is marked data-kit-right"),
    (('<details class="kit-reveal">', '<details>'), "one details.kit-reveal with a summary (the scripts-off answer)"),
    ((' data-kit-empty="Choose an answer, then press Check."', ''),
     "one data-kit-feedback, aria-live=polite, with data-kit-empty words"),
    (('name="q1" value="b"', 'name="q2" value="b"'), "two or more radios, one name, distinct values"),
    (('<legend>An AND gate has inputs 1 and 0. What is its output?</legend>', ''), "a legend holds the question"),
    (('<div class="kit-ctl"><button', '<div><button'), "the Check button sits inside .kit-ctl"),
    (('</button>\n<p data-kit-feedback', '</button></div>\n<p data-kit-feedback'), "the feedback sits inside .kit-ctl"),
])
def test_the_quiz_contract_catches_a_broken_page(change: tuple[str, str], problem: str) -> None:
    broken = QUIZ.replace(*change)
    assert broken != QUIZ
    assert problem in quiz_problems(broken)


def test_two_questions_may_not_share_a_radio_name() -> None:
    assert "radio names are unique on the page" in quiz_problems(QUIZ + QUIZ)


def test_the_stepper_still_holds_its_answers_until_the_first_step(tmp_path: Path) -> None:
    # Predict mode moved into core.js (NKit.hold); the stepper behaves as before, named answer included.
    import kit_dom  # a local import: kit_dom imports this module

    if kit_dom.NODE is None:
        pytest.skip("node is not installed")
    presses = [("[data-kit-next]", 0), ("[data-kit-back]", 0)]
    load, *steps = kit_dom.run(PREDICT, [CURRENT / "core.js", CURRENT / "stepper.js"], presses, tmp_path)
    hidden = [n for n in load.walk() if "kit-hidden" in n.classes()]
    assert [(n.tag, n.attrs.get("data-kit-answer")) for n in hidden] == [("text", None), ("p", "saw")]
    for snap in steps:
        assert not [n for n in snap.walk() if "kit-hidden" in n.classes()]
