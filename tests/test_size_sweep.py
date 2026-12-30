"""Milestone 93: every size of a parameterized block, as ``sizes.check`` (docs/SIZE_SWEEP.md).

A sizes file that cannot be judged is refused before anything runs. The real runs skip when an executable is absent,
unless CI names it in NIRMAAN_REQUIRE_EDA.
"""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from laws import needs
from nirmaan_helpers import agent
from test_nirmaan_eda import BRIDGE, holder

from nirmaan.integrations.eda import RunRecord
from nirmaan.integrations.size_sweep import MAX_SIZES, PLAN, _parse, read_sizes
from nirmaan.models import ToolStatus
from nirmaan.orchestrator import Orchestrator
from nirmaan.runtime import ToolBroker

CHAIN = """module chain #(parameter integer N = 2) (input wire clk, input wire rst_n, output wire q);
  generate
    if (N < 2) begin : g_bad
      chain_ERROR_N_must_be_at_least_2 bad ();
    end else begin : g_ok
      reg [N-1:0] r;
      always @(posedge clk or negedge rst_n)
        if (!rst_n) r <= {N{1'b0}};
        else r <= {r[N-2:0], 1'b1};
      assign q = r[N-1];
    end
  endgenerate
endmodule
"""
GOOD = {"accept": [{"N": 2}, {"N": 3}, {"N": 8}], "refuse": [{"N": 1}, {"N": 0}, {"N": -1}]}


def _run(engine, tmp_path: Path, rtl: str, sizes: object):
    (tmp_path / "chain.v").write_text(rtl, encoding="utf-8")
    (tmp_path / "sizes.json").write_text(json.dumps(sizes), encoding="utf-8")
    params = {"sizes": str(tmp_path / "sizes.json"), "sources": str(tmp_path / "chain.v"), "top": "chain",
              "workdir": str(tmp_path / "run")}
    return ToolBroker(engine).invoke(agent(holder(engine, "sizes.check")), "sizes.check", params)[0]


@pytest.fixture()
def bridge(nirmaan_org, fixed_clock):
    return Orchestrator(nirmaan_org, clock=fixed_clock).plan(BRIDGE)


@pytest.mark.parametrize(("sizes", "why"), [
    ([], "expected"), ({"accept": [], "refuse": [{"N": 1}]}, "at least one size"),
    ({"accept": [{"N": 2}], "refuse": [{"M": 1}]}, "a misspelling would pass"),
    ({"accept": [{"N": 2}], "refuse": [{"N": 2}]}, "both accepted and refused"),
    ({"accept": [{"N": True}]}, "integer value"), ({"accept": [{"N": "2"}]}, "integer value"),
    ({"accept": [{"N; shell x": 2}]}, "integer value"), ({"accept": [{}]}, "each size is an object"),
    ({"accept": 3}, "each size is an object"), ({"accept": [{"N": 2}], "note": ""}, "no other key"),
    ({"accept": [{"N": n} for n in range(MAX_SIZES + 1)]}, "at most"),
])
def test_a_sizes_file_that_cannot_be_judged_is_refused(sizes, why, tmp_path):
    path = tmp_path / "s.json"
    path.write_text(json.dumps(sizes), encoding="utf-8")
    assert why in read_sizes(path)[2]


def test_a_run_that_stopped_early_is_no_pass(tmp_path):
    plan = [{"size": "N=1", "check": "refusal"}, {"size": "N=0", "check": "refusal"}]
    (tmp_path / PLAN).write_text(json.dumps(plan), encoding="utf-8")
    assert not _parse(RunRecord("", (0,), tmp_path)).passed
    assert not _parse(RunRecord("", (), tmp_path / "no-plan")).passed
    assert _parse(RunRecord("", (0, 0), tmp_path)).metrics["refused"] == 2


def test_every_rtl_gate_set_checks_the_listed_sizes(nirmaan_org):
    assert nirmaan_org.tools["sizes.check"].status is ToolStatus.AVAILABLE
    for workflow in nirmaan_org.workflows.values():
        for stage in workflow.stages:
            tools = {t for e in stage.evidence if e.before_review for t in e.tools}
            if {"lint.run", "simulator.run", "synth.run", "formal.run"} <= tools:
                assert "sizes.check" in tools, (workflow.id, stage.id)


@needs("yosys", "verilator")
def test_a_block_that_is_right_at_every_size_passes(bridge, tmp_path):
    run = _run(bridge, tmp_path, CHAIN, GOOD)
    assert run.succeeded, run.summary
    assert "N=8: 8 flip-flops" in run.summary and "3 refused" in run.summary


@needs("yosys", "verilator")
@pytest.mark.parametrize(("old", "new", "why"), [
    ("N < 2", "N < 1", "N=1 must be refused"),  # the guard is off by one
    ("else r <= {r[N-2:0], 1'b1};", "else r <= {r[N-2:0], 1'b1} + {7'b0, r[0]};", "N=2 does not lint"),
    ("always @(posedge clk or negedge rst_n)", "always @*", "N=2"),
])
def test_a_block_wrong_at_one_size_fails(old, new, why, bridge, tmp_path):
    assert old in CHAIN
    run = _run(bridge, tmp_path, CHAIN.replace(old, new), GOOD)
    assert not run.succeeded and why in run.summary, run.summary


@needs("yosys", "verilator")
def test_a_default_that_works_does_not_hide_a_size_that_does_not(bridge, tmp_path):
    fixed = CHAIN.replace("assign q = r[N-1];", "assign q = r[1];")  # right at the default, N=2, only
    for name in ("a", "b"):
        (tmp_path / name).mkdir()
    assert _run(bridge, tmp_path / "a", fixed, {"accept": [{"N": 2}]}).succeeded
    assert not _run(bridge, tmp_path / "b", fixed, GOOD).succeeded
