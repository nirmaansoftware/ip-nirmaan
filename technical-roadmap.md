# IP Nirmaan technical roadmap

**Planning draft | 31 December 2026 | Baseline ip-nirmaan b1126410**

Build a family of generators that can produce a single peripheral, a processor, a coherent cluster or a complete SoC from versioned inputs. Give the engineer the RTL, software, verification environment, implementation constraints and evidence needed to reproduce each supported configuration.

**First demonstration target.** generate two different microcontrollers from the same component library. Boot both, move data by DMA, take a timer interrupt and transmit a known result over UART. Change the CPU without rewriting the peripheral subsystem. Then replace the CPU with our E1 and bring up the out-of-order P1 on the same infrastructure.

**For an implementation session, start with the [agent runbook](docs/technical-roadmap/README.md).** It links the dependency graph, architecture contracts, input fixtures, verification plan and handoff format.

## 1. How to use this plan

- [Current context](context.md) describes the platform. [Delivery roadmap](docs/ROADMAP.md) owns milestone numbers, reservations and implementation history. The IDs below identify engineering outcomes only. Reserve a repository milestone before implementing an outcome.
- The existing small-block and FPGA plan remains the first delivery target. This proposal expands the longer horizon to original cores, coherence and networks on chip. CPU research can start while integration proceeds.
- Every unchecked item is proposed. Names, widths, sizes and sample maps are design choices to test. No clock rate, area, compliance, silicon readiness or delivery date is promised.
- At each release, record the selected configuration, owner, dependency revisions, evidence location, exclusions and next failing test. Check a box only when its exit test has a reproducible record.

### Starting evidence

| Local source | What to reuse | Boundary |
|---|---|---|
| [Block design](docs/IP_BLOCKS.md) | Existing block workflow, properties and fault tests | Demonstrated examples do not qualify a whole parameter space |
| [Register maps](docs/REGISTER_MAP.md) and [adoption](docs/REGISTER_MAP_ADOPTION.md) | Existing register representation and software outputs | Extend the representation for system addresses and interrupts |
| [Firmware](docs/RISCV_FIRMWARE.md) and [second core](docs/RISCV_NEXT.md) | RV32I firmware on PicoRV32 and SERV, APB and AXI4-Lite harnesses | Add a separate RV64 runtime and retirement interface |
| Component catalog | Candidate interfaces in section 7 | Discover implementations from an authorized checkout. File presence alone cannot establish verification status |

Keep private implementations and unpublished measurements in ip-blocks. Keep generator contracts, orchestration, redistributable examples and public tests in ip-nirmaan. Use a private integration job for the combined system. Review disclosure before publishing catalog data. Split core, VIP or SDK repositories only when they need independent versioning.

## 2. Delivery sequence

Work proceeds by exit tests. A stalled board or physical flow should not prevent a simulation experiment. A simulation pass cannot close the board or physical gate.

| ID | Depends on | Deliverable | Exit test |
|---|---|---|---|
| G0 | Existing block records | Catalog and evidence importer | Inventory every local block, distinguish unsupported sizes and reproduce one recorded check |
| G1 | G0 | Typed configuration, resolver and emitters | Two clean builds match byte for byte. Invalid inputs produce no partial design |
| S0 | G1 | Configurable control subsystem | Boot both existing cores in separate builds and pass register, error and IRQ tests |
| F1 | G1 | AXI4 fabric and protocol monitors | Two requesters reach two targets under randomized stalls with exact response accounting |
| S1 | S0, F1 | Two-clock MCU with DMA | UART transcript and memory checksums match simulation and FPGA. Archive a separate ASIC layout report |
| C0 | G1 | CPU generator contracts and reference harness | Replay a known program and detect an intentionally incorrect retirement trace |
| E1 | C0, S0 | Generated in-order RV32 core | Boot the same application on E1 and a reference core with matching observable results |
| P0 | C0 | Minimal out-of-order RV64 prototype | Demonstrate younger independent execution, ordered retirement and recovery |
| P1 | P0, F1 | Cached dual-issue RV64 tile | Differential regression, interrupts and DMA ownership tests pass on the integrated tile |
| U1 | P1 | Supervisor platform | Boot one hart to a Linux shell and run memory, timer and device tests |
| U2 | P1, F1 | Two coherent harts | Pass coherence invariants, memory-model tests and interprocessor interrupt tests |
| X1 | U1, U2 | Wide application processor and cluster | Boot SMP Linux, run stress and justify widening against P1 at matched constraints |
| N1 | U2 | Scalable coherent fabric | Compare crossbar and mesh on the same workload and demonstrate forward progress |

The first hardware release follows G0, G1, S0, F1 and S1. Run C0 alongside S0. P0 does not depend on an FPGA or a finished E1. Keep U1 and U2 independently testable before combining them.

