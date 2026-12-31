"""The component catalog (M94, roadmap G0.1): an answer belongs to one exact configuration."""

import json
from pathlib import Path

import pytest

from nirmaan import catalog

CASES = Path(__file__).resolve().parents[1] / "docs/technical-roadmap/catalog-cases.json"


def _cases() -> dict:
    return json.loads(CASES.read_text(encoding="utf-8"))


def _load(tmp_path: Path, records: object) -> catalog.Catalog:
    path = tmp_path / "catalog.json"
    path.write_text(json.dumps({"version": 1, "synthetic": True, "records": records}), encoding="utf-8")
    return catalog.load(path)


def _key(record: dict, **overrides: object) -> catalog.Key:
    return catalog.Key.model_validate({k: record[k] for k in catalog.Key.model_fields} | overrides)


@pytest.mark.parametrize("reverse", [False, True], ids=["as-written", "reversed"])
@pytest.mark.parametrize("query", _cases()["queries"], ids=lambda q: json.dumps(q["overrides"]))
def test_every_roadmap_query_in_both_record_orders(tmp_path, query, reverse):
    records = _cases()["records"]
    key = _key(records[0], **query["overrides"])
    answer = _load(tmp_path, records[::-1] if reverse else records).lookup(key)
    assert answer.result == query["expected"]
    assert answer.key == key


def test_the_fixture_file_itself_loads():
    assert len(catalog.load(CASES).records) == 2


def test_evidence_for_64_words_is_not_evidence_for_128():
    record = _cases()["records"][0]
    known = catalog.load(CASES)
    assert known.lookup(_key(record)).fixture_id == "sample-A"
    answer = known.lookup(_key(record, parameters={"width": 32, "depth": 128}))
    assert (answer.result, answer.fixture_id) == ("unknown", None)
    assert "parameters" in answer.reason
    assert answer.key.parameters["depth"] == 128


def test_an_exclusion_gives_its_reason_and_no_fixture(tmp_path):
    record = _cases()["records"][0] | {"excluded_reason": "report withdrawn"}
    answer = _load(tmp_path, [record]).lookup(_key(record))
    assert (answer.result, answer.reason, answer.fixture_id) == ("excluded", "report withdrawn", None)


def test_the_order_of_parameters_does_not_matter():
    record = _cases()["records"][0]
    assert catalog.load(CASES).lookup(_key(record, parameters={"depth": 64, "width": 32})).result == "match"


@pytest.mark.parametrize("parameters", [{"width": 32}, {"width": 32, "depth": 64, "lanes": 4}])
def test_a_missing_or_extra_parameter_is_unknown(parameters):
    record = _cases()["records"][0]
    assert catalog.load(CASES).lookup(_key(record, parameters=parameters)).result == "unknown"


@pytest.mark.parametrize("change", [
    {"revision": None}, {"revision": ""}, {"parameters": None}, {"parameters": {"width": -1}}, {"parameters": {"width": True, "depth": 64}},
    {"parameters": {"width": 32.0, "depth": 64}}, {"parameters": {"width": "32", "depth": 64}},
    {"fixture_id": None}, {"note": "not a field"},
], ids=str)
def test_a_malformed_record_is_refused(tmp_path, change):
    record = {k: v for k, v in (_cases()["records"][0] | change).items() if v is not None}
    with pytest.raises(catalog.CatalogError):
        _load(tmp_path, [record])


def test_two_records_for_one_key_are_refused_whatever_they_say(tmp_path):
    record = _cases()["records"][0]
    swapped = record | {"parameters": {"depth": 64, "width": 32}, "fixture_id": "sample-B"}
    with pytest.raises(catalog.CatalogError, match="demo_ram"):
        _load(tmp_path, [record, swapped])


def test_a_key_written_twice_in_the_file_is_refused(tmp_path):
    path = tmp_path / "catalog.json"
    path.write_text(CASES.read_text(encoding="utf-8").replace('"depth": 64', '"depth": 128, "depth": 64'), encoding="utf-8")
    with pytest.raises(catalog.CatalogError, match="depth"):
        catalog.load(path)


@pytest.mark.parametrize("text", ["", "[]", "{", '{"version": 2, "synthetic": true, "records": []}'])
def test_a_file_that_is_not_a_catalog_is_refused(tmp_path, text):
    path = tmp_path / "catalog.json"
    path.write_text(text, encoding="utf-8")
    with pytest.raises(catalog.CatalogError):
        catalog.load(path)
