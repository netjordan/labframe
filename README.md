# labframe

`labframe` is a Python hardware test framework designed to feel like pytest. Engineers write normal `test_*.py` files with fixtures, `assert`, and `@pytest.mark.parametrize`; the framework handles instrument discovery, lifecycle, data capture, safety monitoring, and reporting.

## Installation

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -e .[dev,report]
```

## Configuration

Create `labframe.yaml` in the project root:

```yaml
instruments:
  dut_supply:
    driver: rigol.dp832a
    resource: "TCPIP0::192.168.1.10::INSTR"
    label: "DUT Power Supply"
```

The YAML key becomes the pytest fixture name.

## Running Tests

```bash
pytest --labframe-config labframe.yaml
pytest --labframe-list
pytest --labframe-html report.html
```

## Releasing

GitHub Actions workflows are included for CI and PyPI publishing:

- `.github/workflows/ci.yml` runs unit tests and validates the built package on pushes and pull requests.
- `.github/workflows/publish.yml` publishes to PyPI on tags matching `v*` or by manual workflow dispatch, then creates a GitHub Release for the same tag and attaches the built `dist/` artifacts.

Recommended PyPI setup is Trusted Publishing:

1. Create a PyPI project named `labframe`.
2. In PyPI, add a trusted publisher for this GitHub repository.
3. Allow the `publish.yml` workflow to publish to the `pypi` environment.
4. Bump the version in `pyproject.toml`.
5. Push a tag like `v0.1.0`.

Example:

```bash
git tag v0.1.0
git push origin v0.1.0
```

If you prefer API-token publishing instead of Trusted Publishing, replace the publish step with a token-based upload and store the token in GitHub Actions secrets.

PyPI-facing metadata is declared in `pyproject.toml`, including project URLs, classifiers, and author details, so the package page renders cleanly once published.

Example:

```python
def test_output_voltage(dut_supply, multimeter):
    dut_supply.set_voltage(1, 12.0)
    dut_supply.set_current_limit(1, 2.0)
    dut_supply.enable_output(1)
    measured = multimeter.measure_dc_voltage()
    assert 11.8 <= measured <= 12.2
```

Useful commands in this repo:

```bash
.venv/bin/python -m pytest --labframe-list
.venv/bin/python -m pytest tests/example_psu_test.py -s
.venv/bin/python -m pytest tests/example_scope_signal_test.py -s
.venv/bin/python -m pytest tests/example_spectrum_test.py -s
.venv/bin/python -m pytest tests/example_supply_monitor_test.py -s
```

The bundled example config defines these fixture names:

- `dut_supply`
- `dc_load`
- `multimeter`
- `oscilloscope`
- `spectrum_analyser`
- `sig_gen`

## Instrument Model

Current base classes cover:

- `PowerSupply`
- `DCLoad`
- `Multimeter`
- `Oscilloscope`
- `SpectrumAnalyser`
- `WaveformGenerator`
- `Camera`

The framework now also includes extension points for:

- `SourceMeasureUnit`
- `SwitchMatrix`
- `DataAcquisition`
- `LCRMeter`
- `FrequencyCounter`
- `PowerAnalyzer`
- `VectorNetworkAnalyser`

These are intended for future bench and PXI-style drivers from vendors such as Rigol, Keysight, Tektronix, Rohde & Schwarz, NI, and Fluke Calibration.

## Procedure Primitives

Built-in reusable workflow helpers now include:

- `ramp_voltage`
- `ramp_current_load`
- `hold_and_sample`
- `sweep_and_record`
- `wait_until`
- `settle_until_stable`
- `measure_until_timeout`
- `two_dimensional_sweep`
- `binary_search_threshold`
- `step_response`
- `closed_loop_trim`

These helpers are plain Python functions, so they work inside pytest tests and in standalone scripts.

## Adding New Drivers

1. Create a class inheriting from the appropriate base class, for example `PowerSupply`.
2. Implement abstract methods using `self.transport.write()` and `self.transport.query_float()` or equivalent transport helpers.
3. Register the driver with either an entry point or inline registration:

```python
from labframe.instrument.registry import register_driver

@register_driver("myco.psu2000")
class MyPSU2000(PowerSupply):
    ...
```

You can also register directly:

```python
from labframe.instrument.registry import get_registry

get_registry().register("myco.psu2000", MyPSU2000)
```

4. Add the registered driver to `labframe.yaml`.
5. The instrument becomes available as a pytest fixture immediately.

Third-party packages can also expose drivers with:

```toml
[project.entry-points."labframe.drivers"]
"myco.psu2000" = "myco_labframe:MyPSU2000"
```

For non-SCPI devices like cameras or thermal imagers, inherit from `Instrument` directly, implement `connect`, `disconnect`, `identify`, and `reset`, and add any custom APIs you need.

## Reporting

- Rich console updates are emitted by procedure helpers such as `hold_and_sample` and `sweep_and_record`.
- `--labframe-html report.html` writes a self-contained single-file HTML report.
- If `pytest-html` is installed, the framework can coexist with it; CSV/JSON exports come from `DataCollector`.

## Safety

`SafetyMonitor` runs in the background during pytest sessions. On a safety violation it can warn, fail the test flow, or execute a coordinated shutdown in this order:

1. Disable PSU outputs
2. Disable DC load inputs
3. Disable signal generator outputs