## 3. Generator architecture

Start with Python for elaboration and synthesizable SystemVerilog for new datapaths. Wrap existing Verilog intact. Use parameterized modules for local widths and depths. Use structural generation for topology, replication, arbitration, clock domains and optional features. Use reviewed source templates for complex logic and keep generated files disposable.

### From configuration to release

1. **Parse.** Accept versioned YAML or JSON. Reject duplicate keys, unknown fields, implicit units, incompatible schema versions and unpinned component versions in release mode.
2. **Resolve.** Expand a named preset plus explicit overrides. Resolve module dependencies and record every default, derived value and source revision in a lockfile.
3. **Elaborate.** Construct a typed intermediate representation (IR) of instances, ports, clocks, resets, memory regions, initiators, targets, interrupt routes, DMA requests and power domains. Give every node a stable path.
4. **Validate.** Check address reachability per initiator, protocol features, widths, ID capacity, clock crossings, reset release, privilege, pin conflicts and interrupt numbering. Require explicit adapters for lossy conversions.
5. **Emit.** Generate RTL wrappers, file lists, constraints, C headers, linker scripts, device trees when applicable, device models, test plans, documentation and machine-readable connectivity.
6. **Check.** Run independent monitors and software tests. Compare elaborated connectivity against the approved intent. Mutate one route, one IRQ and one register field to ensure the checks can fail.
7. **Package.** Save input, expanded IR, lockfile, artifact hashes, tool versions, seeds, logs and evidence by configuration. Separate timestamps and host paths from deterministic outputs.

Integrate through existing registries and company data. Keep the orchestrator protocol independent. New tool integrations start as `CONTRACT_ONLY`. Preserve the existing Nirmaan and VeriTriage import boundary. Prove that adding a sample peripheral requires no orchestrator edit.

### Component contract

| Record | Required data |
|---|---|
| Identity | Name, revision, source digest, license, owner, maturity by configuration |
| Parameters | Type, unit, legal range, default, dependencies, derived quantities and invalid examples |
| Ports | Role, protocol version and subset, data and address widths, ordering, IDs, burst limits, byte enables and errors |
| Domains | Clock, reset polarity, release sequence, crossing primitive, retention and isolation requirements |
| Software | Registers, access policy, reset values, side effects, IRQ sense, DMA direction, compatible driver and ABI |
| Implementation | RTL files, dependency order, memory macro contract, timing constraints, test mode and target restrictions |
| Evidence | Configuration key, claim, expected result, command, inputs, observed result, exclusions and report digest |

### First configuration fixture

Proposed input for S0. The preset supplies the pinned CPU adapter, ROM, SRAM, reset vector and one 32-bit AXI4-Lite control port. The example describes the peripheral window only. It becomes executable when G1 lands.

```yaml
schema: 1
preset: mcu32-sim
cpu: picorv32
clocks:
  sys: {hz: 25000000}
control:
  clock: sys
  base: 0x40000000
  size: 0x10000
  slot_bytes: 4096
  bridge: {kind: axil_to_apb, timeout_cycles: 256}
  decoder: {kind: apb_decoder, timeout_cycles: 0}
  devices:
    - {name: uart0, kind: apb_uart, slot: 0, irq: 1}
    - {name: timer0, kind: apb_timer, slot: 1, irq: 2}
    - {name: gpio0, kind: apb_gpio, slot: 2, irq: 3}
    - {name: intc0, kind: apb_intc, slot: 3, output: cpu_irq}
```

Expected timer base is `0x40001000`. Route IRQ 2 through the controller to the selected CPU adapter. Decode a hole at `0x40004000` as an APB error and return SLVERR through this bridge. Move the timer to slot 5 and confirm that RTL decode, C header, simulation model and manual all move to `0x40005000`. A fixed independent test must still reject accidental aliasing at the old address.

Second fixture selects SERV, adds UART1 in slot 4 on IRQ 4 and retains the timer in slot 1. Compile both from clean directories. Negative fixtures duplicate slot 1, reuse IRQ 2, select slot 16, remove the clock and request a missing CPU. Each diagnostic must name the offending path and value.

### Generator portfolio

