"""USBTMC placeholder transport for direct Linux access."""

from __future__ import annotations


class USBTMCTransport:
    """Placeholder for future direct USBTMC transport support."""

    def __init__(self, device_path: str):
        self.device_path = device_path

    def open(self) -> None:
        raise NotImplementedError("Direct USBTMC transport is not implemented yet")
