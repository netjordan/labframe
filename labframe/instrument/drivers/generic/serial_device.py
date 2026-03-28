"""Generic serial device skeleton."""

from __future__ import annotations

from typing import Any

from ...base import Instrument


class SerialDevice(Instrument):
    """Minimal non-SCPI serial device placeholder."""

    def __init__(self, name: str, resource: str, metadata: dict[str, Any] | None = None):
        super().__init__(name=name, resource=resource, metadata=metadata or {})
        self.handle: Any | None = None

    def connect(self) -> None:
        self.connected = True

    def disconnect(self) -> None:
        self.handle = None
        self.connected = False

    def identify(self) -> str:
        return f"Serial device {self.resource}"

    def reset(self) -> None:
        return None
