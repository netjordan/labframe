"""Rigol DM3068 driver.

Tested against firmware family 00.01.x.
Reference: Rigol DM3068 Programming Guide.
"""

from __future__ import annotations

import time

from labframe.instrument.base import Multimeter
from labframe.instrument.drivers.rigol.common import RigolSCPIInstrument
from labframe.instrument.registry import register_driver

CMD_CONF = ":CONF:{function}"
CMD_RANGE = ":SENS:{function}:RANG {value}"
CMD_NPLC = ":SENS:VOLT:DC:NPLC {value}"
CMD_READ = ":READ?"
CMD_MEAS_DC_V = ":MEAS:VOLT:DC?"
CMD_MEAS_AC_V = ":MEAS:VOLT:AC?"
CMD_MEAS_DC_I = ":MEAS:CURR:DC?"
CMD_MEAS_AC_I = ":MEAS:CURR:AC?"
CMD_MEAS_RES = ":MEAS:RES?"
CMD_MEAS_FREQ = ":MEAS:FREQ?"
CMD_MEAS_TEMP = ":MEAS:TEMP?"


@register_driver("rigol.dm3068")
class DM3068(RigolSCPIInstrument, Multimeter):
    """Rigol DM3068 digital multimeter."""

    def measure_dc_voltage(self) -> float:
        return float(self._call(CMD_MEAS_DC_V, self.query_float))

    def measure_ac_voltage(self) -> float:
        return float(self._call(CMD_MEAS_AC_V, self.query_float))

    def measure_dc_current(self) -> float:
        return float(self._call(CMD_MEAS_DC_I, self.query_float))

    def measure_ac_current(self) -> float:
        return float(self._call(CMD_MEAS_AC_I, self.query_float))

    def measure_resistance(self) -> float:
        return float(self._call(CMD_MEAS_RES, self.query_float))

    def measure_frequency(self) -> float:
        return float(self._call(CMD_MEAS_FREQ, self.query_float))

    def measure_temperature(self) -> float:
        return float(self._call(CMD_MEAS_TEMP, self.query_float))

    def set_range(self, function: str, range_value: float) -> None:
        self._call(CMD_CONF.format(function=function.upper()), self.write)
        self._call(CMD_RANGE.format(function=function.upper(), value=range_value), self.write)

    def set_nplc(self, cycles: float) -> None:
        self._call(CMD_NPLC.format(value=cycles), self.write)

    def read_continuous(self, n: int, interval_s: float) -> list[float]:
        readings: list[float] = []
        for _ in range(n):
            readings.append(float(self._call(CMD_READ, self.query_float)))
            time.sleep(interval_s)
        return readings
