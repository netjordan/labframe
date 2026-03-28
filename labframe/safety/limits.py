"""Safety limit enforcement and coordinated shutdown."""

from __future__ import annotations

import logging
import threading
import time
from dataclasses import dataclass, field
from typing import Any

from labframe.errors import SafetyViolation
from labframe.instrument.base import DCLoad, Instrument, PowerSupply, WaveformGenerator

LOGGER = logging.getLogger("labframe.safety")


@dataclass
class SafetyMonitor:
    """Background monitor that polls instruments for safety violations."""

    instruments: dict[str, Instrument]
    config: dict[str, Any]
    interval_s: float = 0.5
    _thread: threading.Thread | None = field(default=None, init=False)
    _stop_event: threading.Event = field(default_factory=threading.Event, init=False)
    _violation: SafetyViolation | None = field(default=None, init=False)

    def __enter__(self) -> SafetyMonitor:
        self.start()
        return self

    def __exit__(self, *args: object) -> None:
        self.stop()

    def start(self) -> None:
        """Start the monitoring thread."""
        if self._thread and self._thread.is_alive():
            return
        self._stop_event.clear()
        self._thread = threading.Thread(target=self._run, daemon=True)
        self._thread.start()

    def stop(self) -> None:
        """Stop the monitoring thread."""
        self._stop_event.set()
        if self._thread is not None:
            self._thread.join(timeout=2)

    def check(self) -> None:
        """Raise the active safety violation, if any."""
        if self._violation is not None:
            raise self._violation

    def shutdown_all(self) -> None:
        """Disable PSU outputs, then load inputs, then signal generator outputs."""
        for instrument in self.instruments.values():
            if isinstance(instrument, PowerSupply):
                for channel in range(1, 5):
                    try:
                        instrument.disable_output(channel)
                    except Exception:
                        continue
        for instrument in self.instruments.values():
            if isinstance(instrument, DCLoad):
                try:
                    instrument.disable_input()
                except Exception:
                    continue
        for instrument in self.instruments.values():
            if isinstance(instrument, WaveformGenerator):
                for channel in range(1, 3):
                    try:
                        instrument.disable_output(channel)
                    except Exception:
                        continue

    def _run(self) -> None:
        action = self.config.get("on_violation", "shutdown_all")
        voltage_max = self.config.get("global_voltage_max")
        current_max = self.config.get("global_current_max")
        while not self._stop_event.is_set():
            try:
                for name, instrument in self.instruments.items():
                    self._check_instrument(name, instrument, voltage_max, current_max)
            except SafetyViolation as exc:
                self._violation = exc
                LOGGER.warning("Safety violation detected: %s", exc)
                if action == "shutdown_all":
                    self.shutdown_all()
                elif action == "warn":
                    LOGGER.warning("%s", exc)
                elif action == "fail_test":
                    pass
                return
            time.sleep(self.interval_s)

    def _check_instrument(
        self,
        name: str,
        instrument: Instrument,
        voltage_max: float | None,
        current_max: float | None,
    ) -> None:
        if isinstance(instrument, PowerSupply):
            for channel in range(1, 5):
                if voltage_max is not None:
                    try:
                        voltage = instrument.measure_voltage(channel)
                    except Exception:
                        break
                    if voltage > voltage_max:
                        raise SafetyViolation(f"{name} channel {channel} voltage {voltage} exceeds {voltage_max}")
                if current_max is not None:
                    try:
                        current = instrument.measure_current(channel)
                    except Exception:
                        break
                    if current > current_max:
                        raise SafetyViolation(f"{name} channel {channel} current {current} exceeds {current_max}")
        elif isinstance(instrument, DCLoad):
            if voltage_max is not None and instrument.measure_voltage() > voltage_max:
                raise SafetyViolation(f"{name} voltage exceeds {voltage_max}")
            if current_max is not None and instrument.measure_current() > current_max:
                raise SafetyViolation(f"{name} current exceeds {current_max}")
