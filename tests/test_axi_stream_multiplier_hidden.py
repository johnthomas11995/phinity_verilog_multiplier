import cocotb
from cocotb.clock import Clock
from cocotb.triggers import RisingEdge, Timer

@cocotb.test()
async def test_multiplier(dut):
    clock = Clock(dut.clk, 10, unit="ns")
    cocotb.start_soon(clock.start())

    # Reset
    dut.rst_n.value = 0
    dut.s_axis_tvalid.value = 0
    dut.s_axis_tdata.value = 0
    dut.m_axis_tready.value = 1
    await RisingEdge(dut.clk)
    dut.rst_n.value = 1
    await RisingEdge(dut.clk)

    # Drive operands: a=5, b=3 via s_axis_tdata [15:8]=b, [7:0]=a
    dut.s_axis_tvalid.value = 1
    dut.s_axis_tdata.value = (3 << 8) | 5  # b=3, a=5
    dut.m_axis_tready.value = 1

    # Wait for handshake (s_valid && s_ready)
    await RisingEdge(dut.clk)
    while not (dut.s_axis_tvalid.value and dut.s_axis_tready.value):
        await RisingEdge(dut.clk)

    # Deassert valid after transfer
    dut.s_axis_tvalid.value = 0

    # Wait for output handshake (m_valid && m_ready)
    await RisingEdge(dut.clk)
    while not (dut.m_axis_tvalid.value and dut.m_axis_tready.value):
        await RisingEdge(dut.clk)

    await Timer(1, "ns")
    assert dut.m_axis_tdata.value == 15, f"Expected 5*3=15, got {dut.m_axis_tdata.value.integer}"

# Pytest wrapper
def test_axi_stream_multiplier_hidden_runner():
    import os
    from pathlib import Path
    from cocotb_tools.runner import get_runner

    sim = os.getenv("SIM", "icarus")
    proj_path = Path(__file__).resolve().parent.parent

    sources = [proj_path / "sources/axi_stream_multiplier.sv"]

    runner = get_runner(sim)
    runner.build(
        sources=sources,
        hdl_toplevel="axi_stream_multiplier",
        always=True,
    )
    runner.test(
        hdl_toplevel="axi_stream_multiplier",
        test_module="tests.test_axi_stream_multiplier_hidden",
    )
