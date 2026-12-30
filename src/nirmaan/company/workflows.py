"""The workflow registry: IP Nirmaan's reusable engineering processes.

Each workflow names capabilities, never teams or people; the router decides
who. Conditions select stages from requirement features, variants fan a stage
out per feature, and decision stages branch (root-cause classification picks
the RTL, testbench, infrastructure, or specification path, and the untaken
paths are cancelled, visibly, when the decision is recorded).
"""

from __future__ import annotations

from nirmaan.models import (
    Bound,
    Condition,
    Criticality,
    EvidenceKind,
    EvidenceRequirement,
    FileInput,
    Level,
    Limits,
    OnFailure,
    Refinement,
    ReviewRequirement,
    StageTemplate,
    Variant,
    WorkflowTemplate,
)

L, M, H, C = Criticality.LOW, Criticality.MEDIUM, Criticality.HIGH, Criticality.CRITICAL
K = EvidenceKind


def rv(capability: str, level: Level = Level.SENIOR) -> ReviewRequirement:
    return ReviewRequirement(capability=capability, min_level=level)


def when(*any_of: str, all_of: tuple[str, ...] = (), none_of: tuple[str, ...] = ()) -> Condition:
    return Condition(any_of=any_of, all_of=all_of, none_of=none_of)


def produced(*kinds: str) -> Condition:
    """A run-time clause (M48): applies only when the task produced an artifact of one of these kinds."""
    return Condition(on="produced", any_of=kinds)


def built_on(*kinds: str) -> Condition:
    """A run-time clause (M48): applies only when the task builds on an upstream artifact of one of these kinds."""
    return Condition(on="upstream", any_of=kinds)


def at_most(metric: str, value: float) -> Bound:
    return Bound(metric=metric, op="max", value=value)


def at_least(metric: str, value: float) -> Bound:
    return Bound(metric=metric, op="min", value=value)


def var(key: str, title: str, *skills: str, cond: Condition | None = None) -> Variant:
    return Variant(key=key, title=title, when=cond or Condition(), skills=skills)


REVIEWED = EvidenceRequirement(description="Independent review recorded", accepts=(K.REVIEW_RECORD,))


def ran(description: str, *tools: str, **kw) -> EvidenceRequirement:
    """A run of one of these tools, or a named human attesting to a run made elsewhere."""
    return EvidenceRequirement(description=description, accepts=(K.TOOL_RUN, K.HUMAN_ATTESTATION), tools=tools,
                               **kw)


def dv_ran(description: str, *tools: str) -> EvidenceRequirement:
    """Verification evidence: a named tool run, a VeriTriage session, or a human attestation."""
    return EvidenceRequirement(
        description=description, accepts=(K.TOOL_RUN, K.VERITRIAGE_SESSION, K.HUMAN_ATTESTATION),
        tools=(*tools, "veritriage.investigate"),
    )


def checked(description: str, tool: str, *files: FileInput, **kw) -> EvidenceRequirement:
    """A real run of ``tool`` over the task's own produced files, met before the work goes to review."""
    return EvidenceRequirement(description=description, accepts=(K.TOOL_RUN,), tools=(tool,), files=files,
                               before_review=True, **kw)


def documented(description: str) -> EvidenceRequirement:
    return EvidenceRequirement(description=description, accepts=(K.DOCUMENT, K.REVIEW_RECORD))


def st(id: str, title: str, phase: str, capability: str, **kw) -> StageTemplate:
    return StageTemplate(id=id, title=title, phase=phase, capability=capability, **kw)


#: M27: a proof counts only if every cover in it is reached under its assumptions (docs/GATES_EVERYWHERE.md).
NOT_VACUOUS = checked("The proof is not vacuous: every cover is reached", "formal.cover",
                      FileInput(param="sby", kinds=("formal_spec",)),
                      FileInput(param="sources", kinds=("rtl_source",)),
                      when=(produced("formal_spec"),))

#: M93: a parameterized block is checked at every size its seat lists, not only its default (docs/SIZE_SWEEP.md).
EVERY_SIZE = checked("Every listed size builds, and every size that must be refused is", "sizes.check",
                     FileInput(param="sizes", kinds=("parameter_sizes",)),
                     FileInput(param="sources", kinds=("rtl_source",)),
                     FileInput(param="top", kinds=("rtl_source",), entry=True),
                     when=(produced("parameter_sizes"),))

#: M27: the checks produced RTL passes before review on the new-ip, feature-addition, and rtl-change RTL
#: stages, the same ones block-design's RTL stage carries: real lint and simulation, synthesis with no
#: latches, and, when the seat writes a proof setup, a proof that passes and is not vacuous. M29: also on
#: every other stage that produces RTL (docs/GATES_REST.md); the cover run also covers each assertion's
#: antecedent.
RTL_GATES = (
    checked("Lint-clean under the RTL lint rules", "lint.run",
            FileInput(param="sources", kinds=("rtl_source",))),
    checked("Self-checking simulation passes", "simulator.run",
            FileInput(param="sources", kinds=("rtl_source", "testbench")),
            FileInput(param="top", kinds=("testbench",), entry=True)),
    checked("Synthesizes with Yosys, with no latches", "synth.run",
            FileInput(param="sources", kinds=("rtl_source",)),
            FileInput(param="top", kinds=("rtl_source",), entry=True),
            bounds=(at_most("latches", 0),)),
    checked("Formal properties are proven", "formal.run",
            FileInput(param="sby", kinds=("formal_spec",)),
            FileInput(param="sources", kinds=("rtl_source",)),
            when=(produced("formal_spec"),),
            bounds=(at_least("proven", 1),)),  # M53: a proof, not a bounded check (docs/GATE_INTEGRITY.md)
    NOT_VACUOUS,
    EVERY_SIZE,
)


#: M38: the plan a `dv-plan` seat writes on `new-ip` and `feature-addition` covers exactly the requirements
#: the approved requirements spec tags, checked before review and recorded on approval
#: (docs/VERIFICATION_PLAN_MORE.md).
PLAN_CHECKED = checked("The plan covers every requirement of the approved requirements spec", "vplan.check",
                       FileInput(param="plan", kinds=("verification_plan",)),
                       FileInput(param="spec", kinds=("requirements_spec",), upstream=True))

#: M37: on the RTL branch, re-analysis is a real STA run over the approved fixed RTL (synthesized to the PDK's
#: Liberty, then timed under the task's SDC), before review; no attestation meets it (docs/STA_AND_ANTECEDENTS.md).
RETIMED = checked("Timing met on the fixed RTL: synthesized to the target library, then timed under the task's SDC",
                  "sta.run", FileInput(param="sources", kinds=("rtl_source",), upstream=True),
                  when=(built_on("rtl_source"),))

#: M41: the approved register map, when the plan has one (docs/REGISTER_MAP_ADOPTION.md). Optional: filled from
#: the approved upstream map when there is one, left out when there is none, and never dodged when there is.
APPROVED_MAP = FileInput(param="map", kinds=("register_map",), upstream=True, optional=True)

#: M29 and M34: the bounds a physical run counts only if checked against (M48: bounds, not parameters; a bound
#: fails it). One constant per set, shared by `physical-implementation` and the layout stages of `block-design`
#: (M44), so the two cannot drift.
ROUTED_LIMITS = (at_most("drc_violations", 0), at_most("unconnected_supply_pins", 0))
PV_LIMITS = (at_most("drc_violations", 0), at_most("lvs_mismatches", 0), at_least("fill_shapes", 1))
SIGNOFF_LIMITS = (at_most("unannotated_nets", 0), at_least("timing_corners", 3))


def approved(param: str, *kinds: str) -> FileInput:
    """A tool parameter filled from the approved upstream artifacts of these kinds."""
    return FileInput(param=param, kinds=kinds, upstream=True)


