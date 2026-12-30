"""The tool catalog: capability-based permissions over honest implementations.

``AVAILABLE`` means a real implementation exists in this repository: a
broker binding that executes, or (for :data:`ENGINE_OPERATIONS`) an operation
of the task engine itself, which the authority service permits by this
capability and the broker never runs (M53). ``CONTRACT_ONLY`` means the organization plans around the
tool but nothing here can run it, and the broker refuses rather than pretends:
no agent can ever claim a CDC run happened.

Lint, simulation, tests, synthesis, and formal are AVAILABLE through
open-source EDA (``nirmaan/integrations/eda.py``, M21); static timing and
place and route through OpenSTA and OpenROAD (``integrations/physical.py``,
M25), and physical verification through KLayout (M34) or Magic and Netgen
(M79). Their bindings still refuse, with a reason, on a machine whose PATH
lacks the executable or that has no PDK input for the run. Firmware build and
co-simulation are AVAILABLE the same way (``nirmaan/integrations/firmware.py``,
M25), and so are the RV32I cross build and the run on a RISC-V core
(``nirmaan/integrations/firmware_riscv.py``, M27).

Scan insertion, DFT rule checks, and scan chain simulation are AVAILABLE through
Yosys and Icarus (``nirmaan/integrations/dft.py``, M25); so are stuck-at ATPG,
graded by fault simulation, and March C- memory BIST (M27), and transition
ATPG (M29). Logic equivalence is AVAILABLE through eqy
(``nirmaan/integrations/equivalence.py``, M69). Simulation also runs Python
testbenches through cocotb on Icarus (backend ``cocotb``,
``nirmaan/integrations/cocotb_runner.py``, M72).

Code coverage is AVAILABLE through Verilator and verilator_coverage (``coverage.read``, M70).

Every tool with a binding declares its parameters (M28): the broker refuses an
undeclared or ill-typed one before anything runs. The lists below are what the
bindings and backends actually read.
"""

from __future__ import annotations

from nirmaan.models import ParamKind, ParamSpec, ToolRisk, ToolSpec, ToolStatus

RD, WR, EXE, APP = ToolRisk.READ, ToolRisk.WRITE, ToolRisk.EXECUTE, ToolRisk.APPROVE
AV, CO = ToolStatus.AVAILABLE, ToolStatus.CONTRACT_ONLY
TEXT, PATH, PATHS, INT, NUM = ParamKind.TEXT, ParamKind.PATH, ParamKind.PATHS, ParamKind.INTEGER, ParamKind.NUMBER


def _p(name: str, kind: ParamKind = TEXT, description: str = "", required: bool = False,
       prefix: bool = False) -> ParamSpec:
    return ParamSpec(name=name, kind=kind, description=description, required=required, prefix=prefix)


def _tool(id: str, name: str, category: str, risk: ToolRisk, status: ToolStatus, description: str,
          params: tuple[ParamSpec, ...] | None = None) -> ToolSpec:
    return ToolSpec(id=id, name=name, category=category, risk=risk, status=status, description=description,
                    params=params)


SOURCES = _p("sources", PATHS, "HDL source files.", required=True)
TOP = _p("top", TEXT, "The top module.")
TOP_REQUIRED = _p("top", TEXT, "The top module.", required=True)
#: M41: the approved register map; the firmware tools generate <block>_map.h from it and check the driver's.
FW_MAP = _p("map", PATH, "A register map (JSON): its header is generated, and the driver's must agree with it.")
#: M71: what a simulation's pass means (docs/REPRO_GATES.md). A run made with ``fail`` is read only by a
#: requirement that fixes it (``ToolRun.answers``), so a reproduction is never read as a passing simulation.
EXPECT = _p("expect", TEXT, "pass (the default) or fail: with fail, the run passes only when the testbench's own "
                            "verdict reports a failed check, so the failure reproduced.")
#: M72: Python testbenches (docs/COCOTB.md); read only by the ``cocotb`` backend, which ``backend`` names.
COCOTB = _p("cocotb", PATHS, "Python test modules cocotb runs against the design (top), with backend cocotb: every "
                             "test must pass, at least one.")
