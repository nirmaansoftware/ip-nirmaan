"""Regression checks for the public product and engineering evidence paths."""
from pathlib import Path
import re

SITE = Path(__file__).resolve().parents[1] / "site"


def test_product_paths_and_canonical_metadata():
    home = (SITE / "index.html").read_text()
    sitemap = (SITE / "sitemap.xml").read_text()
    for slug in ("veritriage", "evidence"):
        url = f"/{slug}/"
        page = (SITE / slug / "index.html").read_text()
        assert f'href="{url}"' in home
        assert f'<loc>https://ip.nirmaan.online{url}</loc>' in sitemap
        assert f'rel="canonical" href="https://ip.nirmaan.online{url}"' in page
        assert len(re.findall(r"<h1\b", page)) == 1
        assert 'name="robots" content="noindex"' not in page


def test_home_keeps_shared_hero_and_partner_path():
    home = (SITE / "index.html").read_text()
    assert '<script src="/hero.js" defer></script>' in home
    assert 'class="hero" data-hero' in home
    assert 'data-hero-canvas' in home and 'data-hero-slot' in home
    assert 'hero__mark-fallback' in home
    headline = re.search(r"<h1[^>]*>(.*?)</h1>", home, re.S).group(1)
    assert " ".join(re.sub(r"<[^>]+>", "", headline).split()) == "Chip IP, built as software."
    assert ".hero__title" not in (SITE / "styles.css").read_text()
    assert 'href="#partners"' in home.split('id="plan"', 1)[0]
    assert 'data-scene="build"' not in home
    assert 'data-reveal' not in home
    assert "We have no design partners yet." in home


def test_route_filter_is_progressively_enhanced():
    page = (SITE / "knowledge/index.html").read_text()
    assert 'href="/knowledge/a-z/"' in page.split('<!-- knav:tracks -->')[0]
    assert 'data-route-filter hidden' in page
    assert 'id="route-level"' in page
    assert 'data-lesson-level="E"' in page
    assert 'src="/knowledge/route-filter.js"' in page
    assert (SITE / "knowledge/route-filter.js").is_file()


def test_evidence_distinguishes_fixture_from_customer_delivery():
    page = (SITE / "evidence/index.html").read_text()
    assert "scripted" in page
    assert "not a customer delivery" in page
    assert "not an autonomous design benchmark" in page
    triage = (SITE / "veritriage/index.html").read_text()
    assert "axi.no-response-after-accept" in triage
    assert "not a customer regression" in triage


def test_sample_result_is_reproducible(monkeypatch):
    import json
    from veritriage.pipeline import analyze

    root = SITE.parent
    fixture = root / "tests/fixtures/axi_timeout.log"
    assert (SITE / "veritriage/axi-timeout.log.txt").read_bytes() == fixture.read_bytes()
    result = json.loads((SITE / "veritriage/axi-timeout-result.json").read_text())
    # Evidence IDs include the supplied path, so use the recorded relative path.
    monkeypatch.chdir(root)
    run = analyze(Path(result["input"]))
    classification = run.report.classification
    knowledge = run.report.knowledge
    projection = knowledge.state_projection
    pattern = knowledge.patterns[0]
    assert result["classification"] == classification.category.value
    assert result["rule_confidence"] == classification.confidence
    assert result["evidence"] == [
        {"line": e.line_number, "snippet": e.snippet, "node_id": e.node_id}
        for e in classification.evidence
    ]
    assert result["graph"] == {"nodes": run.graph.stats().node_count, "edges": run.graph.stats().edge_count}
    assert result["top_pattern"] == pattern.pattern_id
    assert result["pattern_score"] == pattern.score
    assert result["reached_states"] == [s.state for s in projection.states if s.reached]
    assert result["stopped_at"] == projection.stopped_at
    assert result["suggested_signals"] == pattern.suggested_signals


def test_downloads_are_exact_reference_fixtures():
    for name in ("sync_fifo.v", "sync_fifo_tb.v"):
        assert (SITE / "evidence" / (name + ".txt")).read_bytes() == (
            SITE.parent / "tests/fixtures/rtl/sync_fifo" / name
        ).read_bytes()
