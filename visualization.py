"""Visualization outputs for DARMM V2 simulation results."""

from __future__ import annotations

from pathlib import Path

import pandas as pd

try:
    import matplotlib.pyplot as plt
except ModuleNotFoundError:
    plt = None


def _save(fig, output_dir: Path, filename: str) -> Path:
    output_dir.mkdir(parents=True, exist_ok=True)
    path = output_dir / filename
    fig.tight_layout()
    fig.savefig(path, dpi=150)
    plt.close(fig)
    return path


def _svg_chart(title: str, labels: list[str], values: list[float], output_dir: Path, filename: str, kind: str = "bar") -> Path:
    output_dir.mkdir(parents=True, exist_ok=True)
    width, height, margin = 920, 520, 74
    max_value = max(values) if values else 1.0
    safe_max = max(max_value, 1e-9)
    chart_w = width - margin * 2
    chart_h = height - margin * 2
    elements = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">',
        '<rect width="100%" height="100%" fill="#ffffff"/>',
        f'<text x="{margin}" y="42" font-family="Arial" font-size="24" font-weight="700">{title}</text>',
        f'<line x1="{margin}" y1="{height-margin}" x2="{width-margin}" y2="{height-margin}" stroke="#5f6368"/>',
        f'<line x1="{margin}" y1="{margin}" x2="{margin}" y2="{height-margin}" stroke="#5f6368"/>',
    ]
    if kind == "line":
        points = []
        for i, value in enumerate(values):
            x = margin + (chart_w * i / max(1, len(values) - 1))
            y = height - margin - (chart_h * value / safe_max)
            points.append(f"{x:.1f},{y:.1f}")
        elements.append(f'<polyline points="{" ".join(points)}" fill="none" stroke="#2563eb" stroke-width="3"/>')
    else:
        bar_gap = 6
        bar_w = max(4, (chart_w - bar_gap * max(0, len(values) - 1)) / max(1, len(values)))
        for i, (label, value) in enumerate(zip(labels, values)):
            bar_h = chart_h * value / safe_max
            x = margin + i * (bar_w + bar_gap)
            y = height - margin - bar_h
            elements.append(f'<rect x="{x:.1f}" y="{y:.1f}" width="{bar_w:.1f}" height="{bar_h:.1f}" fill="#2563eb"/>')
            if len(labels) <= 20:
                elements.append(f'<text x="{x:.1f}" y="{height-margin+18}" font-family="Arial" font-size="10" transform="rotate(35 {x:.1f},{height-margin+18})">{label[:20]}</text>')
    elements.append("</svg>")
    path = output_dir / filename
    path.write_text("\n".join(elements), encoding="utf-8")
    return path


def _fallback_visualizations(results: dict[str, pd.DataFrame], output_dir: Path) -> list[Path]:
    paths: list[Path] = []
    agents = results["agents"]
    decisions = results["decisions"]
    monthly = results["monthly"]
    matrix = results["matrix_evolution"]

    paths.append(_svg_chart("Composite Maturity Growth", monthly["month"].astype(str).tolist(), monthly["average_composite_maturity"].astype(float).tolist(), output_dir, "maturity_growth_curve.svg", "line"))
    state_counts = agents["final_darmm_state"].value_counts().sort_index()
    paths.append(_svg_chart("Final DARMM Matrix State Distribution", state_counts.index.tolist(), state_counts.astype(float).tolist(), output_dir, "maturity_distribution.svg"))
    transition_counts = agents.groupby(["initial_darmm_state", "final_darmm_state"]).size().sort_values(ascending=False).head(20)
    paths.append(_svg_chart("Top DARMM State Transitions", [f"{a}->{b}" for a, b in transition_counts.index], transition_counts.astype(float).tolist(), output_dir, "maturity_transition_heatmap.svg"))
    if not decisions.empty:
        adoption = decisions.groupby("category")["adopted"].mean().sort_values(ascending=False).head(20)
        paths.append(_svg_chart("Category Adoption Rates", adoption.index.tolist(), adoption.astype(float).tolist(), output_dir, "adoption_histogram.svg"))
    comparison = agents.groupby("agent_type")["composite_maturity_score"].mean().sort_values(ascending=False)
    paths.append(_svg_chart("Agent Type Composite Maturity", comparison.index.tolist(), comparison.astype(float).tolist(), output_dir, "agent_comparison.svg"))
    if not matrix.empty:
        final_month = matrix["month"].max()
        final_matrix = matrix[matrix["month"] == final_month]["darmm_state"].value_counts().sort_index()
        paths.append(_svg_chart("DARMM Matrix Evolution Final Month", final_matrix.index.tolist(), final_matrix.astype(float).tolist(), output_dir, "darmm_matrix_evolution.svg"))
    return paths


