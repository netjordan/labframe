"""Example parametrised regulation sweep."""

from __future__ import annotations

import pytest


@pytest.mark.parametrize("setpoint", [5.0, 9.0, 12.0])
@pytest.mark.requires_instrument("dut_supply", "multimeter")
def test_regulation_sweep(dut_supply, multimeter, data_collector, setpoint: float) -> None:
    dut_supply.set_voltage(1, setpoint)
    dut_supply.set_current_limit(1, 2.0)
    dut_supply.enable_output(1)
    try:
        measured = multimeter.measure_dc_voltage()
        data_collector.record(setpoint=setpoint, measured_voltage=measured)
        assert setpoint * 0.95 <= measured <= setpoint * 1.05
    finally:
        dut_supply.disable_output(1)
