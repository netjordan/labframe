"""Rigol DL3021 driver.

Tested against firmware family 00.01.x.
Reference: Rigol DL3000 Programming Guide.
"""

from __future__ import annotations

from labframe.instrument.base import DCLoad
from labframe.instrument.drivers.rigol.common import RigolSCPIInstrument
from labframe.instrument.registry import register_driver

CMD_MODE = ":FUNC {mode}"
CMD_CURR = ":CURR:LEV {value}"
CMD_VOLT = ":VOLT {value}"
CMD_POW = ":POW {value}"
CMD_RES = ":RES {value}"
CMD_INPUT = ":INP {state}"
CMD_MEAS_VOLT = ":MEAS:VOLT?"
CMD_MEAS_CURR = ":MEAS:CURR?"
CMD_MEAS_POW = ":MEAS:POW?"
CMD_SLEW = ":CURR:SLEW {value}"
CMD_SOFT = ":INP:START {state}"
CMD_STATUS = ":STAT?"


@register_driver("rigol.dl3021")
class DL3021(RigolSCPIInstrument, DCLoad):
    """Rigol DL3021 programmable electronic load."""

    def set_mode(self, mode: str) -> None:
        self._call(CMD_MODE.format(mode=mode.upper()), self.write)

    def set_current(self, amps: float) -> None:
        self._call(CMD_CURR.format(value=amps), self.write)

    def set_voltage(self, volts: float) -> None:
        self._call(CMD_VOLT.format(value=volts), self.write)

    def set_power(self, watts: float) -> None:
        self._call(CMD_POW.format(value=watts), self.write)

    def set_resistance(self, ohms: float) -> None:
        self._call(CMD_RES.format(value=ohms), self.write)

    def enable_input(self) -> None:
        self._call(CMD_INPUT.format(state="ON"), self.write)

    def disable_input(self) -> None:
        self._call(CMD_INPUT.format(state="OFF"), self.write)

    def measure_voltage(self) -> float:
        return float(self._call(CMD_MEAS_VOLT, self.query_float))

    def measure_current(self) -> float:
        return float(self._call(CMD_MEAS_CURR, self.query_float))

    def measure_power(self) -> float:
        return float(self._call(CMD_MEAS_POW, self.query_float))

    def set_slew_rate(self, amps_per_us: float) -> None:
        self._call(CMD_SLEW.format(value=amps_per_us), self.write)

    def set_soft_start(self, enabled: bool) -> None:
        self._call(CMD_SOFT.format(state="ON" if enabled else "OFF"), self.write)

    def get_status(self) -> dict[str, str]:
        return {"raw": str(self._call(CMD_STATUS, self.query))}
