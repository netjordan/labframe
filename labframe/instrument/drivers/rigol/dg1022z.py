"""Rigol DG1022Z driver.

Tested against firmware family 00.01.x.
Reference: Rigol DG1000Z Programming Guide.
"""

from __future__ import annotations

from labframe.instrument.base import WaveformGenerator
from labframe.instrument.drivers.rigol.common import RigolSCPIInstrument
from labframe.instrument.registry import register_driver

CMD_WAVE = ":SOUR{channel}:APPL:{shape} {frequency},{amplitude},{offset}"
CMD_OUTPUT = ":OUTP{channel} {state}"
CMD_PHASE = ":SOUR{channel}:PHAS {value}"
CMD_DUTY = ":SOUR{channel}:FUNC:SQU:DCYC {value}"
CMD_MOD = ":SOUR{channel}:MOD:TYPE {mod_type}"
CMD_MOD_STATE = ":SOUR{channel}:MOD {state}"


@register_driver("rigol.dg1022z")
class DG1022Z(RigolSCPIInstrument, WaveformGenerator):
    """Rigol DG1022Z waveform generator."""

    def set_waveform(
        self,
        channel: int,
        shape: str,
        frequency: float,
        amplitude: float,
        offset: float = 0,
    ) -> None:
        self._call(
            CMD_WAVE.format(
                channel=channel,
                shape=shape.upper(),
                frequency=frequency,
                amplitude=amplitude,
                offset=offset,
            ),
            self.write,
        )

    def enable_output(self, channel: int) -> None:
        self._call(CMD_OUTPUT.format(channel=channel, state="ON"), self.write)

    def disable_output(self, channel: int) -> None:
        self._call(CMD_OUTPUT.format(channel=channel, state="OFF"), self.write)

    def set_phase(self, channel: int, degrees: float) -> None:
        self._call(CMD_PHASE.format(channel=channel, value=degrees), self.write)

    def set_duty_cycle(self, channel: int, percent: float) -> None:
        self._call(CMD_DUTY.format(channel=channel, value=percent), self.write)

    def enable_modulation(self, channel: int, mod_type: str, params: dict[str, float]) -> None:
        _ = params
        self._call(CMD_MOD.format(channel=channel, mod_type=mod_type.upper()), self.write)
        self._call(CMD_MOD_STATE.format(channel=channel, state="ON"), self.write)
