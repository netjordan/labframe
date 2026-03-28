"""Reusable high-level test procedure primitives."""

from __future__ import annotations

import time
from collections.abc import Callable

from labframe.instrument.base import DCLoad, Instrument, PowerSupply
from labframe.reporting.console import update_live_table


def _inclusive_values(start: float, stop: float, step: float) -> list[float]:
    if step == 0:
        raise ValueError("step must be non-zero")
    values: list[float] = []
    current = start
    if step > 0:
        while current <= stop + (step / 1000):
            values.append(round(current, 10))
            current += step
    else:
        while current >= stop + (step / 1000):
            values.append(round(current, 10))
            current += step
    return values


def _sleep_if_needed(delay_s: float) -> None:
    if delay_s > 0:
        time.sleep(delay_s)


def ramp_voltage(
    supply: PowerSupply,
    channel: int,
    start: float,
    stop: float,
    step: float,
    step_delay: float = 0.5,
    on_step: Callable[[float], None] | None = None,
) -> None:
    """Ramp PSU voltage from start to stop in increments."""
    for value in _inclusive_values(start, stop, step):
        supply.set_voltage(channel, value)
        if on_step is not None:
            on_step(value)
        _sleep_if_needed(step_delay)


def ramp_current_load(
    load: DCLoad,
    start: float,
    stop: float,
    step: float,
    step_delay: float = 0.5,
    on_step: Callable[[float], None] | None = None,
) -> None:
    """Ramp DC load current draw from start to stop."""
    for value in _inclusive_values(start, stop, step):
        load.set_current(value)
        if on_step is not None:
            on_step(value)
        _sleep_if_needed(step_delay)


def hold_and_sample(
    instruments: list[Instrument],
    measurements: list[Callable[[], float]],
    duration: float,
    interval: float,
) -> list[dict[str, float]]:
    """Collect measurements from multiple instruments for a fixed duration."""
    _ = instruments
    rows: list[dict[str, float]] = []
    start = time.monotonic()
    index = 0
    while time.monotonic() - start < duration:
        row = {"sample": float(index)}
        for i, measure in enumerate(measurements, start=1):
            row[f"m{i}"] = float(measure())
        rows.append(row)
        update_live_table(rows[-1])
        _sleep_if_needed(interval)
        index += 1
    return rows


def sweep_and_record(
    control: Callable[[float], None],
    values: list[float],
    measurements: dict[str, Callable[[], float]],
    step_delay: float = 0.5,
) -> list[dict[str, float]]:
    """Generic sweep over values and record named measurements."""
    rows: list[dict[str, float]] = []
    for value in values:
        control(value)
        _sleep_if_needed(step_delay)
        row = {"setpoint": value}
        for name, measure in measurements.items():
            row[name] = float(measure())
        rows.append(row)
        update_live_table(rows[-1])
    return rows


def wait_until(
    measurement: Callable[[], float],
    predicate: Callable[[float], bool],
    timeout_s: float,
    interval_s: float = 0.1,
) -> float:
    """Poll a measurement until a predicate passes or timeout is reached."""
    deadline = time.monotonic() + timeout_s
    last_value = measurement()
    while True:
        if predicate(last_value):
            return last_value
        if time.monotonic() >= deadline:
            raise TimeoutError(f"Timed out waiting for predicate, last value={last_value}")
        _sleep_if_needed(interval_s)
        last_value = measurement()


def settle_until_stable(
    measurement: Callable[[], float],
    window_s: float,
    tolerance: float,
    timeout_s: float,
    interval_s: float = 0.1,
) -> list[float]:
    """Collect samples until the measurement remains within tolerance for the full window."""
    deadline = time.monotonic() + timeout_s
    samples: list[tuple[float, float]] = []
    while True:
        now = time.monotonic()
        value = float(measurement())
        samples.append((now, value))
        window_start = now - window_s
        samples = [(ts, sample) for ts, sample in samples if ts >= window_start]
        values = [sample for _, sample in samples]
        if values and (max(values) - min(values) <= tolerance) and (samples[-1][0] - samples[0][0] >= window_s):
            return values
        if now >= deadline:
            raise TimeoutError(f"Timed out waiting for stability, last values={values}")
        _sleep_if_needed(interval_s)


