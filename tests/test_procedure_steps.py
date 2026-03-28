"""Unit tests for reusable procedure primitives."""

from __future__ import annotations

from labframe.procedure.steps import (
    binary_search_threshold,
    closed_loop_trim,
    measure_until_timeout,
    settle_until_stable,
    two_dimensional_sweep,
    wait_until,
)


def test_wait_until_returns_matching_value() -> None:
    values = iter([1.0, 2.0, 3.5])
    result = wait_until(lambda: next(values), lambda value: value >= 3.0, timeout_s=0.01, interval_s=0.0)
    assert result == 3.5


def test_settle_until_stable_returns_recent_window() -> None:
    values = iter([1.0, 1.6, 1.55, 1.52, 1.51, 1.5, 1.5, 1.49, 1.5])
    result = settle_until_stable(lambda: next(values), window_s=0.0, tolerance=0.05, timeout_s=0.1, interval_s=0.0)
    assert max(result) - min(result) <= 0.05


def test_measure_until_timeout_collects_rows() -> None:
    counter = {"value": 0}

    def read_counter() -> float:
        counter["value"] += 1
        return float(counter["value"])

    rows = measure_until_timeout({"count": read_counter}, duration_s=0.0, interval_s=0.0)
    assert len(rows) == 1
    assert rows[0]["count"] == 1.0


def test_two_dimensional_sweep_records_all_points() -> None:
    state = {"x": 0.0, "y": 0.0}
    rows = two_dimensional_sweep(
        lambda value: state.__setitem__("x", value),
        [1.0, 2.0],
        lambda value: state.__setitem__("y", value),
        [10.0, 20.0],
        {"sum": lambda: state["x"] + state["y"]},
        step_delay=0.0,
    )
    assert len(rows) == 4
    assert rows[-1]["sum"] == 22.0


def test_binary_search_threshold_finds_boundary() -> None:
    state = {"control": 0.0}
    threshold = binary_search_threshold(
        lambda value: state.__setitem__("control", value),
        lambda: state["control"] <= 2.5,
        low=0.0,
        high=5.0,
        tolerance=0.01,
        settle_s=0.0,
    )
    assert 2.49 <= threshold <= 2.51


def test_closed_loop_trim_converges() -> None:
    state = {"control": 0.0}
    result = closed_loop_trim(
        lambda value: state.__setitem__("control", value),
        lambda: state["control"] * 2.0,
        target=5.0,
        tolerance=0.2,
        initial=1.0,
        step=1.0,
        settle_s=0.0,
    )
    assert abs(result["measured"] - 5.0) <= 0.2
