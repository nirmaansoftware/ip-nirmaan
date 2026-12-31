"""Reconciling a catalog with what is wanted (M94, roadmap G0.2): nothing missing goes unnamed."""

import hashlib
import json
from pathlib import Path

import pytest

from nirmaan import catalog

REPORT = b"sync_demo: 8 of 8 properties proven\n"


def _key(**overrides: object) -> catalog.Key:
    base = {"component": "sync_demo", "revision": "r1", "parameters": {"width": 8, "depth": 4},
            "target": "sim", "claim": "proof"}
    return catalog.Key.model_validate(base | overrides)


def _record(**overrides: object) -> dict:
    evidence = {"report": "proof.log", "sha256": hashlib.sha256(REPORT).hexdigest(), "tool": "sby",
                "version": "0.50", "command": ["sby", "-f", "demo.sby"], "result": "pass"}
    return _key().model_dump() | {"evidence": evidence} | overrides


def _load(folder: Path, *records: dict) -> catalog.Catalog:
    (folder / "proof.log").write_bytes(REPORT)
    path = folder / "catalog.json"
    path.write_text(json.dumps({"version": 1, "synthetic": False, "records": records}), encoding="utf-8")
    return catalog.load(path)


def _one(folder: Path, known: catalog.Catalog, key: catalog.Key) -> catalog.Answer:
    (answer,) = catalog.reconcile([key], known, folder).answers
    return answer


def test_a_record_whose_report_is_there_matches_and_carries_its_result(tmp_path):
    answer = _one(tmp_path, _load(tmp_path, _record()), _key())
    assert (answer.result, answer.evidence.result, answer.reason) == ("match", "pass", None)


def test_a_failed_check_is_a_match_that_says_fail(tmp_path):
    record = _record()
    record["evidence"]["result"] = "fail"
    assert _one(tmp_path, _load(tmp_path, record), _key()).evidence.result == "fail"


def test_a_removed_report_is_unknown_with_a_reason(tmp_path):
    known = _load(tmp_path, _record())
    (tmp_path / "proof.log").unlink()
    answer = _one(tmp_path, known, _key())
    assert (answer.result, answer.evidence) == ("unknown", None)
    assert "proof.log" in answer.reason and "missing" in answer.reason


def test_a_changed_report_is_unknown_with_a_reason(tmp_path):
    known = _load(tmp_path, _record())
    (tmp_path / "proof.log").write_bytes(REPORT + b" ")
    answer = _one(tmp_path, known, _key())
    assert answer.result == "unknown" and "changed" in answer.reason


@pytest.mark.parametrize("path", ["../proof.log", "/etc/hosts"])
def test_a_report_outside_the_folder_is_refused(tmp_path, path):
    record = _record()
    record["evidence"]["report"] = path
    with pytest.raises(catalog.CatalogError, match="report"):
        _load(tmp_path, record)


@pytest.mark.parametrize("change, word", [
    ({"component": "other"}, "component"), ({"revision": "r2"}, "revision"),
    ({"parameters": {"width": 8, "depth": 8}}, "parameters"), ({"target": "fpga"}, "target"), ({"claim": "timing"}, "claim"),
], ids=["component", "revision", "parameters", "target", "claim"])
def test_a_missing_configuration_names_what_has_no_record(tmp_path, change, word):
    answer = _one(tmp_path, _load(tmp_path, _record()), _key(**change))
    assert answer.result == "unknown" and word in answer.reason


def test_an_excluded_size_keeps_its_reason_without_needing_a_report(tmp_path):
    record = {k: v for k, v in _record().items() if k != "evidence"} | {"excluded_reason": "too big to prove"}
    answer = _one(tmp_path, _load(tmp_path, record), _key())
    assert (answer.result, answer.reason) == ("excluded", "too big to prove")


def test_records_nobody_asked_for_are_listed_as_extra(tmp_path):
    other = _record(component="sync_other")
    result = catalog.reconcile([_key()], _load(tmp_path, _record(), other), tmp_path)
    assert [k.component for k in result.extra] == ["sync_other"]


def test_the_order_of_the_records_does_not_change_the_result(tmp_path):
    records = [_record(), _record(component="sync_other"), _record(claim="timing")]
    wanted = [_key(claim="layout"), _key()]
    assert (catalog.reconcile(wanted, _load(tmp_path, *records), tmp_path)
            == catalog.reconcile(wanted, _load(tmp_path, *records[::-1]), tmp_path))


def test_a_real_catalog_does_not_take_a_fixture_as_evidence(tmp_path):
    record = {k: v for k, v in _record().items() if k != "evidence"} | {"fixture_id": "sample-A"}
    with pytest.raises(catalog.CatalogError, match="fixture"):
        _load(tmp_path, record)


def test_a_block_without_parameters_has_a_key_of_its_own(tmp_path):
    known = _load(tmp_path, _record(parameters={}))
    assert _one(tmp_path, known, _key(parameters={})).result == "match"
    assert _one(tmp_path, known, _key()).result == "unknown"


@pytest.mark.parametrize("depth, fine", [(0, True), (-1, False)])
def test_the_contract_and_the_reader_agree_on_parameters(depth, fine):
    contract = json.loads((Path(__file__).resolve().parents[1]
                           / "docs/technical-roadmap/contracts/component.schema.json").read_text(encoding="utf-8"))
    assert (depth >= contract["properties"]["parameters"]["additionalProperties"]["minimum"]) is fine
    try:
        _key(parameters={"depth": depth})
    except ValueError:
        assert not fine
    else:
        assert fine
