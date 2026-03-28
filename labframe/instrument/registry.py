"""Driver registry and factory helpers."""

from __future__ import annotations

from dataclasses import dataclass, field
from importlib.metadata import entry_points
import importlib
from typing import Callable, TypeVar

from .base import Instrument

DriverType = type[Instrument]
T = TypeVar("T", bound=DriverType)


@dataclass
class DriverRegistry:
    """Registry mapping driver names to instrument classes."""

    _drivers: dict[str, DriverType] = field(default_factory=dict)
    _entry_points_loaded: bool = False

    def register(self, name: str, cls: DriverType) -> DriverType:
        """Register a driver class under a symbolic name."""
        self._drivers[name] = cls
        return cls

    def load_entry_points(self) -> None:
        """Load third-party drivers declared through entry points."""
        if self._entry_points_loaded:
            return
        for module_name in (
            "labframe.instrument.drivers.rigol.dp832a",
            "labframe.instrument.drivers.rigol.dl3021",
            "labframe.instrument.drivers.rigol.dm3068",
            "labframe.instrument.drivers.rigol.ds1054z",
            "labframe.instrument.drivers.rigol.dsa815",
            "labframe.instrument.drivers.rigol.dg1022z",
        ):
            importlib.import_module(module_name)
        for ep in entry_points(group="labframe.drivers"):
            self._drivers.setdefault(ep.name, ep.load())
        self._entry_points_loaded = True

    def get(self, name: str) -> DriverType:
        """Return a registered driver class."""
        self.load_entry_points()
        if name not in self._drivers:
            raise KeyError(f"Unknown labframe driver: {name}")
        return self._drivers[name]

    def create(self, driver: str, **kwargs: object) -> Instrument:
        """Instantiate a registered driver."""
        cls = self.get(driver)
        return cls(**kwargs)

    def items(self) -> list[tuple[str, DriverType]]:
        """List registered drivers."""
        self.load_entry_points()
        return sorted(self._drivers.items())


_REGISTRY = DriverRegistry()


def get_registry() -> DriverRegistry:
    """Return the process-global registry."""
    return _REGISTRY


def register_driver(name: str) -> Callable[[T], T]:
    """Decorator to register an instrument driver."""

    def decorator(cls: T) -> T:
        _REGISTRY.register(name, cls)
        return cls

    return decorator


def create_instrument(driver: str, **kwargs: object) -> Instrument:
    """Instantiate an instrument from the registry."""
    return _REGISTRY.create(driver, **kwargs)