| Generator | Inputs that change hardware | Primary output |
|---|---|---|
| Primitive | Width, depth, ports, arbitration, reset and latency | FIFO, RAM, synchronizer, pipeline and arbiter instances |
| Register and device | Register semantics, FIFO policy, pin count, IRQ and DMA options | Peripheral shell, register RTL, C API and tests |
| Core | ISA, privilege, pipeline family, execution resources, recovery and queues | CPU RTL, trace adapter, counters and ISA test manifest |
| Memory | Banks, ways, sets, line size, ports, replacement, ECC and miss capacity | Scratchpad, cache, controller, memory wrappers and initialization |
| Fabric and bridge | Endpoint graph, routes, ID allocation, protocol subsets, widths and domains | Switches, adapters, assertions and path report |
| Tile and cluster | Hart list, private caches, interrupt contexts and sharing policy | Tiles, coherent agents, shared cache and debug wiring |
| Platform | Memory map, boot flow, board pins, clocks, power states and external IP | SoC top, BSP, boot image recipe, device tree and constraints |
| Verification | Supported features, requirements and fault model | Agents, coverage bins, reference hooks, formal harnesses and regression matrix |
| Implementation | Technology, libraries, macros, corners, scan domains and floorplan | FPGA project or ASIC scripts, reports and reproducibility manifest |

## 4. RISC-V core generator

Use separate in-order and out-of-order backends behind the same architectural interface. Share decode descriptions, immediate extraction, integer operations, CSR definitions, memory attributes, trace records and tests where semantics match. Avoid a single pipeline with switches for every combination.

### Series and initial presets

| Series | First preset | Growth path | Qualification workload |
|---|---|---|---|
| Reference | PicoRV32 and SERV adapters | Preserve RV32I regression fixtures and core-specific IRQ entry | Existing bare-metal driver tests |
| E, embedded | E0 minimal RV32I, single issue, local memory | E1 five-stage RV32IMC, M-mode, optional U-mode, PMP and tightly coupled memory | Timer ISR, UART, watchdog and DMA |
| R, real time | R1 derived from E1 with separate instruction and data scratchpads | R2 predictable arbitration, ECC, optional lockstep and fault reporting | Bound interrupt latency under stated traffic and wait assumptions |
| P, performance | P0 RV64I out-of-order prototype | P1 RV64IMAC plus Zicsr and Zifencei, caches and predictor | Dependency chains, branch recovery, atomics and firmware |
| A, application | A1 adds S/U modes, Sv39 and supervisor interrupts to P1 | A2 adds F/D and a coherent dual-hart option | Single-hart Linux first, then SMP |
| X, wide issue | X1 RV64GC, up to four-wide, larger queues and predictors | X2 clustered execution only after contention and wire-delay measurements | Matched P1 and A1 benchmarks with area and power estimates |
| V, vector extension option | V1 integer vector execution research attached to A or X | Add mask, tail, restart, memory and floating-point behavior incrementally | Compare element results, exceptions and restart state to an independent model |

R1 branches from E1. A1 implements U1. A2 combines U1 and U2. V1 is an extension track, with no full V claim until all required behavior passes. R2 requires its own safety assessment before any safety claim.

### Core generation rules

- Maintain an ISA manifest per preset with XLEN, extensions and versions, privilege modes, CSRs, reset PC, traps, supported alignments, endianness and physical address width. Derive compiler flags, ABI, instruction legality and reference settings together.
- Generate decode tables with collision checks and illegal-instruction tests. Keep the architectural oracle independent of generated decode logic. Preserve original instruction bits across compressed expansion.
- Generate bypass, wakeup, dispatch and retirement wiring from a resource table recording operand count, port use, initiation interval, result latency and exception behavior. Reject any operation with no execution path.
- Check register capacity, allocation bandwidth, queue wrap arithmetic, checkpoint capacity, memory port conflicts and writeback arbitration. Reject a widening that cannot stall or buffer excess completions.
- Pin debug halt, single step, trap, interrupt and reset precedence in a cycle-level table. Define separate trace events for operations that trap without retiring.
- Start with named presets. Admit a new independent parameter only after two distinct legal values, a boundary case and an invalid case have tests.

### Out-of-order design points

| Resource | P0 first target | P1 target | X1 exploration |
|---|---|---|---|
| Fetch, decode, dispatch, issue, retire | 2 each | 2 each | Up to 4 each |
| Reorder buffer (ROB) | 16 | 32 | 128 |
| Integer physical registers including x0 | 48 | 64 | 160 |
| Integer issue entries | 8 | 16 | 32, compare split queues |
| Load and store queue entries | 4 each | 8 each | 32 each |
| Execution | Two integer lanes, one shared branch path, one LSU, two total issues | Add multiply and divide | Compare extra load and branch ports |
| Prediction | Static fall-through | Gshare, BTB and return stack | Compare TAGE against Gshare |
| L1 instruction and data | Uncached test memory | 16 KiB each | 32 KiB each |

#### P0 build order and mandatory checks