_PROTOCOL_VARIANTS = (
    var("axi", "AXI interface", "axi", cond=when("axi")),
    var("ace", "ACE interface", "ace", cond=when("ace")),
    var("chi", "CHI interface", "chi", cond=when("chi")),
    var("apb", "APB interface", "apb", cond=when("apb")),
    var("ahb", "AHB interface", "ahb", cond=when("ahb")),
    var("pcie", "PCIe interface", "pcie", cond=when("pcie")),
    var("noc", "NoC network interface", "noc_protocol", cond=when("noc")),
)

# --- 1. New IP development --------------------------------------------------------

NEW_IP = WorkflowTemplate(
    id="new-ip",
    name="New IP development",
    description="Requirement to signed-off, packaged IP: the full lifecycle.",
    intents=("new_ip",),
    stages=(
        st("requirements", "Requirements specification", "Requirements", "req.analyze",
           criticality=H, review=rv("req.review"), gate="gate.requirements",
           outputs=("requirements_spec",), evidence=(REVIEWED,)),
        st("interface-spec", "Interface specification", "Architecture", "arch.interface",
           depends_on=("requirements",), variants=_PROTOCOL_VARIANTS, criticality=H,
           review=rv("arch.review"), outputs=("interface_spec",), evidence=(REVIEWED,)),
        st("noc-integration", "NoC integration architecture", "Architecture", "arch.interconnect",
           depends_on=("requirements",), when=when("noc"), skills=("noc_architecture",), criticality=H,
           review=rv("arch.review"), outputs=("interconnect_architecture",), evidence=(REVIEWED,)),
        st("qos-architecture", "QoS architecture", "Architecture", "arch.interconnect",
           depends_on=("requirements",), when=when("qos"), skills=("qos_architecture",), criticality=H,
           review=rv("arch.review"), outputs=("qos_architecture",), evidence=(REVIEWED,)),
        st("power-architecture", "Power architecture", "Architecture", "arch.power",
           depends_on=("requirements",), when=when("low_power"), criticality=H,
           review=rv("arch.review"), outputs=("power_architecture",), evidence=(REVIEWED,)),
        st("security-architecture", "Security architecture and threat model", "Architecture", "arch.security",
           depends_on=("requirements",), when=when("security"), criticality=H,
           review=rv("security.review"), outputs=("security_architecture",), evidence=(REVIEWED,)),
        st("ip-architecture", "IP architecture", "Architecture", "arch.ip",
           depends_on=("interface-spec", "noc-integration", "qos-architecture", "power-architecture",
                       "security-architecture"),
           criticality=H, review=rv("arch.review", Level.STAFF), outputs=("ip_architecture_spec",),
           evidence=(REVIEWED,)),
        st("microarchitecture", "Microarchitecture", "Architecture", "arch.microarchitecture",
           depends_on=("ip-architecture",), criticality=C, review=rv("arch.review", Level.STAFF),
           gate="gate.architecture", outputs=("microarchitecture_spec",), evidence=(REVIEWED,)),
        st("rtl-implementation", "RTL implementation", "RTL", "rtl.implement",
           depends_on=("microarchitecture",), criticality=H, review=rv("rtl.review"),
           variants=(
               var("axi", "AXI slave interface", "axi", cond=when("axi")),
               var("chi", "CHI interface", "chi", cond=when("chi")),
               var("pcie", "PCIe interface", "pcie", cond=when("pcie")),
               var("noc", "NoC network interface", "interconnect_design", "noc_protocol", cond=when("noc")),
               var("arbitration", "Arbitration", "arbitration", cond=when("arbitration", "qos", "multi_port")),
               var("buffers", "Buffers and flow control", "buffering_flow_control", cond=when("multi_port", "noc")),
               var("control", "Control and CSRs", "control_logic_design"),
           ),
           outputs=("rtl_source", "testbench"), evidence=(REVIEWED, *RTL_GATES)),
        st("cdc-design", "CDC-safe crossings", "RTL", "rtl.cdc_design",
           depends_on=("microarchitecture",), when=when("cdc"), criticality=H, review=rv("rtl.review"),
           outputs=("rtl_source", "testbench"), evidence=(REVIEWED, *RTL_GATES)),  # M29
        st("power-intent", "Power intent (UPF)", "RTL", "rtl.power_intent",
           depends_on=("microarchitecture",), when=when("low_power"), criticality=H,
           review=rv("rtl.review"), outputs=("power_intent",), evidence=(REVIEWED,)),
        st("rtl-lint", "Lint and coding standards", "RTL", "rtl.lint",
           depends_on=("rtl-implementation", "cdc-design", "power-intent"), criticality=M,
           outputs=("lint_report",), evidence=(ran("Lint run with waivers dispositioned", "lint.run"),)),
        st("rtl-quality", "RTL quality and synthesis awareness", "RTL", "rtl.quality",
           depends_on=("rtl-lint",), skills=("coding_standards",), criticality=H, review=rv("rtl.review", Level.TECH_LEAD),
           gate="gate.rtl", outputs=("quality_report",), evidence=(REVIEWED,)),
        st("dv-plan", "Verification plan", "Verification", "dv.plan",
           depends_on=("requirements", "microarchitecture"), criticality=H, review=rv("dv.review"),
           outputs=("verification_plan",), evidence=(REVIEWED, PLAN_CHECKED)),  # M38: a checked plan
        st("dv-environment", "UVM environment", "Verification", "dv.testbench",
           depends_on=("dv-plan",), skills=("uvm",), criticality=H, review=rv("dv.review"),
           outputs=("testbench",), evidence=(REVIEWED, dv_ran("Environment smoke test runs", "simulator.run", "test.run"))),
        st("vip", "Verification IP integration", "Verification", "dv.vip",
           depends_on=("dv-plan",), when=when("axi", "chi", "pcie"),
           variants=(
               var("axi", "AXI VIP", "axi", cond=when("axi")),
               var("chi", "CHI VIP", "chi", cond=when("chi")),
               var("pcie", "PCIe VIP", "pcie", cond=when("pcie")),
           ),
           criticality=M, review=rv("dv.review"), outputs=("vip_configuration",), evidence=(REVIEWED,)),
        st("directed-tests", "Directed tests", "Verification", "dv.directed_tests",
           depends_on=("dv-environment", "vip", "rtl-implementation"), criticality=M, review=rv("dv.review"),
           outputs=("tests",), evidence=(REVIEWED, dv_ran("Directed tests executed", "test.run"))),
        st("random-tests", "Constrained-random tests", "Verification", "dv.random_tests",
           depends_on=("dv-environment", "vip", "rtl-implementation"), criticality=M, review=rv("dv.review"),
           outputs=("tests",), evidence=(REVIEWED, dv_ran("Random tests executed", "test.run", "regression.run"))),
        st("assertions", "Assertions", "Verification", "dv.assertions",
           depends_on=("dv-plan", "microarchitecture"), criticality=H, review=rv("dv.review"),
           variants=(
               var("axi", "AXI protocol assertions", "axi", "sva", cond=when("axi")),
               var("noc", "NoC protocol assertions", "noc_protocol", "sva", cond=when("noc")),
               var("intent", "Design-intent assertions", "sva"),
           ),
           outputs=("assertions",), evidence=(REVIEWED,)),
        st("coverage", "Coverage closure", "Verification", "dv.coverage",
           depends_on=("directed-tests", "random-tests", "assertions"), skills=("functional_coverage",), criticality=H, review=rv("dv.review"),
           outputs=("coverage_report",), evidence=(REVIEWED, dv_ran("Merged coverage report", "coverage.read"))),
        st("regression", "Regression", "Verification", "dv.regression",
           depends_on=("directed-tests", "random-tests", "assertions"), criticality=H, review=rv("dv.review"),
           outputs=("regression_report",),
           evidence=(dv_ran("Regression results, failures triaged through VeriTriage", "regression.run"),)),
        st("formal", "Formal property verification", "Formal", "formal.prove",
           depends_on=("assertions", "rtl-implementation"), skills=("formal_verification",), criticality=H, review=rv("formal.review"),
           outputs=("formal_report",), evidence=(REVIEWED, ran("Proof results with vacuity and bounds", "formal.run"))),
        st("cdc-verification", "CDC / RDC verification", "CDC/RDC", "cdc.verify",
           depends_on=("rtl-lint",), when=when("cdc"), criticality=H, review=rv("cdc.review"),
           outputs=("cdc_report",), evidence=(REVIEWED, ran("CDC/RDC analysis with waivers reviewed", "cdc.run"))),
        st("security-verification", "Security verification", "Verification", "secver.verify",
           depends_on=("rtl-implementation", "security-architecture"), when=when("security"), criticality=H,
           review=rv("security.review"), outputs=("security_verification_report",), evidence=(REVIEWED,)),
        st("timing-constraints", "Timing constraints", "Implementation", "sta.constraints",
           depends_on=("microarchitecture",), criticality=M, review=rv("sta.review"),
           outputs=("constraints",), evidence=(REVIEWED,)),
        st("synthesis", "Synthesis", "Implementation", "synth.run",
           depends_on=("rtl-quality", "timing-constraints"), criticality=M,
           outputs=("netlist", "synthesis_report"), evidence=(ran("Synthesis QoR report", "synth.run"),)),
        st("sta", "Static timing analysis", "Implementation", "sta.analyze",
           depends_on=("synthesis",), criticality=H, review=rv("sta.review"), gate="gate.implementation",
           outputs=("timing_report",), evidence=(REVIEWED, ran("Timing report across corners", "sta.run"))),
        st("power-analysis", "Power analysis", "Implementation", "power.analyze",
           depends_on=("synthesis",), when=when("low_power"), criticality=M,
           outputs=("power_report",), evidence=(ran("Power report with stated activity", "power.run"),)),
        st("dft", "DFT insertion", "Implementation", "dft.insert",
           depends_on=("rtl-quality",), when=when("dft"), criticality=M, review=rv("dft.review"),
           outputs=("dft_netlist",), evidence=(REVIEWED,)),
        st("documentation", "IP documentation", "Documentation", "doc.write",
           depends_on=("microarchitecture", "rtl-quality"), criticality=M, review=rv("doc.review"),
           variants=(
               var("integration", "Integration guide", "user_documentation"),
               var("user", "User manual", "user_documentation"),
           ),
           outputs=("document",), evidence=(REVIEWED,)),
        st("register-docs", "Register reference", "Documentation", "doc.registers",
           depends_on=("rtl-quality",), when=when("registers"), criticality=M, review=rv("doc.review"),
           outputs=("register_doc",), evidence=(REVIEWED,)),
        st("driver", "Reference driver", "Software", "sw.driver",
           depends_on=("rtl-quality",), when=when("registers", "firmware"), criticality=M,
           review=rv("sw.review"), outputs=("driver",), evidence=(REVIEWED,)),
        st("verification-signoff", "Verification closure", "Signoff", "dv.closure",
           depends_on=("coverage", "regression", "formal", "cdc-verification", "security-verification"),
           skills=("verification_signoff",), criticality=C, review=rv("dv.review", Level.STAFF), gate="gate.verification",
           outputs=("verification_closure_report",),
           evidence=(REVIEWED, dv_ran("Coverage, regression, and formal evidence", "coverage.read", "regression.run", "formal.run"))),
        st("integration", "IP integration and packaging", "Integration", "rtl.integrate",
           depends_on=("rtl-quality", "documentation", "register-docs"), criticality=M,
           review=rv("rtl.review"), outputs=("ip_package",), evidence=(REVIEWED,)),
        st("traceability", "Traceability audit", "Signoff", "quality.traceability",
           depends_on=("verification-signoff", "sta", "integration"), criticality=H,
           review=rv("quality.design_review"),
           outputs=("traceability_matrix",), evidence=(documented("Requirement-to-evidence matrix"),)),
        st("release", "Release", "Signoff", "release.manage",
           depends_on=("traceability", "driver", "power-analysis", "dft"), criticality=C,
           review=rv("req.review"), gate="gate.release", outputs=("release_record",),
           evidence=(REVIEWED,)),
    ),
)

