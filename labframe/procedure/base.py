"""Procedure base helpers."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any


@dataclass
class Procedure:
    """Simple reusable procedure container."""

    name: str
    context: dict[str, Any] = field(default_factory=dict)
