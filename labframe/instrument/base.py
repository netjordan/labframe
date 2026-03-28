"""Abstract base classes for labframe instruments."""

from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import Any


@dataclass(slots=True)
class Instrument(ABC):
    """Root base for all instruments."""

    name: str
    resource: str
    metadata: dict[str, Any] = field(default_factory=dict)
    connected: bool = field(default=False, init=False)

    @abstractmethod
    def connect(self) -> None:
        """Open the instrument connection."""

    @abstractmethod
    def disconnect(self) -> None:
        """Close the instrument connection."""

    @abstractmethod
    def identify(self) -> str:
        """Return the instrument identification string."""

    @abstractmethod
    def reset(self) -> None:
        """Reset the instrument to a known-safe state."""

    def __enter__(self) -> Instrument:
        self.connect()
        return self

    def __exit__(self, *args: object) -> None:
        self.disconnect()


class PowerSupply(Instrument):
    """Abstract programmable power supply."""

    @abstractmethod
    def set_voltage(self, channel: int, volts: float) -> None: ...

    @abstractmethod
    def set_current_limit(self, channel: int, amps: float) -> None: ...

    @abstractmethod
    def enable_output(self, channel: int) -> None: ...

    @abstractmethod
    def disable_output(self, channel: int) -> None: ...

    @abstractmethod
    def measure_voltage(self, channel: int) -> float: ...

    @abstractmethod
    def measure_current(self, channel: int) -> float: ...

    @abstractmethod
    def measure_power(self, channel: int) -> float: ...


class DCLoad(Instrument):
    """Abstract programmable DC electronic load."""

    @abstractmethod
    def set_mode(self, mode: str) -> None: ...

    @abstractmethod
    def set_current(self, amps: float) -> None: ...

    @abstractmethod
    def set_voltage(self, volts: float) -> None: ...

    @abstractmethod
    def set_power(self, watts: float) -> None: ...

    @abstractmethod
    def set_resistance(self, ohms: float) -> None: ...

    @abstractmethod
    def enable_input(self) -> None: ...

    @abstractmethod
    def disable_input(self) -> None: ...

    @abstractmethod
    def measure_voltage(self) -> float: ...

    @abstractmethod
    def measure_current(self) -> float: ...

    @abstractmethod
    def measure_power(self) -> float: ...


class Multimeter(Instrument):
    """Abstract multimeter."""

    @abstractmethod
    def measure_dc_voltage(self) -> float: ...

    @abstractmethod
    def measure_ac_voltage(self) -> float: ...

    @abstractmethod
    def measure_dc_current(self) -> float: ...

    @abstractmethod
    def measure_ac_current(self) -> float: ...

    @abstractmethod
    def measure_resistance(self) -> float: ...

    @abstractmethod
    def measure_frequency(self) -> float: ...

    @abstractmethod
    def measure_temperature(self) -> float: ...


class Oscilloscope(Instrument):
    """Abstract oscilloscope."""

    @abstractmethod
    def set_timebase(self, seconds_per_div: float) -> None: ...

    @abstractmethod
    def set_channel_scale(self, channel: int, volts_per_div: float) -> None: ...

    @abstractmethod
    def set_trigger(self, source: int, level: float, edge: str) -> None: ...

    @abstractmethod
    def run(self) -> None: ...

    @abstractmethod
    def stop(self) -> None: ...

    @abstractmethod
    def capture_waveform(self, channel: int) -> dict[str, list[float]]: ...

    @abstractmethod
    def measure(self, item: str, channel: int) -> float: ...

    @abstractmethod
    def screenshot(self, path: str) -> None: ...


class SpectrumAnalyser(Instrument):
    """Abstract spectrum analyser."""

    @abstractmethod
    def set_frequency_range(self, start_hz: float, stop_hz: float) -> None: ...

    @abstractmethod
    def set_rbw(self, hz: float) -> None: ...

    @abstractmethod
    def sweep(self) -> None: ...

    @abstractmethod
    def get_trace(self) -> dict[str, list[float]]: ...

    @abstractmethod
    def peak_frequency(self) -> float: ...

    @abstractmethod
    def peak_amplitude(self) -> float: ...