# --- 2. Feature addition to an existing design --------------------------------------

FEATURE_ADDITION = WorkflowTemplate(
    id="feature-addition",
    name="Feature addition",
    description="Add a feature to an existing design without regressing it.",
    intents=("feature_addition",),
    stages=(
        st("requirements-delta", "Feature requirements", "Requirements", "req.analyze", criticality=H,
           review=rv("req.review"), outputs=("requirements_spec",), evidence=(REVIEWED,)),
        st("impact", "Change impact analysis", "Architecture", "rtl.impact", depends_on=("requirements-delta",),
           criticality=H, review=rv("arch.review"), outputs=("impact_analysis",), evidence=(REVIEWED,)),
        st("qos-architecture", "QoS architecture", "Architecture", "arch.interconnect",
           depends_on=("impact",), when=when("qos"), skills=("qos_architecture",), criticality=H,
           review=rv("arch.review"), outputs=("qos_architecture",), evidence=(REVIEWED,)),
        st("performance-model", "Performance model", "Architecture", "arch.performance",
           depends_on=("impact",), when=when("qos", "performance"), criticality=M,
           review=rv("arch.review"), outputs=("performance_model",), evidence=(REVIEWED,)),
        st("microarchitecture", "Microarchitecture update", "Architecture", "arch.microarchitecture",
           depends_on=("impact", "qos-architecture", "performance-model"), criticality=C,
           review=rv("arch.review", Level.STAFF), gate="gate.architecture",
           outputs=("microarchitecture_spec",), evidence=(REVIEWED,)),
        st("rtl-change", "RTL change", "RTL", "rtl.implement", depends_on=("microarchitecture",), criticality=H,
           review=rv("rtl.review"),
           variants=(
               var("arbitration", "Arbitration", "arbitration", cond=when("arbitration", "qos")),
               var("noc", "Router datapath and flow control", "interconnect_design", cond=when("noc")),
               var("control", "Control and CSRs", "control_logic_design"),
           ),
           outputs=("rtl_source", "testbench"), evidence=(REVIEWED, *RTL_GATES)),
        st("rtl-lint", "Lint", "RTL", "rtl.lint", depends_on=("rtl-change",),
           outputs=("lint_report",), evidence=(ran("Lint run", "lint.run"),)),
        st("dv-plan", "Verification plan update", "Verification", "dv.plan",
           depends_on=("requirements-delta", "microarchitecture"), criticality=H, review=rv("dv.review"),
           outputs=("verification_plan",), evidence=(REVIEWED, PLAN_CHECKED)),  # M38: a checked plan
        st("tests", "New feature tests", "Verification", "dv.random_tests", depends_on=("dv-plan", "rtl-change"),
           skills=("uvm",), criticality=M, review=rv("dv.review"), outputs=("tests",),
           evidence=(REVIEWED, dv_ran("Feature tests executed", "test.run", "regression.run"))),
        st("assertions", "Feature assertions", "Verification", "dv.assertions",
           depends_on=("dv-plan",), skills=("sva",), criticality=H, review=rv("dv.review"),
           outputs=("assertions",), evidence=(REVIEWED,)),
        st("formal", "Formal proof of fairness and liveness", "Formal", "formal.prove",
           depends_on=("assertions", "rtl-change"), when=when("arbitration", "qos"), criticality=H,
           review=rv("formal.review"), outputs=("formal_report",), evidence=(REVIEWED, ran("Proof results", "formal.run"))),
        st("regression", "Full regression (no regressions allowed)", "Verification", "dv.regression",
           depends_on=("tests", "rtl-lint"), criticality=H, review=rv("dv.review"), outputs=("regression_report",),
           evidence=(dv_ran("Regression results with failures triaged", "regression.run"),)),
        st("coverage", "Coverage closure", "Verification", "dv.coverage", depends_on=("regression", "assertions"),
           criticality=H, review=rv("dv.review"), gate="gate.verification", outputs=("coverage_report",),
           evidence=(REVIEWED, dv_ran("Merged coverage", "coverage.read"))),
        st("timing", "Timing impact check", "Implementation", "sta.analyze", depends_on=("rtl-lint",),
           criticality=M, review=rv("sta.review"), outputs=("timing_report",), evidence=(REVIEWED, ran("Timing report", "sta.run"))),
        st("docs", "Documentation update", "Documentation", "doc.write", depends_on=("microarchitecture",),
           criticality=L, review=rv("doc.review"), outputs=("document",), evidence=(REVIEWED,)),
        st("merge", "Merge to mainline", "Integration", "scm.merge",
           depends_on=("coverage", "formal", "timing", "docs"), owner_from="rtl-change", criticality=H,
           review=rv("rtl.review", Level.TECH_LEAD),
           gate="gate.rtl", outputs=("merge_record",), evidence=(REVIEWED,)),
    ),
)