#: What the EDA runner itself reads, for every tool it runs (integrations/eda.py).
RUNNER = (
    _p("backend", TEXT, "Which backend to use, when the tool has several."),
    _p("workdir", PATH, "Where the run's own new directory is made; the system's temporary directory by default."),
    _p("timeout", INT, "Seconds the whole run may take, every step together; at least 1 (default 300)."),
)
PDK = (
    _p("liberty", PATHS, "Liberty files, absolute or under pdk_root / NIRMAAN_PDK_ROOT (backend yosys-liberty)."),
    _p("pdk_root", PATH, "Where relative PDK paths resolve."),
)
#: For timing and place and route, where the library is not optional (their probes refuse without it).
PDK_REQUIRED = (_p("liberty", PATHS, "Liberty files, absolute or under pdk_root / NIRMAAN_PDK_ROOT.", required=True),
                _p("pdk_root", PATH, "Where relative PDK paths resolve."))
#: The RISC-V core a firmware image is built for and run on (M29; integrations/firmware_riscv.py CORES).
CORE = _p("core", TEXT, "The RISC-V core: picorv32 (default), serv, or another registered core.")
#: What a firmware run must show (M35; docs/FIRMWARE_IRQ_TRAPS.md, section 5).
REQUIRE = (_p("require_irq", TEXT, "auto, yes, or no (default): fail unless the design's interrupt was taken; "
                                   "auto asks it only of a design with an irq output."),
           _p("require_bus_error_trap", TEXT, "yes or no (default): fail unless a bus error was delivered as a "
                                              "precise trap."))
NETLIST = (_p("netlist", PATH, "The gate-level netlist.", required=True),
           _p("sdc", PATH, "Timing constraints.", required=True))


#: AVAILABLE capabilities the task engine performs itself (raising an escalation, creating, assigning, or
#: cancelling a task, recording a review, granting an approval). They have no broker binding: the authority
#: service checks them, and invoking one through the broker is refused as having no implementation there.
ENGINE_OPERATIONS = ("escalation.raise", "task.create", "task.assign", "task.cancel", "review.create",
                     "approval.grant")