class WaveformGenerator(Instrument):
    """Abstract waveform generator."""

    @abstractmethod
    def set_waveform(
        self,
        channel: int,
        shape: str,
        frequency: float,
        amplitude: float,
        offset: float = 0,
    ) -> None: ...

    @abstractmethod
    def enable_output(self, channel: int) -> None: ...

    @abstractmethod
    def disable_output(self, channel: int) -> None: ...


class Camera(Instrument):
    """Abstract camera-like capture device."""

    @abstractmethod
    def capture_frame(self) -> Any: ...

    @abstractmethod
    def save_image(self, path: str) -> None: ...


class SourceMeasureUnit(Instrument):
    """Abstract source / measure unit."""

    @abstractmethod
    def source_voltage(self, volts: float, current_compliance: float) -> None: ...

    @abstractmethod
    def source_current(self, amps: float, voltage_compliance: float) -> None: ...

    @abstractmethod
    def measure_voltage(self) -> float: ...

    @abstractmethod
    def measure_current(self) -> float: ...

    @abstractmethod
    def measure_resistance(self) -> float: ...

    @abstractmethod
    def output_on(self) -> None: ...

    @abstractmethod
    def output_off(self) -> None: ...


class SwitchMatrix(Instrument):
    """Abstract switch matrix or scanner."""

    @abstractmethod
    def connect_path(self, path: str) -> None: ...

    @abstractmethod
    def disconnect_path(self, path: str) -> None: ...

    @abstractmethod
    def close(self, channel: str) -> None: ...

    @abstractmethod
    def open(self, channel: str) -> None: ...

    @abstractmethod
    def open_all(self) -> None: ...


class DataAcquisition(Instrument):
    """Abstract multi-channel DAQ or slow digitizer."""

    @abstractmethod
    def configure_channel(self, channel: str, mode: str, **kwargs: Any) -> None: ...

    @abstractmethod
    def read(self, channel: str) -> float: ...

    @abstractmethod
    def read_all(self) -> dict[str, float]: ...

    @abstractmethod
    def start_scan(self) -> None: ...

    @abstractmethod
    def stop_scan(self) -> None: ...


class LCRMeter(Instrument):
    """Abstract LCR meter."""

    @abstractmethod
    def set_frequency(self, hz: float) -> None: ...

    @abstractmethod
    def set_level(self, level: float) -> None: ...

    @abstractmethod
    def measure_l(self) -> float: ...

    @abstractmethod
    def measure_c(self) -> float: ...

    @abstractmethod
    def measure_r(self) -> float: ...

    @abstractmethod
    def measure_q(self) -> float: ...

    @abstractmethod
    def measure_d(self) -> float: ...


class FrequencyCounter(Instrument):
    """Abstract frequency counter."""

    @abstractmethod
    def set_gate_time(self, seconds: float) -> None: ...

    @abstractmethod
    def measure_frequency(self, channel: int = 1) -> float: ...

    @abstractmethod
    def measure_period(self, channel: int = 1) -> float: ...

    @abstractmethod
    def measure_duty_cycle(self, channel: int = 1) -> float: ...


class PowerAnalyzer(Instrument):
    """Abstract power analyzer."""

    @abstractmethod
    def configure_input(self, channel: int, mode: str) -> None: ...

    @abstractmethod
    def measure_voltage(self, channel: int = 1) -> float: ...

    @abstractmethod
    def measure_current(self, channel: int = 1) -> float: ...

    @abstractmethod
    def measure_power(self, channel: int = 1) -> float: ...

    @abstractmethod
    def measure_power_factor(self, channel: int = 1) -> float: ...

    @abstractmethod
    def measure_energy(self, channel: int = 1) -> float: ...


class VectorNetworkAnalyser(Instrument):
    """Abstract vector network analyser."""

    @abstractmethod
    def set_frequency_range(self, start_hz: float, stop_hz: float) -> None: ...

    @abstractmethod
    def set_points(self, points: int) -> None: ...

    @abstractmethod
    def set_if_bandwidth(self, hz: float) -> None: ...

    @abstractmethod
    def sweep(self) -> None: ...

    @abstractmethod
    def get_trace(self, parameter: str) -> dict[str, list[float]]: ...

    @abstractmethod
    def save_touchstone(self, path: str) -> None: ...