# --- 3. Parameter change ------------------------------------------------------------

PARAMETER_CHANGE = WorkflowTemplate(
    id="parameter-change",
    name="Parameter change",
    description="Change a design parameter (width, depth, ports) and re-establish correctness.",
    intents=("parameter_change",),
    stages=(
        st("impact", "Change impact analysis", "Architecture", "rtl.impact", criticality=H,
           review=rv("arch.review"), outputs=("impact_analysis",), evidence=(REVIEWED,)),
        st("interface-update", "Interface specification update", "Architecture", "arch.interface",
           depends_on=("impact",), variants=_PROTOCOL_VARIANTS, criticality=H, review=rv("arch.review"),
           outputs=("interface_spec",), evidence=(REVIEWED,)),
        st("microarchitecture", "Microarchitecture update", "Architecture", "arch.microarchitecture",
           depends_on=("interface-update",), criticality=H, review=rv("arch.review", Level.STAFF),
           gate="gate.architecture", outputs=("microarchitecture_spec",), evidence=(REVIEWED,)),
        st("rtl-change", "RTL change", "RTL", "rtl.implement", depends_on=("microarchitecture",), criticality=H,
           review=rv("rtl.review"),
           variants=(
               var("datapath", "Datapath width", "datapath_design"),
               var("buffers", "Buffers and storage", "buffering_flow_control"),
               var("axi", "AXI interface", "axi", cond=when("axi")),
           ),
           outputs=("rtl_source", "testbench"), evidence=(REVIEWED, *RTL_GATES)),  # M29
        st("rtl-lint", "Lint", "RTL", "rtl.lint", depends_on=("rtl-change",), outputs=("lint_report",),
           evidence=(ran("Lint run", "lint.run"),)),
        st("cdc-recheck", "CDC re-check", "CDC/RDC", "cdc.verify", depends_on=("rtl-lint",), when=when("cdc"),
           criticality=H, review=rv("cdc.review"), outputs=("cdc_report",), evidence=(REVIEWED, ran("CDC run", "cdc.run"))),
        st("tb-update", "Testbench and VIP reconfiguration", "Verification", "dv.testbench",
           depends_on=("interface-update",), skills=("uvm",), criticality=M, review=rv("dv.review"),
           outputs=("testbench",), evidence=(REVIEWED,)),
        st("regression", "Full regression", "Verification", "dv.regression", depends_on=("tb-update", "rtl-lint"),
           criticality=H, review=rv("dv.review"), outputs=("regression_report",), evidence=(dv_ran("Regression results", "regression.run"),)),
        st("coverage", "Coverage at new width", "Verification", "dv.coverage", depends_on=("regression",),
           criticality=H, review=rv("dv.review"), gate="gate.verification", outputs=("coverage_report",),
           evidence=(REVIEWED, dv_ran("Merged coverage", "coverage.read"))),
        st("timing", "Timing and area re-check", "Implementation", "sta.analyze", depends_on=("rtl-lint",),
           criticality=H, review=rv("sta.review"), outputs=("timing_report",), evidence=(REVIEWED, ran("Timing report", "sta.run"))),
        st("docs", "Documentation update", "Documentation", "doc.write", depends_on=("microarchitecture",),
           criticality=L, review=rv("doc.review"), outputs=("document",), evidence=(REVIEWED,)),
        st("merge", "Merge to mainline", "Integration", "scm.merge",
           depends_on=("coverage", "cdc-recheck", "timing", "docs"), owner_from="rtl-change", criticality=H,
           review=rv("rtl.review", Level.TECH_LEAD), gate="gate.rtl", outputs=("merge_record",),
           evidence=(REVIEWED,)),
    ),
)

# --- 4. RTL change ------------------------------------------------------------------

RTL_CHANGE = WorkflowTemplate(
    id="rtl-change",
    name="RTL change",
    description="Impact analysis, targeted verification, regression, review, merge.",
    intents=("rtl_change",),
    stages=(
        st("impact", "Change impact analysis", "RTL", "rtl.impact", criticality=M, review=rv("rtl.review"),
           outputs=("impact_analysis",), evidence=(REVIEWED,)),
        st("change", "RTL change", "RTL", "rtl.implement", depends_on=("impact",), criticality=H,
           review=rv("rtl.review"), outputs=("rtl_source", "testbench"), evidence=(REVIEWED, *RTL_GATES)),
        st("targeted", "Targeted verification", "Verification", "dv.directed_tests", depends_on=("change",),
           criticality=M, review=rv("dv.review"), outputs=("tests",), evidence=(REVIEWED, dv_ran("Targeted tests", "test.run"))),
        st("regression", "Regression", "Verification", "dv.regression", depends_on=("targeted",), criticality=H,
           review=rv("dv.review"), outputs=("regression_report",), evidence=(dv_ran("Regression results", "regression.run"),)),
        st("merge", "Review and merge", "Integration", "scm.merge", depends_on=("regression",), owner_from="change",
           criticality=H,
           review=rv("rtl.review", Level.TECH_LEAD), gate="gate.rtl", outputs=("merge_record",),
           evidence=(REVIEWED,)),
    ),
)

# --- 5. Regression investigation ----------------------------------------------------

#: M71: an investigation asked to reproduce its failure hands over the RTL under investigation, and triage and
#: root cause each write repro testbenches that must fail on that approved RTL, every one in a run of its own,
#: before the work goes on: a claimed root cause comes with a failure the gate ran (docs/REPRO_GATES.md).
REPRODUCTION = when("reproduction")
REPRODUCES = checked("Each repro testbench fails on the approved RTL under investigation: the failure reproduces",
                     "simulator.run", approved("sources", "rtl_source"),
                     FileInput(param="sources", kinds=("testbench",), each=True),
                     FileInput(param="top", kinds=("testbench",), entry=True),
                     params=(("expect", "fail"),), when=(REPRODUCTION,))


def reproducing(*skills: str) -> Refinement:
    """M71: asked for a reproduction, the stage also writes repro testbenches over the handed-over RTL."""
    return Refinement(when=REPRODUCTION, skills=skills, outputs=("testbench",),
                      depends_on=("design-under-investigation",))


