"""Rigol DP832A driver.

Tested against firmware family 00.01.x.
Reference: Rigol DP800 Programming Guide.
"""

from __future__ import annotations

from labframe.instrument.base import PowerSupply
from labframe.instrument.drivers.rigol.common import RigolSCPIInstrument
from labframe.instrument.registry import register_driver

CMD_SET_VOLT = "SOUR{channel}:VOLT {value}"
CMD_SET_CURR = "SOUR{channel}:CURR {value}"
CMD_OUTPUT = "OUTP CH{channel},{state}"
CMD_MEAS_VOLT = "MEAS:VOLT? CH{channel}"
CMD_MEAS_CURR = "MEAS:CURR? CH{channel}"
CMD_MEAS_POW = "MEAS:POWE? CH{channel}"
CMD_SET_OVP = "SOUR{channel}:VOLT:PROT {value}"
CMD_SET_OCP = "SOUR{channel}:CURR:PROT {value}"
CMD_STATUS = "OUTP? CH{channel}"


@register_driver("rigol.dp832a")
class DP832A(RigolSCPIInstrument, PowerSupply):
    """Rigol DP832A programmable DC power supply."""

    def set_voltage(self, channel: int, volts: float) -> None:
        self._call(CMD_SET_VOLT.format(channel=channel, value=volts), self.write)

    def set_current_limit(self, channel: int, amps: float) -> None:
        self._call(CMD_SET_CURR.format(channel=channel, value=amps), self.write)

    def enable_output(self, channel: int) -> None:
        self._call(CMD_OUTPUT.format(channel=channel, state="ON"), self.write)

    def disable_output(self, channel: int) -> None:
        self._call(CMD_OUTPUT.format(channel=channel, state="OFF"), self.write)

    def measure_voltage(self, channel: int) -> float:
        return float(self._call(CMD_MEAS_VOLT.format(channel=channel), self.query_float))

    def measure_current(self, channel: int) -> float:
        return float(self._call(CMD_MEAS_CURR.format(channel=channel), self.query_float))

    def measure_power(self, channel: int) -> float:
        return float(self._call(CMD_MEAS_POW.format(channel=channel), self.query_float))

    def set_ovp(self, channel: int, volts: float) -> None:
        self._call(CMD_SET_OVP.format(channel=channel, value=volts), self.write)

    def set_ocp(self, channel: int, amps: float) -> None:
        self._call(CMD_SET_OCP.format(channel=channel, value=amps), self.write)

    def get_status(self, channel: int) -> dict[str, str]:
        return {"output": str(self._call(CMD_STATUS.format(channel=channel), self.query)).strip()}
