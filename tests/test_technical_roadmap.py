"""Public planning fixtures exercise the real planner without saving projects or calling models."""
import runpy
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
HELPER = ROOT / "docs/technical-roadmap/ready.py"


def test_roadmap_native_preview_and_requirements():
    from nirmaan import regmap, vplan

    helper = runpy.run_path(str(HELPER))
    tasks = helper["load"]("tasks.json")["tasks"]
    helper["check_examples"](tasks)
    helper["enrich"](tasks, True)
    assert [t["id"] for t in helper["validate"](tasks, set())] == ["G0.1"]
    ready = helper["validate"](tasks, {"G0.1", "G0.2", "G1.1", "G1.2"})
    assert {t["id"] for t in ready} == {"S0.1", "F1.1", "C0.1"}
    assert "preview" not in tasks[0]
    assert next(t for t in tasks if t["id"] == "F1.1")["preview"]["workflows"] == ("block-verification",)
    root = HELPER.parent
    plan = vplan.parse((root / "starter.vplan.json").read_text(encoding="utf-8"))
    assert len(plan.requirements) == len(plan.items) == 9
    assert not regmap.validate(regmap.load_map(root / "demo.regmap.json"))
    assert helper["load"]("reference-designs/mcu.json") == helper["load"]("picorv32.json")


def test_roadmap_children_and_invalid_dependencies():
    helper = runpy.run_path(str(HELPER))
    validate = helper["validate"]
    children = helper["load"]("orchestration/p0-slices.json")["tasks"]
    assert len(children) == 12
    assert [t["id"] for t in validate(children, set())] == ["P0.1.01"]
    with pytest.raises(ValueError):
        validate(children, {"P0.1.12"})
    with pytest.raises(ValueError):
        validate(children[1:], set())
    with pytest.raises(ValueError):
        validate([dict(children[0], needs=["P0.1.12"]), *children[1:]], set())


def test_evidence_command_allows_repeated_arguments():
    # An argv such as iverilog -I rtl -I tb is ordered and may repeat flags.
    command = runpy.run_path(str(HELPER))["load"]("contracts/evidence.schema.json")["properties"]["command"]
    assert command["type"] == "array" and command["minItems"] == 1
    assert not command.get("uniqueItems", False)