1. **Trace first.** Add a 64-bit linker script, startup, memory model and executable loader. Compare a single-instruction trace, then an intentionally broken trace. Use two ordered trace lanes from day one.
2. **Rename.** Implement speculative and committed maps, a free list and physical register readiness. Keep x0 immutable. Forward a first-lane destination to the second lane on a same-cycle dependency. Test two writes to one logical register.
3. **ROB.** Allocate in program order, tag completions by generation and retire only a ready contiguous prefix. Release the stale mapping at retirement. Test full, empty, wrap, simultaneous allocate and free, and stale completions after flush.
4. **Schedule.** Start with oldest-ready selection. Stall an older load, execute a younger independent add and hold a dependent add until the load completes. Record execution and retirement cycles separately.
5. **Recover.** First flush all speculative state and restart from committed state when a mispredicted branch reaches the head. Then experiment with earlier checkpoint recovery. Invalidate killed responses and restore free-list ownership.
6. **Memory.** Begin with ordered memory issue, one outstanding access and no speculative device reads. Stores become externally visible only when irrevocable. Resolve potentially faulting writes before successful retirement. Define the bus fault contract for devices with side effects.
7. **Precise state.** Inject bad instructions, access faults and a branch squash in overlapping cycles. An older trap suppresses all younger writes, including a second retirement lane. Interrupts occur at a defined architectural boundary.
8. **Expand.** Add forwarding with byte masks, address disambiguation, replay, nonblocking misses and predictor checkpoints one at a time. Retain the conservative preset for comparison.

**P0 exit trace.** a delayed load to x5, independent add to x6, dependent add using x5, taken branch and wrong-path MMIO store. Require early x6 execution, correct x5 consumption, ordered retirement, correct branch target and zero peripheral writes. Repeat across ROB wrap with random response delays.

## 5. Uncore and memory generators

Here the uncore includes everything outside a hart's execution pipeline that serves memory, communication, control or observability. Each row defines separately configurable logic and a failure that must be tested.

| Area | Build sequence | Decisive test |
|---|---|---|
| Local memory | Boot ROM, SRAM, 1R1W wrappers, bank selection, byte enables, scratchpads and macro substitution | Read-during-write policy, masks, initialization and macro equivalence |
| Integrity | Parity, SECDED, scrubber, error injection and first-error registers | Correct single-bit errors, report double-bit errors and retain address and syndrome |
| L1 | Blocking I-cache, write-through D-cache, write-back option, refill and eviction | Dirty victim followed by refill failure, self-modifying code and FENCE.I |
| Nonblocking cache | Miss status holding registers, miss merge, refill buffers and writeback queue | Same-line merges, full queues, late refill after invalidation |
| Shared memory | Banked L2, directory, optional last-level cache and performance counters | Conflicting lines, writeback pressure, fair access and data conservation |
| Translation | ITLB, DTLB, shared walker, Sv39, ASIDs, PMP and physical memory attributes | Superpages, permission faults, invalid PTEs and SFENCE.VMA during a walk |
| DMA | Existing single-channel DMA, descriptor rings, multiple channels and scatter-gather | Descriptor error, partial transfer, abort, channel fairness and interrupt ordering |
| I/O translation | Device contexts and IOMMU after the basic DMA path | Invalid mappings, context invalidation, fault reporting and isolation between devices |
| Interrupts | Local timer and software interrupts, legacy PLIC option, then APLIC and per-hart IMSIC | Priority ties, pending while masked, claim/complete and MSI routing across harts |
| Debug and trace | Existing JTAG transport, DTM, Debug Module, triggers, trace FIFO and system bus access | Halt, resume, step, reset and trace overflow with multiple harts |
| Reliability | Bus error unit, watchdog, fault aggregator and reset-cause log | Concurrent faults preserve the first record and report overflow |
| Clocks and power | Clock enables, reset sequencer, clock-domain crossings, isolation and retention | Independent domain reset during traffic, wakeup and retained state |
| External memory | SRAM controller, SDRAM experiments, licensed DDR controller and PHY adapters when available | Calibration failure, refresh stalls, backpressure and memory stress |

### Coherence and clusters

Start with two harts, private blocking data caches, a single directory and an uncached device region. Define MSI stable and transient states, message ownership, acknowledgements, eviction and retry rules before RTL. Model a tiny finite system with two agents and two lines. Check single-writer or multiple-reader ownership, latest-data visibility and progress under explicit fairness assumptions.

Add LR/SC reservation invalidation and AMO serialization. Run RISC-V memory-model litmus tests including store buffering, message passing and fences. Compare allowed outcomes against a pinned model. A single sequential reference trace cannot establish multicore ordering.

Keep initial DMA noncoherent with explicit buffer ownership, clean and invalidate operations or uncached buffers. Add coherent DMA only after the agent participates in probes and passes dirty-line races. Scale to four harts, bank the directory and measure traffic before introducing a mesh.

## 6. Fabric, protocols and bridges

