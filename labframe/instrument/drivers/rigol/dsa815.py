"""Rigol DSA815 driver.

Tested against firmware family 00.01.x.
Reference: Rigol DSA800 Programming Guide.
"""

from __future__ import annotations

from labframe.instrument.base import SpectrumAnalyser
from labframe.instrument.drivers.rigol.common import RigolSCPIInstrument
from labframe.instrument.registry import register_driver

CMD_FREQ_START = ":FREQ:STAR {value}"
CMD_FREQ_STOP = ":FREQ:STOP {value}"
CMD_RBW = ":BAND {value}"
CMD_SWEEP = ":INIT"
CMD_TRACE = ":TRAC? TRACE1"
CMD_MARKER = ":CALC:MARK{marker}:X {value}"
CMD_MARKER_Y = ":CALC:MARK{marker}:Y?"
CMD_DETECTOR = ":DET {mode}"
CMD_PEAK_FREQ = ":CALC:MARK1:X?"
CMD_PEAK_AMP = ":CALC:MARK1:Y?"


@register_driver("rigol.dsa815")
class DSA815(RigolSCPIInstrument, SpectrumAnalyser):
    """Rigol DSA815 spectrum analyser."""

    def set_frequency_range(self, start_hz: float, stop_hz: float) -> None:
        self._call(CMD_FREQ_START.format(value=start_hz), self.write)
        self._call(CMD_FREQ_STOP.format(value=stop_hz), self.write)

    def set_rbw(self, hz: float) -> None:
        self._call(CMD_RBW.format(value=hz), self.write)

    def sweep(self) -> None:
        self._call(CMD_SWEEP, self.write)

    def get_trace(self) -> dict[str, list[float]]:
        raw = str(self._call(CMD_TRACE, self.query))
        amps = [float(x) for x in raw.split(",") if x]
        return {"frequency": list(range(len(amps))), "amplitude_dbm": amps}

    def peak_frequency(self) -> float:
        return float(self._call(CMD_PEAK_FREQ, self.query_float))

    def peak_amplitude(self) -> float:
        return float(self._call(CMD_PEAK_AMP, self.query_float))

    def set_marker(self, marker_num: int, frequency: float) -> None:
        self._call(CMD_MARKER.format(marker=marker_num, value=frequency), self.write)

    def get_marker_amplitude(self, marker_num: int) -> float:
        return float(self._call(CMD_MARKER_Y.format(marker=marker_num), self.query_float))

    def set_detector(self, mode: str) -> None:
        self._call(CMD_DETECTOR.format(mode=mode.upper()), self.write)
