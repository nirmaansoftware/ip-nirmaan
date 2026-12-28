from cocotb_tools.runner import get_runner

sim = get_runner("icarus")
sim.build(sources=["counter.sv"], hdl_toplevel="counter", timescale=("1ns", "1ns"))
sim.test(hdl_toplevel="counter", test_module="test_counter")
