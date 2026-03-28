"""Rigol DS1054Z driver.

Tested against firmware family 00.04.x.
Reference: Rigol DS1000Z Programming Guide.
"""

from __future__ import annotations

from pathlib import Path

from labframe.instrument.base import Oscilloscope
from labframe.instrument.drivers.rigol.common import RigolSCPIInstrument
from labframe.instrument.registry import register_driver

CMD_TIMEBASE = ":TIM:SCAL {value}"
CMD_SCALE = ":CHAN{channel}:SCAL {value}"
CMD_TRIGGER = ":TRIG:EDGE:SOUR CHAN{source};:TRIG:EDGE:LEV {level};:TRIG:EDGE:SLOP {edge}"
CMD_RUN = ":RUN"
CMD_STOP = ":STOP"
CMD_WAVE_SRC = ":WAV:SOUR CHAN{channel}"
CMD_WAVE_MODE = ":WAV:MODE NORM"
CMD_WAVE_FORM = ":WAV:FORM BYTE"
CMD_WAVE_DATA = ":WAV:DATA?"
CMD_MEASURE = ":MEAS:ITEM? {item},CHAN{channel}"
CMD_SCREENSHOT = ":DISP:DATA?"
CMD_ENABLE = ":CHAN{channel}:DISP {state}"
CMD_COUPLING = ":CHAN{channel}:COUP {value}"
CMD_PROBE = ":CHAN{channel}:PROB {value}"


@register_driver("rigol.ds1054z")
class DS1054Z(RigolSCPIInstrument, Oscilloscope):
    """Rigol DS1054Z oscilloscope."""

    def set_timebase(self, seconds_per_div: float) -> None:
        self._call(CMD_TIMEBASE.format(value=seconds_per_div), self.write)

    def set_channel_scale(self, channel: int, volts_per_div: float) -> None:
        self._call(CMD_SCALE.format(channel=channel, value=volts_per_div), self.write)

    def set_trigger(self, source: int, level: float, edge: str) -> None:
        self._call(CMD_TRIGGER.format(source=source, level=level, edge=edge.upper()), self.write)

    def run(self) -> None:
        self._call(CMD_RUN, self.write)

    def stop(self) -> None:
        self._call(CMD_STOP, self.write)

    def capture_waveform(self, channel: int) -> dict[str, list[float]]:
        self._call(CMD_WAVE_SRC.format(channel=channel), self.write)
        self._call(CMD_WAVE_MODE, self.write)
        self._call(CMD_WAVE_FORM, self.write)
        raw = self._call(CMD_WAVE_DATA, self.query)
        values = [float(x) for x in raw.split(",") if x]
        return {"time": list(range(len(values))), "voltage": values}

    def measure(self, item: str, channel: int) -> float:
        return float(self._call(CMD_MEASURE.format(item=item.upper(), channel=channel), self.query_float))

    def screenshot(self, path: str) -> None:
        self._call(CMD_SCREENSHOT, self.write)
        raw = self.transport.read_raw() if self.transport is not None else b""
        Path(path).write_bytes(raw)

    def enable_channel(self, channel: int, enabled: bool) -> None:
        self._call(CMD_ENABLE.format(channel=channel, state=1 if enabled else 0), self.write)

    def set_coupling(self, channel: int, coupling: str) -> None:
        self._call(CMD_COUPLING.format(channel=channel, value=coupling.upper()), self.write)

    def set_probe_ratio(self, channel: int, ratio: float) -> None:
        self._call(CMD_PROBE.format(channel=channel, value=ratio), self.write)

    def get_all_measurements(self, channel: int) -> dict[str, float]:
        items = ["FREQ", "VPP", "VRMS"]
        return {item.lower(): self.measure(item, channel) for item in items}
