# Architecture contracts for the first implementation slices

These are proposed decisions for the named fixtures. Reopen a decision when a measured constraint or protocol requirement changes. Record the old and new behavior, affected presets and regression tests.

## G0.1 and G0.2 | Catalog identity

Read [synthetic cases](catalog-cases.json). Construct each query from the first record's component, revision, parameters, target and claim. Replace the named fields with the query overrides. Compare all five fields exactly, ignoring object key order. Reject missing fields, duplicate keys, booleans in integer dimensions and conflicting records for one key. No nearest-size or latest-revision fallback.

| Lookup result | Meaning |
|---|---|
| match | Exactly one matching fixture record. Return its identifier without asserting the hardware passed |
| excluded | Matching record carries an explicit exclusion reason |
| unknown | No matching record. Preserve the requested key for diagnosis |

A production importer must additionally bind immutable report bytes, tool revision, configuration digest, command and outcome. Do not accept a fixture identifier as evidence. Public inventory tests may use synthetic components. Mark the private reconciliation pending until an authorized run has compared the real inventory.

## G1 and S0 | System intent and lowering

Treat JSON as canonical for the first implementation. YAML in the roadmap illustrates the same data. Reject unknown fields and duplicate object keys before normalization. Keep values in bytes, hertz and cycles. Sort objects for hashing and preserve array order where priority or wiring depends on it.

| Layer | Owns | Cannot change silently |
|---|---|---|
| User intent | CPU, clocks, device list, slots and routing | User overrides and input revision |
| Resolved IR | Stable instance path, source component revision, bus role, clock, reset, base, limit, IRQ owner | Address aliases, adapters, timeout policy |
| Target binding | Pin names, memory macros, frequency constraints and tool versions | Architectural register offsets and behavior |
| Generated products | RTL wrapper, header, integration table and tests | Source intent. Regenerate instead of hand editing |

Use half-open byte intervals. The control range is [0x40000000, 0x40010000). Compute base plus slot times 4096 using widened arithmetic. Reject overflow before truncating. Each device receives a local 12-bit byte address. The first preset reserves one controller output and routes device sources 1, 2 and 3 into it. The SERV adapter adds source 4. Treat adapter IRQ entry as CPU-specific.

| Change to the PicoRV32 fixture | Expected independent observation |
|---|---|
| Move timer0 from slot 1 to slot 5 | Base changes from 0x40001000 to 0x40005000. Old slot faults. GPIO stays fixed |
| Add a device in slot 1 | Reject overlapping region and name both instances |
| Assign GPIO IRQ 2 | Reject duplicate source and identify timer0 |
| Select slot 16 or -1 | Reject outside window before writing outputs |
| Remove sys or select an unknown CPU | Reject unresolved reference |
| Set both bridge and decoder timeout to zero | Reject unbounded waits for this preset |
| Stall beyond the bridge limit | Return SLVERR, isolate the late response and record uncertain write completion |

The SERV fixture maps UART1 at 0x40004000. A shared test that treats this as a hole in both presets is wrong. The decoder needs an explicit sparse-slot policy when a device moves. Reserve an unimplemented responder or generate a legal slot mapping.

## F1 and B1 | Transaction boundaries

Start the AXI4 experiment with a common clock, two initiators, two nonoverlapping targets, 32-bit aligned INCR transfers and a documented outstanding bound. Pin supported lengths, ID width and error response for unsupported requests in the implementation spec. Keep full-protocol claims out of this subset.

- Sample a channel only on a rising edge with VALID and READY. Hold payload stable under stall. Keep read and write tracking separate.
- Track write address order independently of accepted data. A target may stall W until AW is known. The monitor must handle data arriving first. Track source, local ID, sequence, destination and expected beat count.
- Permit legal reuse of a local AXI ID across multiple requests. Check ordered completion for matching IDs within a direction. Prevent reassignment of a live internal routing tag to another owner.
- For the TileLink adapter start with noncoherent single-beat operations. Record mask, source and operation. On the AXI-facing response apply the following proposed policy only to legal downstream messages.

| Operation | Downstream result | AXI response |
|---|---|---|
| Read | Data valid, no error | OKAY |
| Read | Corrupt data without denial | SLVERR |
| Read | Denied, including denied with corrupt data | DECERR |
| Write | Denied acknowledgement | DECERR |
| Write | Successful acknowledgement | OKAY |

Test the reverse adapter independently. Document how unavailable error detail is represented. Reject coherent requests on this boundary. Before widening or clock conversion, state the conservation invariant in bytes and transactions and define reset cancellation.

## C0 and P0 | Trace contract

For each architectural event capture hart, monotonic event index, retirement lane, cycle, PC, original instruction, next PC, privilege, trap cause, destination write, CSR changes and memory effects. Mark nonretiring traps separately. Maintain a separate execution log keyed by ROB generation and index so that early execution is observable even though retirement is ordered.

| Sequence | Stimulus | Observation |
|---|---|---|
| 0 | Delay a RAM load returning 7 into x5 | Issue accepted, completion withheld until independent add executes |
| 1 | ADDI x6, x0, 3 | Completes before the load, retires after it |
| 2 | ADD x7, x5, x6 | Waits for both operands, produces 10 |
| 3 | BEQ x7, x7, target | Redirects past the following store |
| Killed | Store x7 to a preloaded device address | Zero external requests and zero retire events for the store |
| 4 | At target, ADDI x8, x7, 1 | x8 becomes 11 |

Bound memory delay and fail on timeout. Initialize registers and device address in a separate prologue. Observe the physical device bus as well as the retirement log. Repeat near ROB wrap. Check that free, mapped and outstanding destination ownership reconcile after recovery. A differential pass alone does not demonstrate out-of-order execution.

## Later design decisions

Before a new family begins, pin the ISA and protocol revisions, legal presets, clock and reset behavior, software ABI, performance baseline and negative controls. For coherent systems include a message dependency graph, transient states, fairness assumptions and a small executable model. Before board work identify the board, memory budget, clock source, pin constraints and a fallback simulation job.
