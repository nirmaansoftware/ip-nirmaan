"""The Knowledge practice paths work even when scripts are blocked."""
import re
from pathlib import Path

import pytest

import kit_dom

ROOT = Path(__file__).resolve().parents[1] / "site" / "knowledge"


def test_practice_paths_have_worked_examples_and_published_steps() -> None:
    page = (ROOT / "index.html").read_text(encoding="utf-8")
    study = page.split('class="study-grid">')[1].split('</section>')[0]
    paths = re.findall(r"<article>.*?</article>", study, re.S)
    assert len(paths) == 6
    assert "Simplified for learning" in paths[4]
    targets = set()
    for path in paths:
        heading = re.search(r'<h3 id="([\w-]+)">.*?\?</h3>', path)
        assert heading and f'aria-labelledby="try-{heading[1]} {heading[1]}"' in path
        citation = re.search(r'href="/knowledge/([\w-]+)/#sources"', path)
        assert citation
        assert 'id="sources"' in (ROOT / citation[1] / "index.html").read_text(encoding="utf-8")
        assert "<summary>See the reasoning</summary>" in path
        links = re.findall(r'href="/knowledge/([\w-]+)/"', path)
        assert len(set(links)) == 3
        for slug in links:
            assert f'href="/knowledge/{slug}/"' in page.split("<!-- knav:route -->")[1]
            assert (ROOT / slug / "index.html").is_file()
        targets.update(links)
    assert len(targets) == 18


def test_practice_questions_have_one_answer_and_specific_feedback() -> None:
    page = (ROOT / "index.html").read_text(encoding="utf-8")
    prompts = re.findall(r'<fieldset class="study-question">(.*?)</fieldset>', page, re.S)
    assert len(prompts) == 9
    for prompt in prompts:
        assert "<legend>" in prompt
        assert prompt.count("<button hidden") == prompt.count("<button")
        assert prompt.count("data-correct") == 1
        hints = re.findall(r'data-hint="([^"]+)"', prompt)
        assert len(set(hints)) == prompt.count("<button") >= 2
        assert 'role="status"' in prompt


def test_worked_tables_match_the_questions() -> None:
    page = (ROOT / "index.html").read_text(encoding="utf-8")
    tables = {}
    for title, body in re.findall(r"<caption>([^<]+)</caption>.*?<tbody>(.*?)</tbody>", page, re.S):
        tables[title] = [re.findall(r"<t[hd][^>]*>([^<]+)</t[hd]>", row)
                         for row in re.findall(r"<tr>(.*?)</tr>", body)]
    assert tables["Lamp outputs"] == [
        [str(a), str(b), str(a | b), str(a ^ b)] for a in range(2) for b in range(2)
    ]
    assert tables["AXI handshake"] == [
        [str(i), str(valid), str(ready), "Transfer" if valid and ready else "Wait"]
        for i, (valid, ready) in enumerate([(0, 1), (1, 0), (1, 1)], start=1)
    ]
    assert tables["Hits per combination"] == [["Read", "2", "1"], ["Write", "1", "0"]]
    answers = re.findall(r'<button [^>]*data-correct[^>]*>([^<]+)</button>', page)
    assert answers == ["A design", "Both", "OR only", "81%", "1", "Wait", "Wait", "Transfer", "Long write"]


def test_practice_loads_its_script() -> None:
    page = (ROOT / "index.html").read_text(encoding="utf-8")
    assert '<script src="/knowledge/study.js" defer></script>' in page
    assert (ROOT / "study.js").is_file()


@pytest.mark.skipif(not kit_dom.NODE, reason="requires Node")
def test_practice_reveals_choices_and_handles_a_retry(tmp_path: Path) -> None:
    page = (ROOT / "index.html").read_text(encoding="utf-8")
    study = page.split('class="study-grid">')[1].split("</section>")[0]
    loaded, wrong, retry = kit_dom.run(study, [ROOT / "study.js"], [
        ("button", 1), ("button", 0)
    ], tmp_path)
    choices = loaded.find(lambda n: n.tag == "button")
    assert choices and all(not n.has("hidden") for n in choices)
    for state, prefix, selected in [(wrong, "Try again.", 1), (retry, "Correct.", 0)]:
        buttons = state.find(lambda n: n.tag == "button")
        assert [b for b in buttons if b.attrs.get("aria-pressed") == "true"] == [buttons[selected]]
        feedback = state.find(lambda n: n.attrs.get("role") == "status")
        assert feedback[0].words() == f"{prefix} {buttons[selected].attrs['data-hint']}"
        assert all(not n.words() for n in feedback[1:])


def test_every_practice_answer_has_a_lesson_claim() -> None:
    records = ROOT.parents[1] / "docs" / "knowledge-factcheck"
    evidence = (records / "home" / "study.md").read_text(encoding="utf-8")
    page = (ROOT / "index.html").read_text(encoding="utf-8")
    answers = re.findall(r'<button [^>]*data-correct[^>]*>([^<]+)</button>', page)
    for number, answer in enumerate(answers, 1):
        row = next(line for line in evidence.splitlines() if f"Check yourself Q{number}: {answer} |" in line)
        refs = re.findall(r"([\w-]+)#(\d+)", row)
        assert refs
        for slug, claim in refs:
            assert f'href="/knowledge/{slug}/#sources"' in page
            assert f"| {claim} |" in (records / f"{slug}.md").read_text(encoding="utf-8")