REGRESSION_INVESTIGATION = WorkflowTemplate(
    id="regression-investigation",
    name="Regression investigation",
    description="Triage with VeriTriage, establish a root cause, branch to the right fix, prove it.",
    intents=("regression_investigation",),
    stages=(
        st("design-under-investigation", "RTL under investigation, as handed over", "RTL", "rtl.implement",
           when=REPRODUCTION, criticality=M, review=rv("rtl.review"), outputs=("rtl_source",),
           evidence=(REVIEWED,)),
        st("triage", "Failure triage (VeriTriage)", "Debug", "debug.triage", criticality=M,
           refinements=(reproducing("failure_triage"),), outputs=("triage_report",),
           evidence=(EvidenceRequirement(description="VeriTriage investigation of the failing artifacts",
                                         accepts=(K.VERITRIAGE_SESSION,), tools=("veritriage.investigate",)),
                     REPRODUCES)),
        st("change-correlation", "Correlate with recent RTL commits", "Debug", "rtl.impact",
           depends_on=("triage",), when=when("recent_change"), criticality=M, review=rv("rtl.review"),  # M50
           outputs=("impact_analysis",),
           evidence=(documented("Commit range and touched modules"),)),
        st("root-cause", "Root-cause analysis", "Debug", "debug.root_cause",
           depends_on=("triage", "change-correlation"), skills=("root_cause_analysis",), criticality=H, review=rv("debug.review"),
           refinements=(reproducing(),),
           outcomes=("rtl_bug", "testbench_bug", "infrastructure", "spec_ambiguity"),
           outputs=("root_cause_analysis",), evidence=(REVIEWED, REPRODUCES)),
        st("rtl-fix", "RTL fix", "Fix", "rtl.implement", depends_on=("root-cause",),
           branch=("root-cause", "rtl_bug"), criticality=H, review=rv("rtl.review"),
           outputs=("rtl_source", "testbench"), evidence=(REVIEWED, *RTL_GATES)),  # M29
        st("tb-fix", "Testbench fix", "Fix", "dv.testbench", depends_on=("root-cause",),
           branch=("root-cause", "testbench_bug"), criticality=M, review=rv("dv.review"),
           outputs=("testbench",), evidence=(REVIEWED,)),
        st("infra-fix", "Infrastructure fix", "Fix", "infra.regression", depends_on=("root-cause",),
           branch=("root-cause", "infrastructure"), criticality=M, outputs=("regression_infrastructure",),
           evidence=(ran("Infrastructure change verified", "farm.submit", "ci.configure"),)),
        st("spec-clarification", "Specification clarification", "Fix", "req.analyze", depends_on=("root-cause",),
           branch=("root-cause", "spec_ambiguity"), criticality=H, review=rv("req.review"),
           outputs=("requirements_spec",), evidence=(REVIEWED,)),
        st("verify-fix", "Re-run and confirm the fix", "Verification", "dv.regression",
           depends_on=("rtl-fix", "tb-fix", "infra-fix", "spec-clarification"), criticality=H,
           review=rv("dv.review"), outputs=("regression_report",),
           evidence=(dv_ran("Failing test passes; no new failures in regression", "regression.run", "test.run"),),
           limits=Limits(on_failure=OnFailure.RETRY_THEN_ESCALATE, retries=2)),
    ),
)

# --- 6. Verification signoff preparation --------------------------------------------

SIGNOFF_PREPARATION = WorkflowTemplate(
    id="signoff-preparation",
    name="Verification signoff preparation",
    description="Assemble and audit the evidence that verification is complete.",
    intents=("signoff_preparation",),
    stages=(
        st("plan-audit", "Plan-to-requirement audit", "Signoff", "quality.traceability", criticality=H,
           review=rv("dv.review"), outputs=("traceability_matrix",), evidence=(documented("Requirement-to-plan matrix"),)),
        st("regression-health", "Regression health (VeriTriage)", "Verification", "debug.triage", criticality=H,
           review=rv("debug.review"), outputs=("triage_report",),
           evidence=(EvidenceRequirement(description="Every open failure investigated",
                                         accepts=(K.VERITRIAGE_SESSION, K.HUMAN_ATTESTATION),
                                         tools=("veritriage.investigate",)),)),
        st("coverage-closure", "Coverage closure and exclusions", "Verification", "dv.coverage",
           depends_on=("plan-audit",), skills=("functional_coverage",), criticality=H, review=rv("dv.review"), outputs=("coverage_report",),
           evidence=(REVIEWED, dv_ran("Merged coverage with reviewed exclusions", "coverage.read"))),
        st("formal-closure", "Formal closure", "Formal", "formal.prove", criticality=H, review=rv("formal.review"),
           outputs=("formal_report",), evidence=(REVIEWED, ran("Proof status with bounds", "formal.run"))),
        st("cdc-closure", "CDC / RDC closure", "CDC/RDC", "cdc.verify", when=when("cdc"), criticality=H,
           review=rv("cdc.review"), outputs=("cdc_report",), evidence=(REVIEWED, ran("Clean or waived CDC", "cdc.run"))),
        st("waiver-audit", "Waiver audit", "Signoff", "quality.audit",
           depends_on=("coverage-closure", "formal-closure", "cdc-closure"), criticality=H,
           review=rv("quality.design_review"), outputs=("audit_report",), evidence=(documented("Every waiver has an approved rationale"),)),
        st("closure-report", "Verification closure report", "Signoff", "dv.closure",
           depends_on=("regression-health", "waiver-audit"), skills=("verification_signoff",), criticality=C, review=rv("dv.review", Level.STAFF),
           gate="gate.verification", outputs=("verification_closure_report",),
           evidence=(REVIEWED, dv_ran("Regression, coverage, and formal evidence", "coverage.read", "regression.run", "formal.run"))),
    ),
)

# --- 7. Timing closure --------------------------------------------------------------

TIMING_CLOSURE = WorkflowTemplate(
    id="timing-closure",
    name="Timing closure",
    description="STA analysis, root-cause classification, the right fix, re-analysis.",
    intents=("timing_closure",),
    stages=(
        st("sta-analysis", "STA analysis", "Implementation", "sta.analyze", criticality=H,
           review=rv("sta.review"), outputs=("timing_report",), evidence=(ran("Timing report with failing paths", "sta.run"),)),
        st("classify", "Root cause: RTL, constraint, or physical", "Implementation", "sta.analyze",
           depends_on=("sta-analysis",), criticality=H, review=rv("sta.review"),
           outcomes=("rtl_path", "constraint_issue", "physical_implementation"),
           outputs=("root_cause_analysis",), evidence=(REVIEWED,)),
        st("rtl-fix", "RTL restructuring", "Fix", "rtl.implement", depends_on=("classify",),
           branch=("classify", "rtl_path"), criticality=H, review=rv("rtl.review"),
           skills=("pipeline_design",), outputs=("rtl_source", "testbench"), evidence=(REVIEWED, *RTL_GATES)),  # M29
        st("constraint-fix", "Constraint correction", "Fix", "sta.constraints", depends_on=("classify",),
           branch=("classify", "constraint_issue"), criticality=H, review=rv("sta.review"),
           outputs=("constraints",), evidence=(REVIEWED,)),
        st("pd-fix", "Physical implementation fix", "Fix", "pd.place_route", depends_on=("classify",),
           branch=("classify", "physical_implementation"), criticality=H, review=rv("pd.review"),
           outputs=("layout",), evidence=(REVIEWED,)),
        st("reanalysis", "Re-analysis", "Implementation", "sta.analyze",
           depends_on=("rtl-fix", "constraint-fix", "pd-fix"), criticality=H, review=rv("sta.review"),
           gate="gate.implementation", outputs=("timing_report",),
           evidence=(REVIEWED, RETIMED,  # M37
                     ran("Clean timing report", "sta.run", when=(built_on("constraints", "layout"),)))),
    ),
)

# --- 8. Small, self-contained block design (M23) -------------------------------------

#: M44: the layout stages, planned when the request asks for a layout.
LAYOUT = when("layout")

