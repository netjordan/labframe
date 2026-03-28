"""Thread-safe measurement data collection."""

from __future__ import annotations

import json
import threading
import time
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from statistics import mean, pstdev
from typing import Any

import pandas as pd


@dataclass
class DataCollector:
    """Thread-safe collector for timestamped measurement rows."""

    test_name: str = "standalone"
    _rows: list[dict[str, Any]] = field(default_factory=list, init=False)
    _lock: threading.Lock = field(default_factory=threading.Lock, init=False)
    _start_monotonic: float | None = field(default=None, init=False)

    def record(self, **kwargs: Any) -> None:
        """Record a row with timestamp, test name, and elapsed seconds."""
        now = time.time()
        mono = time.monotonic()
        with self._lock:
            if self._start_monotonic is None:
                self._start_monotonic = mono
            row = {
                "timestamp": datetime.fromtimestamp(now, tz=timezone.utc).astimezone().isoformat(),
                "test_name": self.test_name,
                "elapsed_s": mono - self._start_monotonic,
            }
            row.update(kwargs)
            self._rows.append(row)

    def to_dataframe(self) -> pd.DataFrame:
        """Convert collected rows to a pandas DataFrame."""
        with self._lock:
            return pd.DataFrame(list(self._rows))

    def to_csv(self, path: str) -> None:
        """Write collected data to CSV."""
        Path(path).parent.mkdir(parents=True, exist_ok=True)
        self.to_dataframe().to_csv(path, index=False)

    def to_json(self, path: str) -> None:
        """Write collected data to JSON."""
        Path(path).parent.mkdir(parents=True, exist_ok=True)
        with Path(path).open("w", encoding="utf-8") as handle:
            json.dump(self._snapshot(), handle, indent=2)

    def summary(self) -> dict[str, dict[str, float]]:
        """Return min, max, mean, and std for numeric columns."""
        rows = self._snapshot()
        if not rows:
            return {}
        numeric: dict[str, list[float]] = {}
        for row in rows:
            for key, value in row.items():
                if isinstance(value, (int, float)) and not isinstance(value, bool):
                    numeric.setdefault(key, []).append(float(value))
        return {
            key: {
                "min": min(values),
                "max": max(values),
                "mean": mean(values),
                "std": pstdev(values) if len(values) > 1 else 0.0,
            }
            for key, values in numeric.items()
        }

    def _snapshot(self) -> list[dict[str, Any]]:
        with self._lock:
            return [dict(row) for row in self._rows]
