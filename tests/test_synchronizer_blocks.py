"""A synchronizer is a small block, and a person can hand a task the customer's document. No model is called."""

from __future__ import annotations

import pytest
from typer.testing import CliRunner

from nirmaan.cli import app
from nirmaan.orchestrator import Orchestrator
from nirmaan.runtime import assemble
from nirmaan.work import ProjectStore


@pytest.mark.parametrize("request_text", ["Create a reset synchronizer.", "Design a two-flop synchronizer.",
                                          "Create a pulse synchronizer between two clock domains.",
                                          "Create an asynchronous FIFO."])
def test_a_crossing_cell_plans_block_design_with_the_crossing_skill(request_text, nirmaan_org, fixed_clock):
    engine = Orchestrator(nirmaan_org, clock=fixed_clock).plan(request_text)
    assert engine.state.project.analysis.intent == "block_design"
    [rtl] = [t for t in engine.state.tasks.values() if t.stage == "rtl-implementation"]
    assert "cdc_design" in rtl.skills and rtl.reviewer and rtl.reviewer != rtl.owner
    for seat in (rtl.owner, rtl.reviewer):
        packet = assemble(engine, rtl.id, role=seat)
        assert packet.domain.declines is None and "cdc_design" in {s.id for s in packet.domain.skills}


def test_a_controller_with_a_synchronizer_is_still_new_ip(nirmaan_org, fixed_clock):
    engine = Orchestrator(nirmaan_org, clock=fixed_clock).plan("Design a controller with a synchronizer.")
    assert engine.state.project.analysis.intent == "new_ip"


@pytest.mark.parametrize("request_text, intent", [
    ("Design a memory wrapper with one write port and one read port.", "block_design"),
    ("Create a clock gate with a test enable.", "block_design"),
    ("Design a controller with a memory wrapper and a clock gate.", "new_ip")])
def test_a_memory_wrapper_and_a_clock_gate_are_small_blocks(nirmaan_org, fixed_clock, request_text, intent):
    assert Orchestrator(nirmaan_org, clock=fixed_clock).plan(request_text).state.project.analysis.intent == intent


@pytest.mark.parametrize("request_text, intent", [
    ("Design an APB decoder that connects one APB master to N targets with a timeout.", "block_design"),
    ("Design an APB clock crossing.", "block_design"),
    ("Design a controller with an APB decoder.", "new_ip")])
def test_a_bus_decoder_and_a_bus_clock_crossing_are_small_blocks(nirmaan_org, fixed_clock, request_text, intent):
    assert Orchestrator(nirmaan_org, clock=fixed_clock).plan(request_text).state.project.analysis.intent == intent


@pytest.mark.parametrize("request_text, intent", [
    ("Design an AXI4-Lite to APB bridge with a timeout.", "block_design"),
    ("Design an AXI4-Lite interconnect.", "block_design"),
    ("Design an AXI4 to AXI4-Lite bridge.", "block_design"),
    ("Design an AXI bridge.", "new_ip"),
    ("Design a controller with an AXI4-Lite interconnect.", "new_ip")])
def test_the_axi4_lite_bridges_and_interconnect_are_small_blocks(nirmaan_org, fixed_clock, request_text, intent):
    assert Orchestrator(nirmaan_org, clock=fixed_clock).plan(request_text).state.project.analysis.intent == intent


def _cli(*args: str):
    return CliRunner().invoke(app, list(args))


@pytest.mark.parametrize("command", ["run", "drive"])
def test_a_document_reaches_the_tasks_seat(command, tmp_path):
    root, doc = str(tmp_path / "p"), tmp_path / "cell.md"
    doc.write_text("# Cell\n- [req:X-1] The output is registered.\n")
    assert _cli("plan", "Create a reset synchronizer.", "--root", root).exit_code == 0
    [saved] = (tmp_path / "p" / "projects").glob("prj-*.json")
    _cli(command, saved.stem, "requirements", "--document", f"requirements={doc}", "--root", root)
    engine_state = ProjectStore(tmp_path / "p").load(saved.stem)
    kept = [m.value for m in engine_state.memory if m.key == "document.requirements"]
    assert len(kept) == 1 and kept[0].startswith("sha256:") and kept[0].endswith("cell.md")
    refused = _cli(command, saved.stem, "requirements", "--document", "requirements=no-such.md", "--root", root)
    assert refused.exit_code != 0


def test_drive_needs_a_task_for_a_document(tmp_path):
    root = str(tmp_path / "p")
    _cli("plan", "Create a reset synchronizer.", "--root", root)
    [saved] = (tmp_path / "p" / "projects").glob("prj-*.json")
    assert _cli("drive", saved.stem, "--document", "a=b", "--root", root).exit_code != 0
