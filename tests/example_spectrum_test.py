"""Example spectrum-analyser and signal-generator test."""

from __future__ import annotations

import pytest


@pytest.mark.requires_instrument("sig_gen", "spectrum_analyser")
def test_signal_generator_peak_on_spectrum_analyser(sig_gen, spectrum_analyser, data_collector) -> None:
    target_hz = 10_000_000.0
    spectrum_analyser.set_frequency_range(9_500_000.0, 10_500_000.0)
    spectrum_analyser.set_rbw(1_000.0)
    spectrum_analyser.set_detector("POS")
    spectrum_analyser.set_marker(1, target_hz)
    sig_gen.set_waveform(1, "SINE", target_hz, 1.0, offset=0.0)
    sig_gen.enable_output(1)
    try:
        spectrum_analyser.sweep()
        peak_frequency_hz = spectrum_analyser.peak_frequency()
        peak_amplitude_dbm = spectrum_analyser.peak_amplitude()
        marker_amplitude_dbm = spectrum_analyser.get_marker_amplitude(1)
        trace = spectrum_analyser.get_trace()
        data_collector.record(
            target_frequency_hz=target_hz,
            peak_frequency_hz=peak_frequency_hz,
            peak_amplitude_dbm=peak_amplitude_dbm,
            marker_amplitude_dbm=marker_amplitude_dbm,
            trace_points=len(trace["frequency"]),
        )
        assert peak_frequency_hz == pytest.approx(target_hz, rel=0.02)
    finally:
        sig_gen.disable_output(1)
