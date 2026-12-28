import cocotb
from cocotb.clock import Clock
from cocotb.triggers import FallingEdge


@cocotb.test()
async def counts_only_when_enabled(dut):
    cocotb.start_soon(Clock(dut.clk, 10, unit="ns").start())
    dut.rst_n.value = 0
    dut.en.value = 0
    await FallingEdge(dut.clk)
    dut.rst_n.value = 1

    model = 0
    for enable in [1, 1, 0, 1, 0, 0, 1]:
        dut.en.value = enable
        await FallingEdge(dut.clk)
        model = (model + enable) % 16
        assert int(dut.count.value) == model, f"count={int(dut.count.value)} model={model}"
    cocotb.log.info("final count %d", model)