BLOCK_DESIGN = WorkflowTemplate(
    id="block-design",
    name="Block design",
    description="A small, self-contained block (register block, FIFO, arbiter): specified, "
                "microarchitected, and implemented from approved inputs, with RTL lint-clean, "
                "simulated, synthesized, and (when the seat writes a proof setup) formally proven "
                "before review.",
    intents=("block_design",),
    stages=(
        st("requirements", "Requirements specification", "Requirements", "req.analyze", criticality=M,
           review=rv("req.review"), outputs=("requirements_spec",), evidence=(REVIEWED,)),
        st("interface-spec", "Interface specification", "Architecture", "arch.interface",
           depends_on=("requirements",), criticality=H, review=rv("arch.review"),
           outputs=("interface_spec",), evidence=(REVIEWED,)),
        # M41: when the request asks for a register map, it is written from the approved interface spec as data,
        # validated before review, and, once approved, judges the RTL and the driver before theirs.
        st("register-map", "Register map", "Architecture", "arch.interface",
           depends_on=("interface-spec",), when=when("register_map"), criticality=H, review=rv("arch.review"),
           outputs=("register_map",),
           evidence=(REVIEWED,
                     checked("The register map is valid", "regmap.check",
                             FileInput(param="map", kinds=("register_map",))))),
        # The approved requirements reach this seat and the RTL seat too: an interface spec refers to them by tag,
        # and without their text the seat stops instead of guessing (found by the timer case's whole-flow trials).
        st("microarchitecture", "Microarchitecture", "Architecture", "arch.microarchitecture",
           depends_on=("requirements", "interface-spec"), criticality=H, review=rv("arch.review"),
           outputs=("microarchitecture_spec",), evidence=(REVIEWED,)),
        # M29: when the request asks for a verification plan, it is written from the approved spec,
        # checked against it before review, and recorded on approval. Nothing waits on it: its items
        # bind to the testbench whenever that file is recorded.
        st("dv-plan", "Verification plan", "Verification", "dv.plan",
           depends_on=("interface-spec",), when=when("verification_plan"), criticality=M, review=rv("dv.review"),
           outputs=("verification_plan",),
           evidence=(REVIEWED,
                     checked("The plan covers every requirement of the approved interface spec", "vplan.check",
                             FileInput(param="plan", kinds=("verification_plan",)),
                             FileInput(param="spec", kinds=("interface_spec",), upstream=True)))),
        # The RTL seat works from the approved interface spec as well as the microarchitecture: port names,
        # parameters, and responses are the spec's (found by the first live evaluation, which named ports freely).
        st("rtl-implementation", "RTL implementation and testbench", "RTL", "rtl.implement",
           depends_on=("requirements", "interface-spec", "register-map", "microarchitecture"), criticality=H,
           review=rv("rtl.review"),
           # M65: an arbiter is one block, not a fan-out: its one RTL task carries the arbitration skill.
           # M66: so do the pilot's other blocks and bus interfaces (docs/RTL_PILOT_ROUTING.md).
           refinements=(Refinement(when=when("arbitration"), skills=("arbitration",)),
                        Refinement(when=when("apb"), skills=("apb",)),
                        Refinement(when=when("axi"), skills=("axi",)),
                        Refinement(when=when("fifo"), skills=("buffering_flow_control",)),
                        Refinement(when=when("register_slice"), skills=("pipeline_design", "buffering_flow_control")),
                        Refinement(when=when("timer"), skills=("fsm_design",)),
                        Refinement(when=when("gpio"), skills=("control_logic_design",)),
                        # A synchronizer or an asynchronous FIFO is all crossing: its RTL seat knows the crossing rules.
                        Refinement(when=when("cdc"), skills=("cdc_design",))),
           outputs=("rtl_source", "testbench"),
           evidence=(REVIEWED,
                     checked("Lint-clean under the RTL lint rules", "lint.run",
                             FileInput(param="sources", kinds=("rtl_source",))),
                     checked("Self-checking simulation passes", "simulator.run",
                             FileInput(param="sources", kinds=("rtl_source", "testbench")),
                             FileInput(param="top", kinds=("testbench",), entry=True)),
                     # M26: every block synthesizes with no latches; formal runs when the seat writes a .sby.
                     checked("Synthesizes with Yosys, with no latches", "synth.run",
                             FileInput(param="sources", kinds=("rtl_source",)),
                             FileInput(param="top", kinds=("rtl_source",), entry=True),
                             bounds=(at_most("latches", 0),)),
                     checked("Formal properties are proven", "formal.run",
                             FileInput(param="sby", kinds=("formal_spec",)),
                             FileInput(param="sources", kinds=("rtl_source",)),
                             when=(produced("formal_spec"),),
                             bounds=(at_least("proven", 1),)),  # M53: a proof, not a bounded check
                     NOT_VACUOUS,  # M27
                     EVERY_SIZE,  # M93
                     # M41: the approved register map's generated test, over the map's bus, on the RTL.
                     checked("The RTL implements the approved register map, in co-simulation", "regmap.verify",
                             FileInput(param="map", kinds=("register_map",), upstream=True),
                             FileInput(param="rtl", kinds=("rtl_source",)),
                             FileInput(param="top", kinds=("rtl_source",), entry=True),
                             when=(when("register_map"),)))),
        # M25: when the request asks for test (DFT, scan chains), the scan netlist goes to review
        # only after real rule checks and a real chain simulation over it.
        st("dft", "Scan insertion", "Implementation", "dft.insert",
           depends_on=("rtl-implementation",), when=when("dft"), skills=("scan_design",), criticality=M,
           review=rv("dft.review"),
           outputs=("dft_netlist",),
           evidence=(REVIEWED,
                     # M44: the scan netlist is the file a scan insertion over the approved RTL wrote, and the
                     # checks below run over it.
                     checked("Scan inserted into the approved RTL", "dft.scan_insert",
                             approved("sources", "rtl_source"), yields=(("dft_netlist", "scan_netlist"),)),
                     checked("Testability rules hold and every flop is on the chain", "dft.check",
                             FileInput(param="sources", kinds=("dft_netlist",)),
                             FileInput(param="top", kinds=("dft_netlist",), entry=True)),
                     checked("The scan chain shifts and captures in simulation", "dft.scan_sim",
                             FileInput(param="sources", kinds=("dft_netlist",)),
                             FileInput(param="top", kinds=("dft_netlist",), entry=True)),
                     # M27: stuck-at test coverage, measured by fault simulation, before review.
                     checked("ATPG reaches 90% stuck-at test coverage in fault simulation", "dft.atpg",
                             FileInput(param="sources", kinds=("dft_netlist",)),
                             FileInput(param="top", kinds=("dft_netlist",), entry=True),
                             bounds=(at_least("test_coverage", 90),)),
                     # M29: at-speed test asks for transition coverage too (launch on capture).
                     checked("Transition ATPG reaches 80% test coverage in fault simulation", "dft.atpg_transition",
                             FileInput(param="sources", kinds=("dft_netlist",)),
                             FileInput(param="top", kinds=("dft_netlist",), entry=True),
                             bounds=(at_least("test_coverage", 80),), when=(when("at_speed"),)))),
        # M29: a block with memory gets March C- on every memory of the approved RTL before review.
        st("mbist", "Memory BIST", "Implementation", "dft.mbist",
           depends_on=("rtl-implementation",), when=when("memory"), skills=("mbist",), criticality=M,
           review=rv("dft.review"), outputs=("mbist_configuration",),
           evidence=(REVIEWED,
                     checked("March C- passes on every memory in the approved RTL", "dft.mbist",
                             FileInput(param="sources", kinds=("rtl_source",), upstream=True)))),
        st("firmware", "Driver and driver tests", "Software", "fw.driver",
           depends_on=("interface-spec", "register-map", "rtl-implementation"), when=when("firmware"), criticality=M,
           review=rv("sw.review"), outputs=("driver", "driver_test"),
           evidence=(REVIEWED,
                     checked("Driver builds clean under strict C flags", "fw.build",
                             FileInput(param="sources", kinds=("driver",)), APPROVED_MAP),
                     # M35: a design with an irq output must have its interrupt taken by the tests; a
                     # request that asks for interrupts requires it of any design (docs/FIRMWARE_IRQ_TRAPS.md).
                     checked("Driver tests pass against the approved RTL", "fw.test",
                             FileInput(param="sources", kinds=("driver", "driver_test")),
                             FileInput(param="rtl", kinds=("rtl_source",), upstream=True), APPROVED_MAP,
                             params=(("require_irq", "auto"),), when=(when(none_of=("interrupts",)),)),
                     checked("Driver tests pass against the approved RTL, the interrupt taken", "fw.test",
                             FileInput(param="sources", kinds=("driver", "driver_test")),
                             FileInput(param="rtl", kinds=("rtl_source",), upstream=True), APPROVED_MAP,
                             params=(("require_irq", "yes"),), when=(when("interrupts"),)),
                     # M27: when the request names RISC-V, the same tests also run as a bare-metal
                     # RV32I image on a RISC-V core whose loads and stores reach the approved RTL.
                     # M29: the image's code (text) must fit a budget: a quarter of the SoC's RAM.
                     checked("Driver and tests cross-build for bare-metal RV32I", "fw.cross_build",
                             FileInput(param="sources", kinds=("driver", "driver_test")), APPROVED_MAP,
                             when=(when("riscv"),),
                             bounds=(at_most("text_bytes", 16384),)),
                     checked("Driver tests pass on a RISC-V core against the approved RTL", "fw.soc_test",
                             FileInput(param="sources", kinds=("driver", "driver_test")),
                             FileInput(param="rtl", kinds=("rtl_source",), upstream=True), APPROVED_MAP,
                             params=(("require_irq", "auto"),), when=(when("riscv", none_of=("interrupts",)),)),
                     checked("Driver tests pass on a RISC-V core against the approved RTL, the interrupt taken",
                             "fw.soc_test", FileInput(param="sources", kinds=("driver", "driver_test")),
                             FileInput(param="rtl", kinds=("rtl_source",), upstream=True), APPROVED_MAP,
                             params=(("require_irq", "yes"),), when=(when(all_of=("riscv", "interrupts")),)),
                     # M35: asked for, a bus error must trap precisely on the default core (PicoRV32).
                     checked("A bus error traps precisely on the RISC-V core", "fw.soc_test",
                             FileInput(param="sources", kinds=("driver", "driver_test")),
                             FileInput(param="rtl", kinds=("rtl_source",), upstream=True), APPROVED_MAP,
                             params=(("require_bus_error_trap", "yes"),),
                             when=(when(all_of=("riscv", "bus_errors")),)))),
        # M44: when the request asks for a layout, the approved RTL goes through physical design in this project
        # (docs/FACTORY_E2E.md). Every design input is an approved upstream artifact, never a typed path; the
        # PDK and the top module are task inputs. Each tool's output that the next stage needs is yielded as
        # this stage's artifact, the very file the passing run wrote.
        st("timing-constraints", "Timing constraints (SDC)", "Implementation", "sta.constraints",
           depends_on=("rtl-implementation",), when=LAYOUT, criticality=M, review=rv("sta.review"),
           outputs=("constraints",),
           evidence=(REVIEWED,
                     checked("The constraints time the approved RTL, synthesized to the target library", "sta.run",
                             FileInput(param="sdc", kinds=("constraints",)), approved("sources", "rtl_source")))),
        st("synthesis", "Synthesis to the target library", "Implementation", "synth.run",
           depends_on=("rtl-implementation",), when=LAYOUT, criticality=M, review=rv("sta.review"),
           outputs=("netlist", "synthesis_report"),
           evidence=(REVIEWED,
                     checked("The approved RTL, mapped to the target library", "synth.run",
                             approved("sources", "rtl_source"), params=(("backend", "yosys-liberty"),),
                             yields=(("netlist", "netlist"), ("synthesis_report", "log"))))),
        st("floorplan", "Floorplan", "Implementation", "pd.floorplan", depends_on=("synthesis", "timing-constraints"),
           when=LAYOUT, criticality=M, review=rv("pd.review"), outputs=("floorplan",),
           evidence=(REVIEWED,
                     checked("The approved netlist floorplanned, with utilization reported", "pnr.run",
                             approved("netlist", "netlist"), approved("sdc", "constraints"),
                             params=(("stop_after", "floorplan"),), yields=(("floorplan", "def"),)))),
        # The power grid is built and checked here: its supply-pin count is measured only after routing.
        st("place-route", "Power grid, placement, clock tree, routing, and extraction", "Implementation",
           "pd.place_route", depends_on=("synthesis", "timing-constraints", "floorplan"), when=LAYOUT,
           criticality=H, review=rv("pd.review"),
           outputs=("layout", "routed_netlist", "power_netlist", "parasitics"),
           evidence=(REVIEWED,
                     checked("The approved netlist placed, clock tree built, routed, and extracted, with every "
                             "supply pin connected and no DRC violation", "pnr.run",
                             approved("netlist", "netlist"), approved("sdc", "constraints"),
                             params=(("stop_after", "extract"),), bounds=ROUTED_LIMITS,
                             yields=(("layout", "def"), ("routed_netlist", "netlist"),
                                     ("power_netlist", "pg_netlist"), ("parasitics", "spef"))))),
        st("physical-verification", "DRC and LVS", "Signoff", "pd.signoff_checks", depends_on=("place-route",),
           when=LAYOUT, criticality=H, review=rv("pd.review"), outputs=("gds", "physical_verification_report"),
           evidence=(REVIEWED,
                     checked("DRC and LVS clean on the approved, filled layout, with the PDK's decks", "pv.run",
                             approved("def", "layout"), approved("netlist", "power_netlist"), bounds=PV_LIMITS,
                             yields=(("gds", "gds"), ("physical_verification_report", "log"))))),
        st("sta-signoff", "STA signoff", "Signoff", "sta.analyze",
           depends_on=("place-route", "physical-verification", "timing-constraints"), when=LAYOUT, criticality=H,
           review=rv("sta.review"), gate="gate.implementation", outputs=("timing_report",),
           evidence=(REVIEWED,
                     checked("Signoff timing on the approved routed netlist and its extracted parasitics, across "
                             "slow, typical, and fast corners", "sta.run",
                             approved("netlist", "routed_netlist"), approved("spef", "parasitics"),
                             approved("sdc", "constraints"), bounds=SIGNOFF_LIMITS,
                             yields=(("timing_report", "log"),)))),
    ),
)