def generate_visualizations(results: dict[str, pd.DataFrame], output_dir: Path) -> list[Path]:
    if plt is None:
        return _fallback_visualizations(results, output_dir)

    paths: list[Path] = []
    agents = results["agents"]
    decisions = results["decisions"]
    monthly = results["monthly"]

    fig, ax = plt.subplots(figsize=(9, 5))
    ax.plot(monthly["month"], monthly["average_composite_maturity"], label="Composite")
    ax.set_title("Composite Maturity Growth")
    ax.set_xlabel("Month")
    ax.set_ylabel("Composite DARMM score")
    ax.legend()
    paths.append(_save(fig, output_dir, "maturity_growth_curve.png"))

    fig, ax = plt.subplots(figsize=(10, 5))
    agents["final_darmm_state"].value_counts().sort_index().plot(kind="bar", ax=ax)
    ax.set_title("Final DARMM Matrix State Distribution")
    ax.set_xlabel("DARMM state")
    ax.set_ylabel("MSMEs")
    ax.tick_params(axis="x", rotation=45)
    paths.append(_save(fig, output_dir, "maturity_distribution.png"))

    fig, ax = plt.subplots(figsize=(10, 6))
    heat = agents.groupby(["final_lss_level", "final_digital_level"]).size().unstack(fill_value=0)
    ax.imshow(heat.values, cmap="Blues")
    ax.set_xticks(range(len(heat.columns)), heat.columns)
    ax.set_yticks(range(len(heat.index)), heat.index)
    ax.set_title("Final DARMM Matrix Heatmap")
    for y in range(heat.shape[0]):
        for x in range(heat.shape[1]):
            ax.text(x, y, int(heat.values[y, x]), ha="center", va="center")
    paths.append(_save(fig, output_dir, "maturity_transition_heatmap.png"))

    if not decisions.empty:
        fig, ax = plt.subplots(figsize=(10, 5))
        decisions.groupby("category")["adopted"].mean().sort_values().tail(20).plot(kind="barh", ax=ax)
        ax.set_title("Category Adoption Rate")
        ax.set_xlabel("Adoption rate")
        paths.append(_save(fig, output_dir, "adoption_histogram.png"))

    fig, ax = plt.subplots(figsize=(9, 5))
    agents.groupby("agent_type")["composite_maturity_score"].mean().sort_values().plot(kind="barh", ax=ax)
    ax.set_title("Agent Type Composite Maturity")
    ax.set_xlabel("Composite maturity score")
    paths.append(_save(fig, output_dir, "agent_comparison.png"))
    return paths


def plot_scenario_comparison(scenario_frame: pd.DataFrame, output_dir: Path) -> Path:
    if plt is None:
        values = scenario_frame.set_index("scenario")["average_composite_maturity"].sort_values(ascending=False)
        return _svg_chart("Scenario Comparison", values.index.tolist(), values.astype(float).tolist(), output_dir, "scenario_comparison.svg")

    fig, ax = plt.subplots(figsize=(10, 5))
    scenario_frame.set_index("scenario")["average_composite_maturity"].sort_values().plot(kind="barh", ax=ax)
    ax.set_title("Scenario Comparison")
    ax.set_xlabel("Average composite maturity")
    return _save(fig, output_dir, "scenario_comparison.png")

