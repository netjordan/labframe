"""Export helpers for collected data."""

from __future__ import annotations

from pathlib import Path

from .collector import DataCollector


def export_csv(collector: DataCollector, path: str) -> Path:
    """Export collector data as CSV."""
    collector.to_csv(path)
    return Path(path)


def export_json(collector: DataCollector, path: str) -> Path:
    """Export collector data as JSON."""
    collector.to_json(path)
    return Path(path)