# --- 9. Physical implementation (M25) ---------------------------------------------------

PHYSICAL_IMPLEMENTATION = WorkflowTemplate(
    id="physical-implementation",
    name="Physical implementation",
    description="Constraints, Liberty-mapped synthesis, floorplan, power grid, place, clock tree, route, and "
                "metal fill, then DRC and LVS, and STA signoff on extracted parasitics across corners. "
                "The PDK is a task input; a machine without the tools refuses the runs.",
    intents=("physical_implementation",),
    stages=(
        st("timing-constraints", "Timing constraints (SDC)", "Implementation", "sta.constraints", criticality=M,
           review=rv("sta.review"), outputs=("constraints",), evidence=(REVIEWED,)),
        st("synthesis", "Synthesis to the target library", "Implementation", "synth.run",
           depends_on=("timing-constraints",), criticality=M, outputs=("netlist", "synthesis_report"),
           evidence=(ran("Netlist mapped to the target library", "synth.run"),)),
        st("floorplan", "Floorplan", "Implementation", "pd.floorplan", depends_on=("synthesis",), criticality=M,
           review=rv("pd.review"), outputs=("floorplan",),
           evidence=(REVIEWED, ran("Floorplan run with utilization reported", "pnr.run"))),
        # M29: the power grid, a clock tree, and extracted parasitics (docs/PD_SIGNOFF.md). A run counts
        # only if made with these limits, and a limit on a metric the run never reported fails it.
        st("power-grid", "Power grid", "Implementation", "pd.power_plan", depends_on=("floorplan",), criticality=M,
           review=rv("pd.review"), outputs=("power_grid",),
           evidence=(REVIEWED, ran("Power grid built, with every cell supply pin connected", "pnr.run",
                                   bounds=(at_most("unconnected_supply_pins", 0),)))),
        st("place-route", "Placement, clock tree, and routing", "Implementation", "pd.place_route",
           depends_on=("floorplan", "power-grid"), criticality=H, review=rv("pd.review"), outputs=("layout",),
           evidence=(REVIEWED, ran("Placed, clock tree built, and routed, with clock skew, DRC count, and "
                                   "wirelength reported", "pnr.run", bounds=ROUTED_LIMITS))),
        # M34: DRC and LVS with the PDK's decks on the filled layout, and timing on at least three corners
        # (docs/PD_FINAL.md). As in M29, a run counts only if made with these limits.
        st("physical-verification", "DRC and LVS", "Signoff", "pd.signoff_checks", depends_on=("place-route",),
           criticality=H, review=rv("pd.review"), outputs=("physical_verification_report",),
           evidence=(REVIEWED, ran("DRC and LVS clean on the filled layout, with the PDK's decks", "pv.run",
                                   bounds=PV_LIMITS))),
        st("sta-signoff", "STA signoff", "Signoff", "sta.analyze", depends_on=("place-route", "physical-verification"),
           criticality=H, review=rv("sta.review"), gate="gate.implementation", outputs=("timing_report",),
           evidence=(REVIEWED, ran("Signoff timing on the routed netlist with extracted parasitics (SPEF), "
                                   "across slow, typical, and fast corners", "sta.run", bounds=SIGNOFF_LIMITS))),
    ),
)

