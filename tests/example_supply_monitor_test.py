"""Example supply-plus-DMM soak measurement."""

from __future__ import annotations

import time
from pathlib import Path

import pytest


@pytest.mark.requires_instrument("dut_supply", "multimeter")
@pytest.mark.parametrize("setpoint", [3.3, 5.0, 12.0])
def test_supply_voltage_hold(dut_supply, multimeter, data_collector, setpoint: float) -> None:
    dut_supply.set_voltage(1, setpoint)
    dut_supply.set_current_limit(1, 1.0)
    dut_supply.enable_output(1)
    try:
        for sample in range(5):
            measured = multimeter.measure_dc_voltage()
            reported_current = dut_supply.measure_current(1)
            data_collector.record(
                sample=sample,
                setpoint_v=setpoint,
                measured_v=measured,
                supply_current_a=reported_current,
            )
            assert setpoint * 0.97 <= measured <= setpoint * 1.03
            time.sleep(0.5)
        data_collector.to_csv(str(Path(f"results/supply_hold_{str(setpoint).replace('.', '_')}v.csv")))
    finally:
        dut_supply.disable_output(1)
