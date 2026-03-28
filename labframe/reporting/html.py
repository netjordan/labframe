"""Self-contained HTML report generation."""

from __future__ import annotations

import json
from html import escape
from pathlib import Path
from typing import Any

INLINE_CHART_JS = """
class Chart {
  constructor(ctx, cfg) {
    const canvas = ctx;
    const chart = cfg.data || {};
    const labels = chart.labels || [];
    const datasets = chart.datasets || [];
    const values = datasets.flatMap(ds => ds.data || []);
    const min = Math.min(...values, 0);
    const max = Math.max(...values, 1);
    const width = canvas.width = 720;
    const height = canvas.height = 240;
    const c = canvas.getContext("2d");
    c.clearRect(0, 0, width, height);
    c.fillStyle = "#ffffff";
    c.fillRect(0, 0, width, height);
    c.strokeStyle = "#cccccc";
    c.strokeRect(40, 20, width - 60, height - 50);
    datasets.forEach((ds, idx) => {
      c.strokeStyle = ds.borderColor || ["#005f73","#bb3e03","#0a9396","#9b2226"][idx % 4];
      c.lineWidth = 2;
      c.beginPath();
      ds.data.forEach((point, i) => {
        const x = 40 + ((width - 60) * i) / Math.max(ds.data.length - 1, 1);
        const y = 20 + (height - 50) * (1 - ((point - min) / Math.max(max - min, 1e-9)));
        if (i === 0) c.moveTo(x, y);
        else c.lineTo(x, y);
      });
      c.stroke();
    });
    c.fillStyle = "#222";
    c.font = "12px sans-serif";
    c.fillText(String(labels[0] ?? ""), 40, height - 10);
    c.fillText(String(labels[labels.length - 1] ?? ""), width - 80, height - 10);
    c.fillText(String(max.toFixed(3)), 5, 30);
    c.fillText(String(min.toFixed(3)), 5, height - 30);
  }
}
"""


def generate_html_report(results: list[dict[str, Any]], path: str) -> Path:
    """Generate a single-file HTML report."""
    rows = []
    for result in results:
        data = result.get("data", [])
        columns = sorted({key for row in data for key in row.keys()}) if data else []
        chart_column = next((col for col in columns if col not in {"timestamp", "test_name"}), None)
        chart_payload = {
            "labels": [str(row.get("elapsed_s", idx)) for idx, row in enumerate(data)],
            "datasets": (
                [{"label": chart_column, "data": [row.get(chart_column, 0) for row in data]}]
                if chart_column is not None
                else []
            ),
        }
        table_header = "".join(f"<th>{escape(col)}</th>" for col in columns)
        table_rows = "".join(
            "<tr>" + "".join(f"<td>{escape(str(row.get(col, '')))}</td>" for col in columns) + "</tr>" for row in data
        )
        rows.append(
            f"""
            <section>
              <h2>{escape(str(result.get("name", "")))}</h2>
              <p>Status: <strong>{escape(str(result.get("outcome", "")))}</strong></p>
              <p>Parameters: {escape(json.dumps(result.get("parameters", {}), sort_keys=True))}</p>
              <canvas id="chart_{escape(str(result.get("name", ""))).replace(' ', '_')}"></canvas>
              <table>
                <thead><tr>{table_header}</tr></thead>
                <tbody>{table_rows}</tbody>
              </table>
              <script>
                new Chart(document.getElementById("chart_{escape(str(result.get("name", ""))).replace(' ', '_')}"), {{
                  type: "line",
                  data: {json.dumps(chart_payload)}
                }});
              </script>
            </section>
            """
        )
    html = f"""<!doctype html>
<html>
<head>
  <meta charset="utf-8">
  <title>labframe report</title>
  <style>
    body {{ font-family: sans-serif; margin: 2rem; }}
    section {{ border: 1px solid #ddd; padding: 1rem; margin-bottom: 1rem; }}
    pre {{ background: #f6f6f6; padding: 1rem; overflow-x: auto; }}
    table {{ width: 100%; border-collapse: collapse; margin-top: 1rem; }}
    th, td {{ border: 1px solid #ddd; padding: 0.4rem; font-size: 0.9rem; }}
  </style>
  <script>{INLINE_CHART_JS}</script>
</head>
<body>
  <h1>labframe report</h1>
  {''.join(rows)}
</body>
</html>
"""
    out = Path(path)
    out.write_text(html, encoding="utf-8")
    return out
