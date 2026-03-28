"""Rich console helpers."""

from __future__ import annotations

from typing import Any

try:
    from rich.console import Console
    from rich.table import Table
except ImportError:  # pragma: no cover - dependency absent in some environments
    Console = None
    Table = None

_console = Console() if Console is not None else None


def update_live_table(row: dict[str, Any]) -> None:
    """Render a single-row table update to the terminal."""
    if _console is None or Table is None:
        return
    table = Table(title="labframe live sample")
    for key in row:
        table.add_column(str(key))
    table.add_row(*[str(row[key]) for key in row])
    _console.print(table)


def print_session_summary(results: list[dict[str, Any]]) -> None:
    """Print a pass/fail summary after a session."""
    if _console is None or Table is None:
        return
    table = Table(title="labframe session summary")
    table.add_column("test")
    table.add_column("outcome")
    table.add_column("details")
    for result in results:
        table.add_row(str(result.get("name", "")), str(result.get("outcome", "")), str(result.get("details", "")))
    _console.print(table)
