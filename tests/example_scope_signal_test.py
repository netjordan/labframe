"""Example scope and signal-generator integration test."""

from __future__ import annotations

from pathlib import Path

import pytest


@pytest.mark.requires_instrument("sig_gen", "oscilloscope")
def test_scope_measures_signal_generator(sig_gen, oscilloscope, data_collector) -> None:
    frequency_hz = 1_000.0
    amplitude_vpp = 2.0
    oscilloscope.enable_channel(1, True)
    oscilloscope.set_probe_ratio(1, 1)
    oscilloscope.set_coupling(1, "DC")
    oscilloscope.set_channel_scale(1, 0.5)
    oscilloscope.set_timebase(0.0002)
    oscilloscope.set_trigger(source=1, level=0.0, edge="POS")
    sig_gen.set_waveform(1, "SINE", frequency_hz, amplitude_vpp, offset=0.0)
    sig_gen.enable_output(1)
    oscilloscope.run()
    try:
        measured_frequency = oscilloscope.measure("FREQ", 1)
        measured_vpp = oscilloscope.measure("VPP", 1)
        measurements = oscilloscope.get_all_measurements(1)
        waveform = oscilloscope.capture_waveform(1)
        data_collector.record(
            configured_frequency_hz=frequency_hz,
            configured_amplitude_vpp=amplitude_vpp,
            measured_frequency_hz=measured_frequency,
            measured_vpp=measured_vpp,
            measured_vrms=measurements.get("vrms", 0.0),
            waveform_points=len(waveform["time"]),
        )
        screenshot_path = Path("results/scope_signal.png")
        oscilloscope.screenshot(str(screenshot_path))
        assert measured_frequency == pytest.approx(frequency_hz, rel=0.05)
        assert measured_vpp == pytest.approx(amplitude_vpp, rel=0.15)
    finally:
        oscilloscope.stop()
        sig_gen.disable_output(1)
