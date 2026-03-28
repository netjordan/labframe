"""Shared Rigol SCPI driver helpers."""

from __future__ import annotations

from typing import Any, Callable

from labframe.errors import InstrumentError
from labframe.instrument.base import Instrument
from labframe.instrument.scpi import SCPIDeviceMixin
from labframe.transport.visa_transport import SCPITransport

CMD_IDN = "*IDN?"
CMD_RST = "*RST"


class RigolSCPIInstrument(SCPIDeviceMixin, Instrument):
    """Base class for Rigol SCPI instruments."""

    def __init__(self, name: str, resource: str, metadata: dict[str, Any] | None = None):
        super().__init__(name=name, resource=resource, metadata=metadata or {})

    def connect(self) -> None:
        self.transport = SCPITransport(
            resource_name=self.resource,
            backend=self.metadata.get("visa_backend"),
            timeout_ms=int(self.metadata.get("timeout_ms", 5000)),
            inter_command_delay=float(self.metadata.get("inter_command_delay", 0.0)),
        )
        self.transport.open()
        self.connected = True

    def disconnect(self) -> None:
        if self.transport is not None:
            self.transport.close()
        self.transport = None
        self.connected = False

    def identify(self) -> str:
        return self._call(CMD_IDN, self.query)

    def reset(self) -> None:
        self._call(CMD_RST, self.write)

    def _call(self, cmd: str, fn: Callable[[str], Any]) -> Any:
        try:
            return fn(cmd)
        except Exception as exc:
            raise InstrumentError(f"{self.name} command failed [{cmd}]: {exc}") from exc
