"""Example PSU characterisation workflow."""

from __future__ import annotations

from pathlib import Path

import pytest


@pytest.mark.requires_instrument("dut_supply", "dc_load", "multimeter")
def test_psu_load_sweep(dut_supply, dc_load, multimeter, data_collector) -> None:
    dut_supply.set_voltage(1, 12.0)
    dut_supply.set_current_limit(1, 2.0)
    dut_supply.enable_output(1)
    dc_load.set_mode("CC")
    dc_load.enable_input()
    try:
        for current in [x / 2 for x in range(0, 11)]:
            dc_load.set_current(current)
            load_voltage = dc_load.measure_voltage()
            load_current = dc_load.measure_current()
            dmm_voltage = multimeter.measure_dc_voltage()
            psu_current = dut_supply.measure_current(1)
            data_collector.record(
                set_current=current,
                load_voltage=load_voltage,
                load_current=load_current,
                dmm_voltage=dmm_voltage,
                psu_current=psu_current,
            )
            assert 11.4 <= dmm_voltage <= 12.6
        df = data_collector.to_dataframe()
        pout = float(df["load_voltage"].iloc[-1] * df["load_current"].iloc[-1])
        pin = float(12.0 * df["psu_current"].iloc[-1])
        efficiency = pout / pin if pin else 0.0
        assert efficiency > 0.85
        out = Path("results/psu_load_sweep.csv")
        data_collector.to_csv(str(out))
    finally:
        dc_load.disable_input()
        dut_supply.disable_output(1)
