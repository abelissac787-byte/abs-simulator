"""Local static dashboard generation."""

from __future__ import annotations

from pathlib import Path

import pandas as pd


def generate_dashboard(metrics: dict, scenario_frame: pd.DataFrame | None, plot_paths: list[Path], output_dir: Path) -> Path:
    output_dir.mkdir(parents=True, exist_ok=True)
    cards = [
        ("Composite Maturity", metrics["average_composite_maturity"]),
        ("Digital Improvement", metrics["average_digital_level_improvement"]),
        ("LSS Improvement", metrics["average_lss_level_improvement"]),
        ("Target Probability", metrics["probability_reaching_target"]),
        ("Adoption Rate", metrics["adoption_rate"]),
        ("Budget Utilization", metrics["budget_utilization_ratio"]),
    ]
    plot_html = "\n".join(f'<section><img src="{path.name}" alt="{path.stem}"></section>' for path in plot_paths)
    scenario_html = ""
    if scenario_frame is not None and not scenario_frame.empty:
        scenario_html = scenario_frame.to_html(index=False, classes="table")

    html = f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <title>DARMM ABS Simulator Dashboard</title>
  <style>
    body {{ font-family: Arial, sans-serif; margin: 32px; color: #202124; background: #f7f8fa; }}
    h1, h2 {{ margin-bottom: 12px; }}
    .grid {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(180px, 1fr)); gap: 12px; margin: 20px 0; }}
    .card {{ background: white; border: 1px solid #dde1e6; border-radius: 8px; padding: 16px; }}
    .label {{ color: #5f6368; font-size: 13px; }}
    .value {{ font-size: 28px; font-weight: 700; margin-top: 8px; }}
    section {{ background: white; border: 1px solid #dde1e6; border-radius: 8px; margin: 18px 0; padding: 14px; }}
    img {{ max-width: 100%; height: auto; display: block; }}
    table {{ border-collapse: collapse; width: 100%; background: white; }}
    th, td {{ border: 1px solid #dde1e6; padding: 8px; text-align: left; }}
  </style>
</head>
<body>
  <h1>DARMM-Calibrated ABS Simulator V2</h1>
  <p>Standalone synthetic research dashboard for Digital Maturity x Lean Six Sigma Maturity forecasting. No production DARMM systems are accessed.</p>
  <div class="grid">
    {''.join(f'<div class="card"><div class="label">{label}</div><div class="value">{value}</div></div>' for label, value in cards)}
  </div>
  <h2>Visualizations</h2>
  {plot_html}
  <h2>Scenario Comparison</h2>
  {scenario_html}
</body>
</html>
"""
    path = output_dir / "dashboard.html"
    path.write_text(html, encoding="utf-8")
    return path