TOOLS: list[ToolSpec] = [
    # Platform operations, implemented by Nirmaan itself.
    _tool("project.read", "Read project", "platform", RD, AV, "Read project, task, and artifact state.",
          (_p("task", TEXT, "A task ID; the project itself when omitted."),)),
    _tool("status.read", "Read status", "platform", RD, AV, "Read status reports and blockers.", ()),
    _tool("artifact.read", "Read artifacts", "platform", RD, AV, "Read recorded artifacts and their provenance.",
          (_p("artifact", TEXT, "The artifact ID.", required=True),)),
    _tool("trace.read", "Read traceability", "platform", RD, AV, "Read the requirement-to-evidence trace graph.", ()),
    _tool("escalation.raise", "Raise escalation", "platform", WR, AV, "Raise a structured escalation."),
    _tool("task.create", "Create tasks", "platform", WR, AV, "Create tasks in a project."),
    _tool("task.assign", "Assign tasks", "platform", WR, AV, "Assign or reassign task owners and reviewers."),
    _tool("task.cancel", "Cancel tasks", "platform", WR, AV, "Cancel planned or branched-away work."),
    _tool("review.create", "Record reviews", "platform", WR, AV, "Record an independent review verdict."),
    _tool("approval.grant", "Grant approvals", "platform", APP, AV, "Approve work or a gate within authority."),
    # VeriTriage: the verification-intelligence subsystem, really executable.
    _tool("veritriage.investigate", "VeriTriage investigation", "verification-intelligence", EXE, AV,
          "Run the deterministic VeriTriage pipeline over verification artifacts.",
          (_p("paths", PATHS, "Logs and other verification artifacts.", required=True),
           _p("workspace", PATH, "Where the session is saved."))),
    _tool("veritriage.explain_log", "VeriTriage log explanation", "verification-intelligence", RD, AV,
          "Explain what a log is, which parser claims it, and what it contains.",
          (_p("path", PATH, "The log.", required=True),)),
    _tool("knowledge.search", "Knowledge search", "verification-intelligence", RD, AV,
          "Search the VeriTriage Knowledge Packs.",
          (_p("query", TEXT, "What to search for.", required=True),)),
    # Source control and specs (organization plans around these).
    _tool("spec.read", "Read specifications", "documents", RD, CO, "Read specifications and standards."),
    _tool("git.read", "Git read", "scm", RD, CO, "Read repositories."),
    _tool("git.write", "Git write", "scm", WR, CO, "Commit to working branches."),
    _tool("git.merge", "Git merge", "scm", WR, CO, "Merge to protected branches."),
    _tool("code.search", "Code search", "scm", RD, CO, "Search source code."),
    # RTL and verification EDA.
    _tool("lint.run", "Lint", "eda", EXE, AV, "RTL lint against coding standards.",
          (SOURCES, TOP, *RUNNER)),
    _tool("simulator.run", "Simulator", "eda", EXE, AV, "Compile and simulate RTL and testbenches.",
          (SOURCES, TOP_REQUIRED, EXPECT, COCOTB, *RUNNER)),
    _tool("test.run", "Run tests", "eda", EXE, AV, "Run individual tests.",
          (SOURCES, TOP_REQUIRED, *RUNNER)),
    _tool("regression.run", "Run regressions", "eda", EXE, CO, "Launch and monitor regressions."),
    _tool("waveform.inspect", "Waveform viewer", "eda", RD, CO, "Inspect waveforms."),
    _tool("coverage.read", "Coverage database", "eda", EXE, AV,
          "Code coverage of a self-checking simulation (M70): built with Verilator's line and toggle coverage, "
          "the testbench run as simulator.run runs it, and the data read by verilator_coverage into line, toggle "
          "and branch percentages over the design files, which a requirement's bounds then check.",
          (SOURCES, TOP_REQUIRED,
           _p("design", PATHS, "The files whose coverage is measured, each among the sources; by default every "
                               "source but the testbench (the file that declares the top module)."), *RUNNER)),
    _tool("formal.run", "Formal engine", "eda", EXE, AV, "Model checking and property proofs.",
          (_p("sby", PATH, "The SymbiYosys job file, a single-task setup: one with a [tasks] section is refused "
                           "before anything runs.", required=True),
           _p("sources", PATHS, "RTL the proof must read; the job file must list each one."), *RUNNER)),
    _tool("formal.cover", "Formal cover check", "eda", EXE, AV,
          "Non-vacuity: every cover in a proof setup (M27), and a cover derived for every assertion "
          "antecedent (M29), is reached under its assumptions.",
          (_p("sby", PATH, "The proof's SymbiYosys job file, run in cover mode, a single-task setup: one with a "
                           "[tasks] section is refused before anything runs.", required=True),
           _p("sources", PATHS, "RTL the setup reads."), *RUNNER)),
    _tool("regmap.check", "Register map check", "eda", RD, AV,
          "Validate a register map: alignment, overlaps, names, reset widths (M30).",
          (_p("map", PATH, "The register map (JSON).", required=True),)),
    _tool("regmap.verify", "Register map against RTL", "eda", EXE, AV,
          "Run a test generated from the register map on the RTL, over the co-simulation harness for the map's "
          "bus (M30; APB from M41).",
          (_p("map", PATH, "The register map (JSON).", required=True),
           _p("rtl", PATHS, "The RTL to check.", required=True), TOP, *RUNNER)),
    _tool("vplan.check", "Verification plan check", "verification", RD, AV,
          "A verification plan is valid and covers exactly the requirements its approved spec tags (M29).",
          (_p("plan", PATHS, "The verification plan file or files to check.", required=True),
           _p("spec", PATHS, "The approved spec file or files the plan must cover.", required=True))),
    _tool("spec.check", "Specification check", "verification", RD, AV,
          "A specification tags every requirement it must carry, each saying what it must, and names every port "
          "and parameter it must (M45).",
          (_p("spec", PATHS, "The specification file or files to check.", required=True),
           _p("checks", PATH, "The checks file (nirmaan.spec-checks): requirement IDs with terms, and names.",
              required=True))),
    _tool("equivalence.run", "Equivalence checker", "eda", EXE, AV,
          "Logic equivalence of a gold and a gate design through eqy (M69): every partition proved.",
          (_p("eqy", PATH, "The eqy setup (.eqy): its [gold] and [gate] scripts name files relative to it.",
              required=True),
           _p("sources", PATHS, "RTL the check must read; the setup's scripts must read each one."), *RUNNER)),
    _tool("cdc.run", "CDC/RDC analyzer", "eda", EXE, CO, "Structural and functional crossing analysis."),
    # Implementation EDA.
    _tool("synth.run", "Synthesis", "eda", EXE, AV, "Logic synthesis.",
          (SOURCES, TOP_REQUIRED, *PDK,
           _p("tie_high", TEXT, "Tie-high cell as CELL/PORT (backend yosys-liberty)."),
           _p("tie_low", TEXT, "Tie-low cell as CELL/PORT (backend yosys-liberty)."),
           _p("buffer_cell", TEXT, "Buffer as CELL/IN/OUT, inserted where one port drives another "
                                   "(backend yosys-liberty)."), *RUNNER)),
    # M93 (docs/SIZE_SWEEP.md): the other RTL gates read a block at its default parameters only.
    _tool("sizes.check", "Size sweep", "eda", EXE, AV,
          "Every size of a parameterized block: each accepted size lints clean and synthesizes with no latches, and "
          "each refused size stops elaboration with an error.",
          (_p("sizes", PATH, 'A JSON file of integer parameter values, e.g. {"accept": [{"DEPTH": 2}, {"DEPTH": 16}], '
                             '"refuse": [{"DEPTH": 1}]}: the default, smallest and largest supported sizes and one '
                             "that is not a power of two where allowed; refuse holds sizes the specification says "
                             "must not build", required=True),
           SOURCES, TOP_REQUIRED, *RUNNER)),
    _tool("sta.run", "Static timing", "eda", EXE, AV,
          "Static timing of a netlist under an SDC (OpenSTA); given RTL instead, synthesized to the Liberty first "
          "(M37).",
          (_p("netlist", PATH, "The gate-level netlist; or give sources."),
           _p("sources", PATHS, "RTL to synthesize to the Liberty and time, instead of a netlist (M37)."),
           _p("sdc", PATH, "Timing constraints.", required=True),
           _p("spef", PATH, "Parasitics (SPEF), as pnr.run extracts them."), TOP_REQUIRED, *PDK_REQUIRED,
           _p("tech_lef", PATHS, "Technology LEF (backend openroad-sta)."),
           _p("lef", PATHS, "Cell LEF files (backend openroad-sta)."),
           # M34: timing corners (docs/PD_FINAL.md).
           _p("liberty_", PATHS, "One timing corner's Liberty files, e.g. liberty_ss; with any, the run times every "
                                 "corner.", prefix=True),
           _p("corner", TEXT, "The name of the corner the base liberty files time (default typical)."), *RUNNER)),
    _tool("pnr.run", "Place and route", "eda", EXE, AV,
          "Floorplan, power grid, placement, clock tree, routing, and extraction in one staged run, with timing "
          "(OpenROAD).",
          (*NETLIST, TOP_REQUIRED, *PDK_REQUIRED,
           _p("tech_lef", PATHS, "Technology LEF.", required=True),
           _p("lef", PATHS, "Cell LEF files.", required=True),
           _p("site", TEXT, "The placement site.", required=True),
           _p("hor_layers", TEXT, "Horizontal pin layers, comma separated.", required=True),
           _p("ver_layers", TEXT, "Vertical pin layers, comma separated.", required=True),
           _p("utilization", NUM, "Core utilization percent (default 40)."),
           _p("aspect_ratio", NUM, "Core aspect ratio (default 1)."),
           _p("core_space", NUM, "Core to die spacing (default 2)."),
           _p("stop_after", TEXT, "floorplan, place, cts, route, or extract (default: extract with rcx_rules, "
                                  "else route)."),
           # M29: the signoff steps, each enabled by the PDK input it needs (docs/PD_SIGNOFF.md).
           _p("rc_tcl", PATH, "The PDK's layer RC script (set_layer_rc, set_wire_rc); needed from cts on."),
           _p("tap_cell", TEXT, "Well-tap cell master."),
           _p("endcap_cell", TEXT, "Endcap cell master."),
           _p("tap_distance", NUM, "Microns between tap columns; needed with tap_cell."),
           _p("pdn_tcl", PATH, "The PDK's power-grid script, sourced before pdngen."),
           _p("place_density", NUM, "Global placement target density."),
           _p("dont_use", TEXT, "Cells (names or * patterns, comma separated) repair and CTS must not insert."),
           _p("cts_buffers", TEXT, "Clock buffer masters, comma separated (default: the tool picks)."),
           _p("routing_layers", TEXT, "Lowest and highest signal routing layers, as LOWEST,HIGHEST."),
           _p("filler_cells", TEXT, "Filler cell masters, comma separated."),
           _p("supply_voltage", NUM, "Volts on each power net, for IR-drop analysis."),
           _p("rcx_rules", PATH, "The PDK's OpenRCX rules; enables the extract stage."),
           _p("fill_rules", PATH, "The PDK's metal fill rules (JSON), for density_fill after routing (M34)."),
           *RUNNER)),
    _tool("power.run", "Power analysis", "eda", EXE, CO, "Power, IR-drop, and EM."),
    _tool("pv.run", "Physical verification", "eda", EXE, AV,
          "The routed layout streamed to GDS, then DRC and LVS with the PDK's KLayout decks (M34), or, named "
          "(backend magic-netgen), DRC in Magic and LVS in Netgen (M79).",
          (_p("def", PATH, "The routed (and filled) DEF, as pnr.run writes it.", required=True),
           _p("netlist", PATH, "The routed netlist with supply pins (pnr.run's pg_netlist), LVS's reference.",
              required=True),
           TOP_REQUIRED,
           _p("tech_lef", PATHS, "Technology LEF.", required=True),
           _p("lef", PATHS, "Cell LEF files.", required=True),
           _p("gds", PATHS, "The cells' GDS, merged into the layout.", required=True),
           _p("klayout_tech", PATH, "The PDK's KLayout technology (.lyt).", required=True),
           _p("layer_map", PATH, "The PDK's LEF/DEF layer map file; the stream reads the DEF through it, as ORFS's "
              "GDS_LAYER_MAP (M81)."),
           _p("drc_deck", PATH, "The PDK's KLayout DRC deck; enables DRC."),
           _p("lvs_deck", PATH, "The PDK's KLayout LVS deck; enables LVS with cdl."),
           _p("cdl", PATHS, "The cells' CDL netlists, for LVS."),
           _p("magic_tech", PATH, "The PDK's Magic technology file (backend magic-netgen, M79)."),
           _p("netgen_setup", PATH, "The PDK's Netgen setup script (backend magic-netgen, M79)."),
           _p("spice", PATHS, "The cells' SPICE netlists, for Netgen (backend magic-netgen, M79)."),
           _p("pdk_root", PATH, "Where relative PDK paths resolve."), *RUNNER)),
    _tool("dft.run", "DFT tools", "eda", EXE, CO, "ATPG, MBIST, and commercial scan flows."),
    _tool("dft.scan_insert", "Scan insertion", "eda", EXE, AV, "Mux-D scan flops stitched into one chain.",
          (SOURCES, TOP_REQUIRED, _p("chains", INT, "Number of scan chains (default 1)."),
           _p("max_chain_length", INT, "Longest chain allowed, a positive integer; omit it for no limit (the default)."),
           _p("cross_domains", TEXT, "'lockup': chains may cross clock domains, with a lockup latch at each crossing "
              "(M29)."), *RUNNER)),
    _tool("dft.check", "DFT rule check", "eda", EXE, AV, "Testability rules over the synthesized netlist.",
          (SOURCES, TOP_REQUIRED, *RUNNER)),
    _tool("dft.scan_sim", "Scan chain simulation", "eda", EXE, AV, "Shift and capture through the chain in simulation.",
          (SOURCES, TOP_REQUIRED, *RUNNER)),
    _tool("dft.atpg", "ATPG", "eda", EXE, AV, "Stuck-at patterns, with coverage measured by fault simulation.",
          (SOURCES, TOP_REQUIRED, _p("patterns", PATH, "Patterns to grade instead of generating them."),
           _p("fault_sample", INT, "Grade a sample of this many faults; 0 for all (default)."),
           _p("seed", INT, "Random seed (default 1)."), *RUNNER)),
    _tool("dft.atpg_transition", "Transition ATPG", "eda", EXE, AV,
          "Slow-to-rise and slow-to-fall pattern pairs (launch on capture), with coverage measured by fault "
          "simulation.",
          (SOURCES, TOP_REQUIRED, _p("patterns", PATH, "Patterns to grade instead of generating them."),
           _p("fault_sample", INT, "Grade a sample of this many faults; 0 for all (default)."),
           _p("seed", INT, "Random seed (default 1)."), *RUNNER)),
    _tool("dft.mbist", "Memory BIST", "eda", EXE, AV, "A March C- controller run against the memory in simulation.",
          (SOURCES, TOP, *RUNNER)),
    # Software and infrastructure.
    _tool("compiler.run", "Compiler toolchain", "software", EXE, CO, "Build firmware and software."),
    _tool("fw.build", "Firmware build", "software", EXE, AV, "Compile C firmware under strict warning flags.",
          (_p("sources", PATHS, "C sources and headers.", required=True), FW_MAP, *RUNNER)),
    _tool("fw.test", "Firmware co-simulation", "software", EXE, AV,
          "Run a driver's tests against a Verilator model of the RTL, over real bus transactions.",
          (_p("sources", PATHS, "The driver and its tests.", required=True),
           _p("rtl", PATHS, "The RTL to build the model from.", required=True), TOP, *REQUIRE, FW_MAP,
           _p("bus", TEXT, "The bus manager the harness drives (axi4-lite, apb); default: the map's, else "
                           "axi4-lite (M41)."), *RUNNER)),
    _tool("fw.cross_build", "Firmware cross build", "software", EXE, AV,
          "Cross-compile a driver and its tests for bare-metal RV32I into a linked ELF, with its code size.",
          (_p("sources", PATHS, "C sources and headers.", required=True), CORE, FW_MAP, *RUNNER)),
    _tool("fw.soc_test", "Firmware on a RISC-V core", "software", EXE, AV,
          "Run a driver's tests on a RISC-V core (PicoRV32 or SERV) whose loads and stores reach the RTL over its bus.",
          (_p("sources", PATHS, "The driver and its tests.", required=True),
           _p("rtl", PATHS, "The RTL the core's bus reaches.", required=True), TOP, CORE, *REQUIRE, FW_MAP,
           *RUNNER)),
    _tool("debugger.attach", "Debugger", "software", EXE, CO, "Attach to targets and models."),
    _tool("ci.configure", "CI configuration", "infrastructure", WR, CO, "Change CI pipelines."),
    _tool("farm.submit", "Compute farm", "infrastructure", EXE, CO, "Submit jobs to the compute farm."),
    _tool("doc.publish", "Publish documents", "documents", WR, CO, "Publish documents to the knowledge base."),
]

#: M75, tools in the loop (council record 2026-11-14, decision 4: lint, simulation and formal): the only tools a
#: seat may call during its attempt on the ``tools-in-loop`` harness variant. A seat is offered one only when the
#: platform runs it over the seat's own files for the task and its role is granted it. In that variant's
#: fingerprint (``harness.fingerprint()["loop"]["tools"]``), never in the default's.
IN_LOOP: tuple[str, ...] = ("lint.run", "simulator.run", "formal.run", "formal.cover")
