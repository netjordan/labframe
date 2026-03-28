"""SCPI-capable instrument helpers."""

from __future__ import annotations

from typing import Protocol


class TransportLike(Protocol):
    """Protocol for transport objects used by SCPI-backed instruments."""

    def write(self, cmd: str) -> None: ...

    def query(self, cmd: str) -> str: ...

    def query_float(self, cmd: str) -> float: ...

    def read_raw(self) -> bytes: ...

    def close(self) -> None: ...


class SCPIDeviceMixin:
    """Mixin providing a common transport attribute for SCPI instruments."""

    transport: TransportLike | None = None

    def write(self, cmd: str) -> None:
        """Send a raw SCPI write."""
        if self.transport is None:
            raise RuntimeError("Transport is not connected")
        self.transport.write(cmd)

    def query(self, cmd: str) -> str:
        """Send a raw SCPI query."""
        if self.transport is None:
            raise RuntimeError("Transport is not connected")
        return self.transport.query(cmd)

    def query_float(self, cmd: str) -> float:
        """Send a query and parse a float response."""
        if self.transport is None:
            raise RuntimeError("Transport is not connected")
        return self.transport.query_float(cmd)
