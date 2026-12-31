# Milestone 96 - Execution traces

The harness that compares a generated CPU with a reference (technical roadmap C0.1),
before there is such a CPU. Design: `docs/TRACE.md`. Tests:
`tests/test_nirmaan_trace.py`.

**Two independent answers agree.** A program of 139 events with every size of load
and store, branches both ways and three traps runs on Spike and on a small model that
retires up to two instructions in a cycle. Twenty different spreads over the two
lanes all agree with Spike's log.

**Each error is refused by itself.** A missing event, a wrong register value and a
store on a wrong path each fail with a message that names the event. The store is
tested twice: when it retires, and when it only reaches the bus, where the trace
alone looks right.

**The loader refuses what it cannot run**: wrong width, wrong machine, cut off,
overlapping, or outside the memory.