Generate routes from the permitted initiator-to-target matrix. Produce a report of reachable and blocked regions, allowed widths, clock boundaries and accumulated buffering. Each adapter declares accepted transactions and behavior on unsupported requests.

| Stage | Block or adapter | Contract to implement and test |
|---|---|---|
| S0 | AXI4-Lite decoder, arbiter, interconnect and APB4 decoder | Independent read and write progress, AW/W skew, sparse slots and byte strobes |
| S0 | AXI4-Lite to APB4 | One timeout owner, APB wait states, SLVERR propagation and reset after timeout |
| S1 | AXI4 to AXI4-Lite | Split eligible register bursts, preserve IDs, aggregate errors and reject unsafe side effects |
| F1 | AXI4 decoder, arbiter and crossbar | Per-ID ordering, write-data routing, outstanding limits, burst boundaries and default responder |
| F1 | AXI4 register slice, skid buffer, ID remapper and outstanding limiter | No combinational ready loop, no dropped beats, safe ID reuse after final response |
| F1 | AXI4 width converter and burst splitter | Narrow and unaligned lanes, WSTRB, LAST, 4 KiB boundaries and response merging |
| S1 | AXI4-Lite, APB and AXI4 asynchronous bridges | Payload stability, FIFO reset, independent clocks and a documented drain or abort policy |
| P1 | AXI4-Stream switch, FIFO, packet width converter and DMA adapter | Packet boundaries, TKEEP, TLAST, backpressure and arbitration |
| P1 | AHB-Lite to APB and AHB-Lite to AXI4-Lite | Pipelined address and data phases, wait states and error response timing |
| P1 | AXI4 to TileLink and TileLink to AXI4 | Begin with a documented uncached subset. Track source IDs, masks, ordering and error semantics independently in each direction |
| U2 | TileLink coherent agents or a documented internal coherence protocol | Acquire, probe, release, grant acknowledgement and forward progress. Keep coherent traffic off uncached adapters |
| N1 | Packetizer, router, virtual channels, credits and topology generator | Deadlock analysis, credit conservation, destination fairness and saturation curves |

For the proposed AXI4-to-TileLink policy, map denied reads and writes to DECERR, corrupt read data without denial to SLVERR, and success to OKAY. Give denial priority when both flags appear. Test all legal combinations against the selected endpoint contract. Do not infer the reverse mapping mechanically. Document information lost on APB paths.

For every fabric, inject a stuck target. A timeout must quarantine or drain late responses before ID reuse. Report ambiguous write completion to software. Never automatically retry a side-effecting write. Add weighted arbitration, QoS, bandwidth counters and per-initiator access controls after baseline correctness.

## 7. Reusable blocks and peripheral generators

Use these 35 logical names as catalog targets. Resolve them against authorized implementations during import. Preserve per-size exclusions. The catalog should answer which exact configuration has a driver, which was simulated, which has a proof and which reached layout.

| Family | Starting modules | Next variants |
|---|---|---|
| Clock and reset | `bit_sync`, `pulse_sync`, `handshake_sync`, `reset_sync`, `clock_gate` | Event counter, reset controller, glitch-free clock selection with technology cells |
| Buffer and memory | `sync_fifo`, `async_fifo`, `skid_buffer`, `ram_1r1w` | Elastic pipeline, packet FIFO, dual-port wrappers, banked scratchpad |
| Arbitration | `fixed_arbiter`, `rr_arbiter`, `wrr_arbiter` | Age-based grants, starvation counters and programmable weights |
| Control fabric | `apb_regs`, `apb_decoder`, `apb_cdc`, `axil_regs`, `axil_decoder`, `axil_arbiter`, `axil_cdc`, `axil_interconnect` | Sparse maps, per-master windows and fault reporting |
| Bridges | `axil_to_apb`, `axi_to_axil` | Protocol matrix in section 6 |
| Control devices | `apb_gpio`, `apb_timer`, `apb_watchdog`, `apb_intc`, `apb_crc` | Pin mux, capture and compare, PWM, RTC and event routing |
| Serial I/O | `apb_uart`, `apb_spi`, `apb_i2c` | Multi-instance pin routing, FIFO thresholds, I2S and CAN controller options |
| Data movement | `axi_dma`, `axi_ram`, `axil_flash` | Multiple DMA channels, SRAM macro integration and boot flash variants |
| Debug | `jtag_tap`, `jtag_axil` | Transport adapter, debug registers and trace export |

Later evaluate SD/eMMC, Ethernet MAC, USB digital controller and PCIe endpoint integration against actual board needs. Track controller, PHY, vendor model, licensing and compliance work separately. Defer custom analog PHYs and advanced process targets until resources and interfaces are secured.

## 8. Reference systems and software

### S0 control subsystem

