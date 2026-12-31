"""The Knowledge practice paths work even when scripts are blocked."""
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1] / "site" / "knowledge"


def test_practice_paths_have_worked_examples_and_published_steps() -> None:
    page = (ROOT / "index.html").read_text(encoding="utf-8")
    paths = re.findall(r'<details class="study-path".*?</article>', page, re.S)
    assert len(paths) == 6
    targets = set()
    for path in paths:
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