def measure_until_timeout(
    measurements: dict[str, Callable[[], float]],
    duration_s: float,
    interval_s: float = 0.1,
) -> list[dict[str, float]]:
    """Collect named measurements for a fixed duration."""
    rows: list[dict[str, float]] = []
    start = time.monotonic()
    while True:
        elapsed = time.monotonic() - start
        row = {"elapsed_s": elapsed}
        for name, measure in measurements.items():
            row[name] = float(measure())
        rows.append(row)
        update_live_table(rows[-1])
        if elapsed >= duration_s:
            return rows
        _sleep_if_needed(interval_s)


def two_dimensional_sweep(
    x_control: Callable[[float], None],
    x_values: list[float],
    y_control: Callable[[float], None],
    y_values: list[float],
    measurements: dict[str, Callable[[], float]],
    step_delay: float = 0.1,
) -> list[dict[str, float]]:
    """Perform a nested sweep over two independent controls."""
    rows: list[dict[str, float]] = []
    for x_value in x_values:
        x_control(x_value)
        for y_value in y_values:
            y_control(y_value)
            _sleep_if_needed(step_delay)
            row = {"x": x_value, "y": y_value}
            for name, measure in measurements.items():
                row[name] = float(measure())
            rows.append(row)
            update_live_table(rows[-1])
    return rows


def binary_search_threshold(
    control: Callable[[float], None],
    measure_pass_fail: Callable[[], bool],
    low: float,
    high: float,
    tolerance: float,
    settle_s: float = 0.1,
    max_iterations: int = 32,
) -> float:
    """Find the pass/fail threshold of a control value using binary search."""
    lo = low
    hi = high
    for _ in range(max_iterations):
        midpoint = (lo + hi) / 2.0
        control(midpoint)
        _sleep_if_needed(settle_s)
        if measure_pass_fail():
            lo = midpoint
        else:
            hi = midpoint
        if abs(hi - lo) <= tolerance:
            return (lo + hi) / 2.0
    return (lo + hi) / 2.0


def step_response(
    control_step: Callable[[], None],
    measurements: dict[str, Callable[[], float]],
    pre_s: float,
    post_s: float,
    interval_s: float = 0.05,
) -> list[dict[str, float]]:
    """Capture measurements before and after a control step."""
    rows: list[dict[str, float]] = []
    start = time.monotonic()
    while time.monotonic() - start < pre_s:
        row = {"phase": "pre", "elapsed_s": time.monotonic() - start}
        for name, measure in measurements.items():
            row[name] = float(measure())
        rows.append(row)
        update_live_table(rows[-1])
        _sleep_if_needed(interval_s)
    control_step()
    post_start = time.monotonic()
    while time.monotonic() - post_start < post_s:
        row = {"phase": "post", "elapsed_s": time.monotonic() - post_start}
        for name, measure in measurements.items():
            row[name] = float(measure())
        rows.append(row)
        update_live_table(rows[-1])
        _sleep_if_needed(interval_s)
    return rows


def closed_loop_trim(
    control: Callable[[float], None],
    measure: Callable[[], float],
    target: float,
    tolerance: float,
    initial: float,
    step: float,
    max_iterations: int = 32,
    settle_s: float = 0.1,
) -> dict[str, float]:
    """Trim a control variable toward a target measurement using proportional step reduction."""
    current_control = initial
    current_step = abs(step)
    if current_step == 0:
        raise ValueError("step must be non-zero")
    for iteration in range(max_iterations):
        control(current_control)
        _sleep_if_needed(settle_s)
        measured = float(measure())
        error = target - measured
        if abs(error) <= tolerance:
            return {"control": current_control, "measured": measured, "iterations": float(iteration + 1)}
        direction = 1.0 if error > 0 else -1.0
        current_control += direction * current_step
        current_step = max(current_step / 2.0, tolerance / 2.0)
    return {"control": current_control, "measured": float(measure()), "iterations": float(max_iterations)}