# --- 10. Verification of an existing block (M68) ---------------------------------------------

#: M68: the block under verification, handed over: its approved specification and RTL are what every DV seat
#: works from and is judged over. The proof's setup names the RTL by its file name, so the approved RTL is
#: placed beside the seat's files (docs/BLOCK_VERIFICATION.md).
DUT_RTL = FileInput(param="sources", kinds=("rtl_source",), upstream=True)
#: M70: the code coverage block verification's coverage seat must reach on the approved RTL, in percent of the
#: design files' points (docs/COVERAGE_READ.md, section 4). Branch coverage is read but not bounded.
COVERAGE_TARGETS = (at_least("line", 90), at_least("toggle", 75))
DUT_RTL_BESIDE = FileInput(param="sources", kinds=("rtl_source",), upstream=True, beside=True)
PROOF_SETUP = (FileInput(param="sby", kinds=("formal_spec",)), DUT_RTL_BESIDE,
               FileInput(param="sources", kinds=("assertions",)))
#: M69: the seat's eqy setup compares the approved RTL versions, which it names by file name (docs/EQUIVALENCE.md).
EQUIVALENCE_SETUP = (FileInput(param="eqy", kinds=("equivalence_setup",)), DUT_RTL_BESIDE)

BLOCK_VERIFICATION = WorkflowTemplate(
    id="block-verification",
    name="Block verification",
    description="Verify an existing block's RTL against its specification: a checked verification plan, a "
                "self-checking testbench that passes on the approved RTL, and a formal proof over it that is "
                "proven and not vacuous, each before review. The RTL is handed over, never written here.",
    intents=("block_verification",),
    stages=(
        st("interface-spec", "Specification of the block under verification", "Architecture", "arch.interface",
           criticality=M, review=rv("arch.review"), outputs=("interface_spec",), evidence=(REVIEWED,)),
        st("design-under-test", "RTL under verification, as handed over", "RTL", "rtl.implement",
           depends_on=("interface-spec",), criticality=M, review=rv("rtl.review"), outputs=("rtl_source",),
           evidence=(REVIEWED,)),
        st("dv-plan", "Verification plan", "Verification", "dv.plan", depends_on=("interface-spec",),
           skills=("verification_planning",), criticality=M, review=rv("dv.review"),
           outputs=("verification_plan",),
           evidence=(REVIEWED,
                     checked("The plan covers every requirement of the approved interface spec", "vplan.check",
                             FileInput(param="plan", kinds=("verification_plan",)),
                             FileInput(param="spec", kinds=("interface_spec",), upstream=True)))),
        st("testbench", "Self-checking testbench", "Verification", "dv.directed_tests",
           depends_on=("interface-spec", "design-under-test"), skills=("directed_testing",), criticality=H,
           review=rv("dv.review"),
           refinements=(Refinement(when=when("systemverilog"), skills=("systemverilog",)),
                        Refinement(when=when("random_stimulus"), skills=("constrained_random",)),
                        Refinement(when=when("scoreboard"), skills=("reference_modelling",)),
                        Refinement(when=when("cocotb"), skills=("python_verification",))),
           outputs=("testbench",),
           # M83: asked for cocotb, the seat's testbench is Python tests, so the gate runs them through the
           # cocotb backend instead (docs/COCOTB.md, "Gates"); the HDL gate's verdict line is not theirs.
           evidence=(REVIEWED,
                     checked("The seat's testbench passes on the approved RTL", "simulator.run", DUT_RTL,
                             FileInput(param="sources", kinds=("testbench",)),
                             FileInput(param="top", kinds=("testbench",), entry=True),
                             when=(when(none_of=("cocotb",)),)),
                     checked("The seat's cocotb tests pass on the approved RTL", "simulator.run", DUT_RTL,
                             FileInput(param="cocotb", kinds=("testbench",)),
                             FileInput(param="top", kinds=("testbench",), entry=True),
                             params=(("backend", "cocotb"),), when=(when("cocotb"),)))),
        st("assertions-formal", "Assertions and formal proof", "Formal", "formal.prove",
           depends_on=("interface-spec", "design-under-test"),
           skills=("formal_verification", "sva", "assertion_coverage"), criticality=H, review=rv("formal.review"),
           refinements=(Refinement(when=when("unbounded_proof"), skills=("model_checking",)),),
           outputs=("assertions",),  # with the .sby (formal_spec) the gates read, as block-design's RTL seat writes one
           evidence=(REVIEWED,
                     checked("The seat's properties are proven on the approved RTL", "formal.run", *PROOF_SETUP,
                             bounds=(at_least("proven", 1),)),
                     checked("The proof is not vacuous: every cover is reached", "formal.cover", *PROOF_SETUP))),
        # Asked for by name. M70: the coverage seat's testbench must reach COVERAGE_TARGETS on the approved RTL
        # before review (docs/COVERAGE_READ.md).
        st("coverage", "Coverage", "Verification", "dv.coverage", depends_on=("design-under-test", "testbench"),
           when=when("coverage"), skills=("code_coverage",), criticality=M, review=rv("dv.review"),
           outputs=("testbench", "coverage_report"),
           evidence=(REVIEWED,
                     checked("The seat's testbench passes on the approved RTL and reaches the coverage targets on "
                             "it", "coverage.read", DUT_RTL, FileInput(param="design", kinds=("rtl_source",),
                                                                       upstream=True),
                             FileInput(param="sources", kinds=("testbench",)),
                             FileInput(param="top", kinds=("testbench",), entry=True), bounds=COVERAGE_TARGETS))),
        # M69: equivalence.run runs (eqy), so the seat's setup must prove the approved versions equivalent before
        # review; the run's result names the files each side read (docs/EQUIVALENCE.md).
        st("equivalence", "Equivalence check", "Formal", "formal.equivalence", depends_on=("design-under-test",),
           when=when("equivalence"), skills=("equivalence_checking",), criticality=M, review=rv("formal.review"),
           outputs=("equivalence_report",),  # with the .eqy (equivalence_setup) the gate reads
           evidence=(REVIEWED, checked("The seat's setup proves the approved RTL versions equivalent, with the "
                                       "compared versions named", "equivalence.run", *EQUIVALENCE_SETUP))),
    ),
)

WORKFLOWS: list[WorkflowTemplate] = [
    NEW_IP,
    FEATURE_ADDITION,
    PARAMETER_CHANGE,
    RTL_CHANGE,
    REGRESSION_INVESTIGATION,
    SIGNOFF_PREPARATION,
    TIMING_CLOSURE,
    BLOCK_DESIGN,
    PHYSICAL_IMPLEMENTATION,
    BLOCK_VERIFICATION,
]
