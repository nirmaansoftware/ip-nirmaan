# Differential CPU runs

Pin Spike, ISA extensions, privilege, ELF digest, reset vector, memory map, initial registers and seed. Start from the [C0 event contract](../architecture.md). Step in architectural order and compare two retirement lanes separately. Record trap events without advancing a retired instruction twice.

Sample device input once and replay the same value. Align interrupts at instruction boundaries. Treat counter exclusions as individually reviewed masks. Compare MMIO traffic independently of retirement. Stop on the earliest divergence and save the trace prefix, register delta, relevant memory, recent wave window and exact rerun command.

Require a missing event, changed destination value and wrong-path store to fail independently. Use memory-model litmus checks for concurrent harts. A sequential oracle alone cannot qualify multicore ordering.
