"""pytest integration for labframe."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import pytest
import yaml

from labframe.data.collector import DataCollector
from labframe.instrument.base import Instrument
from labframe.instrument.registry import create_instrument
from labframe.reporting.console import print_session_summary
from labframe.reporting.html import generate_html_report
from labframe.safety.limits import SafetyMonitor


def pytest_addoption(parser: pytest.Parser) -> None:
    """Register labframe CLI options."""
    group = parser.getgroup("labframe")
    group.addoption("--labframe-config", action="store", default="labframe.yaml")
    group.addoption("--labframe-list", action="store_true", default=False)
    group.addoption("--labframe-html", action="store", default=None)


def pytest_configure(config: pytest.Config) -> None:
    """Register marker metadata."""
    cfg = _load_config(config.getoption("--labframe-config"))
    config._labframe_config = cfg  # type: ignore[attr-defined]
    config._labframe_fixture_names = tuple(cfg.get("instruments", {}).keys())  # type: ignore[attr-defined]
    config.addinivalue_line("markers", "requires_instrument(name): skip if instrument missing from labframe config")
    _register_dynamic_instrument_fixtures(config, cfg.get("instruments", {}).keys())


def _load_config(path: str) -> dict[str, Any]:
    cfg_path = Path(path)
    if not cfg_path.exists():
        return {"instruments": {}, "safety": {}}
    return yaml.safe_load(cfg_path.read_text(encoding="utf-8")) or {"instruments": {}, "safety": {}}


def pytest_sessionstart(session: pytest.Session) -> None:
    """Load config, optionally list instruments, connect devices, and start monitoring."""
    cfg = getattr(session.config, "_labframe_config", {"instruments": {}, "safety": {}})
    instruments: dict[str, Instrument] = {}
    for fixture_name, spec in cfg.get("instruments", {}).items():
        instrument = create_instrument(
            spec["driver"],
            name=spec.get("label", fixture_name),
            resource=spec["resource"],
            metadata=spec,
        )
        instruments[fixture_name] = instrument
    session.config._labframe_instruments = instruments  # type: ignore[attr-defined]
    if session.config.getoption("--labframe-list"):
        for key, instrument in instruments.items():
            print(f"{key}: {instrument.name} [{instrument.resource}]")
        pytest.exit("listed labframe instruments", returncode=0)
    for instrument in instruments.values():
        instrument.connect()
    monitor = SafetyMonitor(instruments=instruments, config=cfg.get("safety", {}))
    monitor.start()
    session.config._labframe_monitor = monitor  # type: ignore[attr-defined]
    session.config._labframe_results = []  # type: ignore[attr-defined]


def pytest_sessionfinish(session: pytest.Session, exitstatus: int) -> None:
    """Tear down monitoring, disconnect devices, and optionally emit reports."""
    _ = exitstatus
    monitor: SafetyMonitor | None = getattr(session.config, "_labframe_monitor", None)
    if monitor is not None:
        monitor.stop()
    instruments: dict[str, Instrument] = getattr(session.config, "_labframe_instruments", {})
    for instrument in instruments.values():
        try:
            instrument.reset()
        finally:
            instrument.disconnect()
    results = getattr(session.config, "_labframe_results", [])
    print_session_summary(results)
    html_path = session.config.getoption("--labframe-html")
    if html_path:
        generate_html_report(results, html_path)


def pytest_collection_modifyitems(config: pytest.Config, items: list[pytest.Item]) -> None:
    """Skip tests that require missing instruments."""
    available = set(getattr(config, "_labframe_fixture_names", ()))
    for item in items:
        for marker in item.iter_markers(name="requires_instrument"):
            required = set(marker.args)
            missing = required - available
            if missing:
                item.add_marker(pytest.mark.skip(reason=f"Missing labframe instruments: {', '.join(sorted(missing))}"))


def pytest_runtest_setup(item: pytest.Item) -> None:
    """Raise an active safety violation before each test phase."""
    monitor: SafetyMonitor | None = getattr(item.config, "_labframe_monitor", None)
    if monitor is not None:
        monitor.check()


def pytest_runtest_makereport(item: pytest.Item, call: pytest.CallInfo[Any]) -> None:
    """Capture final test outcomes for reporting."""
    if call.when != "call":
        return
    result = {
        "name": item.nodeid,
        "outcome": "passed" if call.excinfo is None else "failed",
        "details": "" if call.excinfo is None else str(call.excinfo.value),
        "parameters": getattr(getattr(item, "callspec", None), "params", {}),
        "data": getattr(item, "_labframe_collector_rows", []),
    }
    item.config._labframe_results.append(result)  # type: ignore[attr-defined]


@pytest.fixture
def data_collector(request: pytest.FixtureRequest) -> DataCollector:
    """Return a test-scoped data collector."""
    collector = DataCollector(test_name=request.node.nodeid)
    yield collector
    request.node._labframe_collector_rows = collector.to_dataframe().to_dict(orient="records")  # type: ignore[attr-defined]


def pytest_generate_tests(metafunc: pytest.Metafunc) -> None:
    """No-op hook retained for future dynamic parameterisation."""
    return None


@pytest.fixture
def configured_instruments(request: pytest.FixtureRequest) -> dict[str, Instrument]:
    """Expose the full configured instrument map."""
    return getattr(request.config, "_labframe_instruments", {})


def _register_dynamic_instrument_fixtures(config: pytest.Config, names: Any) -> None:
    if getattr(config, "_labframe_dynamic_fixture_plugin", None) is not None:  # type: ignore[attr-defined]
        return
    plugin = type("LabframeDynamicFixtures", (), {})()
    for fixture_name in names:
        @pytest.fixture(name=fixture_name)
        def _instrument_fixture(request: pytest.FixtureRequest, _fixture_name: str = fixture_name) -> Instrument:
            instruments: dict[str, Instrument] = getattr(request.config, "_labframe_instruments", {})
            if _fixture_name not in instruments:
                pytest.skip(f"Instrument {_fixture_name} is not configured")
            return instruments[_fixture_name]
        setattr(plugin, fixture_name, _instrument_fixture)
    config.pluginmanager.register(plugin, "labframe-dynamic-fixtures")
    config._labframe_dynamic_fixture_plugin = plugin  # type: ignore[attr-defined]