Generate one clock, a CPU adapter, local ROM and RAM, AXI4-Lite to APB, UART, GPIO, timer and interrupt controller. Test reset values, partial writes, FIFO overflow, simultaneous IRQs and holes. Compare the generated map against an independent expected-address fixture. Prove the core cannot reach a debug-only region through its ordinary control port.

### S1 two-clock microcontroller

Keep CPU, SRAM and DMA in the system domain. Place serial peripherals on a second clock behind a qualified crossing. Keep DMA control locally reachable. Route its memory port to SRAM and its device accesses through the register bridge with single-beat, fixed-address transfers where required. Check that the chosen DMA actually supports the requested mode before generation. Provide an explicit request and acknowledgement crossing for paced I/O. A bus crossing alone does not synchronize sideband pulses.

1. Reset into ROM, initialize stack and RAM, identify the generated build and print it on UART.
2. Copy a known buffer through DMA. Check every byte and a software checksum. Inject a bad descriptor and observe a bounded error.
3. Exercise GPIO, SPI loopback and I2C against simulated peers, then a recorded board fixture. Trigger a timer interrupt during DMA.
4. Stop feeding the watchdog, reboot and read the cause. Reset the peripheral domain during a transfer and test documented recovery.
5. Repeat with two clock ratios and adverse phase offsets. Preserve the boot log, waveform on failure, board revision, constraints and image digest.

### P1, A1 and X1 systems

- **P1 development tile.** Give RV64 a 64-bit memory path and explicit 32-bit MMIO adapter. Validate access width, upper lanes and side-effecting registers. Run bare-metal interrupt tests, uncached DMA and cache-maintenance tests.
- **A1 Linux platform.** Generate a device tree for RAM, console, timer, interrupt controller and reserved regions. Pin boot ROM, supervisor firmware, kernel, initramfs and toolchain. Boot to shell, run user-mode page-fault tests and confirm console and timer operation.
- **X1 cluster.** Enumerate harts, boot secondary CPUs, exercise IPIs, TLB shootdown, scheduler migration, shared memory and simultaneous I/O. Compare the same image on two and four harts.

Each preset ships a board support package with startup, linker script, headers, drivers, example firmware, build recipe and expected output. Reuse drivers across targets. Keep target-specific interrupt entry, UART clock and memory placement in generated platform data.

## 9. Verification IP and evidence

Create passive monitors before active traffic generators. Define transaction records once for AXI4, AXI4-Lite, APB, TileLink, streams and the CPU retirement interface. Keep RTL and expected-result logic independently authored. Use the existing engineering graph to connect requirements to tests and real runs.

| Check | Required evidence | Example failure the suite must detect |
|---|---|---|
| Generator | Schema tests, deterministic regeneration, elaboration and structural diff | An override silently disappears |
| Protocol VIP | Initiator and target agents, assertions, scoreboard and coverage | AW and W accepted in different cycles are paired incorrectly |
| CPU | Architectural tests, constrained programs, trap checks and differential log | A killed instruction writes a register |
| Formal | Assumptions, reachable covers, proof status, depth and counterexample | The environment makes the property vacuous |
| CDC and reset | Crossing inventory, synchronizer structure, Gray-code checks and reset simulations | A stale completion survives reset |
| Coverage | Planned bins, hits, exclusions with reasons and mutation outcomes | Error paths remain unreachable despite a high aggregate score |
| Software | Driver execution against RTL, exact ELF and device transcript | Header and decoder disagree on a register |
| Performance | Workload digest, compiler options, cycle counts, counters and constraints | A faster preset silently does less work |

### CPU reference harness

