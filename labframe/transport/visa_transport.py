"""PyVISA-based SCPI transport layer."""

from __future__ import annotations

import logging
import time
from dataclasses import dataclass
from typing import Any

LOGGER = logging.getLogger("labframe.transport")

try:
    import pyvisa
    from pyvisa import errors as visa_errors
except ImportError:  # pragma: no cover - dependency may be absent during static use
    pyvisa = None

    class _FallbackVisaErrors:
        VisaIOError = TimeoutError

    visa_errors = _FallbackVisaErrors()


@dataclass
class SCPITransport:
    """Wrapper around a VISA resource with retries and structured logging."""

    resource_name: str
    backend: str | None = None
    timeout_ms: int = 5000
    inter_command_delay: float = 0.0
    retries: int = 2

    def __post_init__(self) -> None:
        self._resource_manager: Any | None = None
        self._resource: Any | None = None

    def open(self) -> None:
        """Open the VISA session."""
        if pyvisa is None:
            raise RuntimeError("pyvisa is required for SCPI transport")
        self._resource_manager = pyvisa.ResourceManager(self.backend)
        self._resource = self._resource_manager.open_resource(self.resource_name)
        self._resource.timeout = self.timeout_ms

    def close(self) -> None:
        """Close the VISA session."""
        if self._resource is not None:
            self._resource.close()
        if self._resource_manager is not None:
            self._resource_manager.close()
        self._resource = None
        self._resource_manager = None

    def _log(self, action: str, cmd: str) -> None:
        LOGGER.debug("timestamp=%f action=%s resource=%s cmd=%s", time.time(), action, self.resource_name, cmd)

    def write(self, cmd: str) -> None:
        """Send a SCPI command."""
        self._ensure_open()
        self._log("write", cmd)
        self._resource.write(cmd)
        if self.inter_command_delay:
            time.sleep(self.inter_command_delay)

    def query(self, cmd: str) -> str:
        """Send a SCPI query with retry on timeout."""
        self._ensure_open()
        last_error: Exception | None = None
        for _ in range(self.retries + 1):
            try:
                self._log("query", cmd)
                response = self._resource.query(cmd)
                if self.inter_command_delay:
                    time.sleep(self.inter_command_delay)
                return str(response).strip()
            except visa_errors.VisaIOError as exc:
                last_error = exc
        assert last_error is not None
        raise last_error

    def read_raw(self) -> bytes:
        """Read raw binary data."""
        self._ensure_open()
        self._log("read_raw", "<binary>")
        return bytes(self._resource.read_raw())

    def query_float(self, cmd: str) -> float:
        """Query a float-valued SCPI response."""
        return float(self.query(cmd))

    def _ensure_open(self) -> None:
        if self._resource is None:
            raise RuntimeError(f"Transport {self.resource_name} is not open")