Pin [Spike](https://github.com/riscv-software-src/riscv-isa-sim) and the [RISC-V architectural tests](https://github.com/riscv/riscv-arch-test) alongside the selected ISA and privileged specification revisions. Treat architectural tests as one layer. Start a new RTL preset with a small directed program before randomized instruction streams.

For every architectural event record hart, sequence, PC, instruction, privilege, next PC, destination and value, memory address and byte mask, store data, CSR effects and trap details. Compare lanes in age order. Feed both models the same external interrupt schedule at architectural boundaries and replay device reads exactly once. Document nondeterministic counters individually. Stop at the first unexplained mismatch and store the seed, minimized program, recent trace, build lock and waveform.

### Configuration coverage and CI

- **Each change:** schema and negative cases, deterministic output, lint, small simulations, affected unit proofs and the smallest dependent integration preset.
- **Nightly:** every named simulation preset, randomized backpressure, clock ratios, instruction streams and pairwise combinations of legal parameters. Add explicit high-risk crosses such as flush plus ROB wrap plus late memory response.
- **Release:** rerun each advertised configuration at its claimed level. Run architecture tests, firmware, formal, synthesis and target-specific implementation checks. Archive skipped and inconclusive results with reasons.
- **Continuous measurements:** record IPC, cycles, branch misses per thousand instructions, queue stalls, cache miss rate, bus utilization, latency percentiles, area and timing slack. Compare like toolchains, inputs and corners. Set regression limits after obtaining a stable baseline.

For functional coverage preserve Level 0, Level 1, Level 2, Level 3, Misc and Overall in that order. Publish total, covered, uncovered and excluded counts. Show zero applicable points as N/A. Keep unsupported combinations separate from uncovered ones.

## 10. FPGA, ASIC and release gates

| Gate | Work product | Condition to claim it |
|---|---|---|
| Generated | Immutable configuration and source bundle | Two clean builds agree, expected interfaces elaborate and invalid settings fail |
| Functionally checked | Test matrix, architectural logs and coverage | All required tests pass and every uncovered requirement has an explicit disposition |
| Formally checked | Property inventory and assumptions | State which properties are proven, bounded, inconclusive or excluded |
| Synthesized | Technology netlist, constraints and timing reports | Check equivalence, unconstrained endpoints, setup, hold and memory mapping |
| FPGA demonstrated | Bitstream, board identity and test log | Cold boot, external loopback, reset and repeated workload on the named board |
| Layout checked | Routed database, extraction and physical reports | Meet declared corners, DRC, LVS, antenna, connectivity and post-route equivalence criteria |
| Silicon demonstrated | Identified silicon and lab results | Repeat the named workload on physical samples and publish operating limits |

Track gates separately by configuration and target. Never promote evidence from a small RAM to a larger macro, from one queue depth to every depth, or from one FPGA to an ASIC.

For the first physical experiment use the existing SKY130 flow on the smallest control subsystem. Establish floorplan, SRAM availability, pin plan, clocks, power grid and routing budget before scaling. Record pre-layout estimates separately from extracted timing. Use activity traces for power estimates and name the workload.

Plan scan chains by clock domain, test-mode constraints, lockup handling, fault simulation and memory BIST. Preserve functional equivalence with scan disabled. Document untestable faults and macro exclusions. Treat shuttle submission as a separate decision requiring foundry-specific checks, packaging, pad ring, board plan, budget and lab ownership.

## 11. First implementation backlog

These are work packages for future pull requests. Start with the first unchecked item whose dependencies are satisfied.

- [x] **G0.1, platform and DV.** Build the read-only synthetic catalog reader using [catalog-cases.json](docs/technical-roadmap/catalog-cases.json). Match the 64-word RAM fixture, report 128 words as unknown and 256 as excluded. Check all six queries without private RTL.
- [x] **G0.2, IP owners.** Reconcile the 35 catalog targets with available blocks, starting with a FIFO, UART and RAM. Report missing metadata, unsupported parameters and missing evidence without changing RTL.
- [x] **G1.1, platform.** Commit the two S0 fixtures and negative cases. Validate before writing files. Snapshot the resolved IR.
- [x] **G1.2, platform and firmware.** Emit the timer address, IRQ constants, C header, integration table and decode wrapper. Run the relocation test.
- [x] **S0.1, integration.** Connect PicoRV32, boot firmware and test UART, timer, GPIO and holes. Repeat on SERV without a hand-edited wrapper.
- [x] **F1.1, DV.** Build a passive AXI4 checker and scoreboard. Detect dropped final beats, swapped responses and premature ID reuse under stalls.
- [x] **F1.2, fabric.** Implement decoder, arbiter and 2-by-2 crossbar in that order. Include a slow target and simultaneous independent traffic.
- [x] **C0.1, CPU and DV.** Freeze the trace schema and RV64 program loader. Prove that the comparison harness rejects a wrong register value, a missing event and a wrong-path store.
- [x] **P0.1, CPU.** Generate and test rename, free list and ROB at two sizes. Integrate the delayed-load demonstration before speculative optimization.
- [ ] **S1.1, integration and physical design.** Close the two-clock DMA example in simulation, then produce independent board and layout records.

State on 2027-01-02. The hardware is in the private repository. Everything below was checked in simulation and by proofs, most of them for a limited number of cycles. Nothing has been signed off by a person, and nothing has run on a board or in silicon.

| Task | State |
|---|---|
| S1.1 | The two-clock DMA example is closed in simulation. The board record (S1.2) is open |
| S1.3 | The logic of the microcontroller has a layout in SkyWater 130 nm with no violation in DRC, LVS or antennas, and timing met at nine corners with extracted wires. The netlist is proven equal to the RTL in steps, flip-flop by flip-flop, and boots the program. ROM and RAM are outside: the public macros have timing for one corner only, and there is no ROM macro. So it is not a finished chip, and it has no scan chain |
| B1.2, B1.3 | A width converter from 64 to 32 bits, and a fence for clock domains that are reset on their own |
| E1.1, E1.2 | RV32I and RV32IMC cores. The second runs the firmware of the microcontroller with the same output as PicoRV32 |
| P0.1, P0.2 | An out-of-order RV64I core that retires two instructions a cycle, with the exit test of section 4 |
| P1.1, P1.2 | The same core with M, A, C, prediction and two caches. It runs that firmware too, with DMA, and refuses 64-bit access to 32-bit registers |
| R1.1 | E1 with two scratchpads and a proven bound on interrupt latency. Without a bound on external waits none is claimed |
| U2.1 | A model of a directory for two agents, with every reachable state checked. RTL is U2.2 |
| U2.2 | Two, three and four harts with coherent first-level caches and a hub. Litmus tests, dirty eviction, LR/SC and interrupts between harts pass, and 13 planted bugs are all noticed, stale data among them. The cache is checked for 21 clock cycles and the hub for 20, not without limit. The memory order of the cores is tested, not proven. Linux on these harts is X1.1. A later review found a real bug in this core, a false trap of one cache instruction (`cbo.inval`) in supervisor and user mode, which these tests had missed. It is corrected, and every result was made again |
| R2.1 | An experiment: that tile with a second core in lockstep and memories that correct one bit. Every flip-flop of a core had a fault; none gave a wrong result unreported. The faults it cannot see are listed. No safety level follows |
| U1.1 | Translation of addresses (Sv39) with a page walker. The core of U1.2 uses it |
| U1.2 | The core with supervisor mode and Sv39 boots OpenSBI 1.10 and Linux 6.12 on one hart in simulation. Ten tests from user space pass, among them user faults, timers and the serial port. With a wrong interrupt number in the device tree the boot does not get through, as the task asks. No driver of ours is in this Linux |
| B1.1 | Adapters between AXI4 and TileLink's uncached level (TL-UL) in both directions, written from the public specification. Errors, masks and IDs have a result each, and the planted SLVERR on a denied read is caught. One direction is proven without a limit in time at three sizes, the other for 10 clock cycles. Not tried with a TileLink device of somebody else |
| X1.1 | OpenSBI and an unchanged Linux 6.12 boot on two and on four of these harts in simulation, twice each. Sixteen tests from user space pass, among them litmus tests, broken reservations, page rights taken away under another hart, and device interrupts on every hart. The same image on QEMU is the reference. Of 12 planted bugs 11 are reported and one only stands still. Four issue lanes against two, with the same program, compiler flags, caches and queues: 1.13 times fewer cycles, a clock of 56 against 65 MHz and 1.39 times the area before layout, so widening this core is not justified. Different compiler flags are refused. Linux does not run on the wide core |
| N1.1 | A router with credits, used as a crossbar and as a mesh with the same traffic. Credits are proven to be kept for one router in four sizes, and a node that withholds one is reported at once. Up to 16 nodes the crossbar is smaller and needs fewer cycles. Before layout, so without the wires that count against it. No other block uses the network yet |
| V1.1 | Research: an integer vector unit with 128-bit registers that stands alone, for a part of the V extension. Masks, tails, faults and restarts agree with Spike in 245,000 random instructions, and a changed masked-off element is refused. It is connected to no core and has no proofs |

### Decisions to record before expanding scope

| Decision point | Proposed default | Evidence that would change it |
|---|---|---|
| Hardware generation language | Python structural elaboration and SystemVerilog | Prototype shows an alternative improves correctness or tool portability on the same fixtures |
| Initial fabric | AXI4-Lite control and AXI4 data | A target integration needs TileLink as the native interface |
| First hardware target | Small existing RV32 core and available FPGA | Board resources, RAM or pin constraints require a smaller preset |
| First coherence design | Two-hart directory MSI | A measured workload or integration contract justifies extra states |
| Wider core | Stabilize P1 before X1 | Matched traces identify front-end or issue width as the limiting factor |

### Release record template

Copy this table into the implementation milestone's evidence record. Link durable artifacts and avoid embedding private logs in public documentation.

| Field | Value to supply |
|---|---|
| Outcome and owner | Roadmap ID, reserved milestone, responsible engineer |
| Reproduction | Preset, overrides, lock digest, revisions, exact command and seed |
| Scope | Supported interfaces, sizes, ISA, target and explicitly unsupported cases |
| Evidence | Requirement IDs, report locations, measured results and open failures |
| Decision | Accepted configuration, limitations, next test and rollback revision |

**First review question.** Can a second engineer move the timer, switch processor and regenerate a booting system without editing RTL, drivers or tests by hand? That is the first useful measure of the generator.
