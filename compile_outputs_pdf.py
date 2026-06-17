"""Compile simulator outputs into a single local PDF report."""

from __future__ import annotations

import json
from datetime import datetime
from html import escape
from pathlib import Path

import pandas as pd
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import inch
from reportlab.pdfgen import canvas
from reportlab.platypus import (
    Flowable,
    PageBreak,
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)


ROOT = Path(__file__).resolve().parent
OUTPUT_DIR = ROOT / "outputs"
PDF_PATH = OUTPUT_DIR / "darmm_abs_simulation_report.pdf"


def read_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}


def read_csv(path: Path) -> pd.DataFrame:
    return pd.read_csv(path) if path.exists() else pd.DataFrame()


def para(text: str, style) -> Paragraph:
    return Paragraph(escape(str(text)).replace("\n", "<br/>"), style)


def dataframe_table(df: pd.DataFrame, max_rows: int = 12, max_cols: int = 6) -> Table:
    if df.empty:
        return Table([["No data available"]])
    view = df.head(max_rows).iloc[:, :max_cols].copy()
    for col in view.columns:
        if pd.api.types.is_numeric_dtype(view[col]):
            view[col] = view[col].map(lambda value: f"{value:.4g}" if pd.notna(value) else "")
        else:
            view[col] = view[col].astype(str).map(lambda value: value[:42])
    data = [list(view.columns)] + view.astype(str).values.tolist()
    table = Table(data, repeatRows=1)
    table.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1f2937")),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                ("FONTSIZE", (0, 0), (-1, -1), 7),
                ("GRID", (0, 0), (-1, -1), 0.25, colors.HexColor("#cbd5e1")),
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#f8fafc")]),
            ]
        )
    )
    return table


def draw_bar_chart(c: canvas.Canvas, title: str, labels: list[str], values: list[float], x: float, y: float, width: float, height: float) -> None:
    c.setFont("Helvetica-Bold", 11)
    c.drawString(x, y + height + 10, title)
    if not values:
        c.setFont("Helvetica", 8)
        c.drawString(x, y + height / 2, "No data available")
        return
    max_value = max(max(values), 1e-9)
    bar_gap = 3
    chart_height = height - 34
    chart_width = width
    bar_width = max(5, (chart_width - bar_gap * (len(values) - 1)) / len(values))
    c.setStrokeColor(colors.HexColor("#64748b"))
    c.line(x, y + 24, x + width, y + 24)
    c.line(x, y + 24, x, y + chart_height + 24)
    for idx, (label, value) in enumerate(zip(labels, values)):
        bar_height = chart_height * value / max_value
        bx = x + idx * (bar_width + bar_gap)
        by = y + 24
        c.setFillColor(colors.HexColor("#2563eb"))
        c.rect(bx, by, bar_width, bar_height, stroke=0, fill=1)
        if len(labels) <= 12:
            c.saveState()
            c.setFillColor(colors.HexColor("#334155"))
            c.setFont("Helvetica", 6)
            c.translate(bx + bar_width / 2, y + 4)
            c.rotate(35)
            c.drawString(0, 0, label[:18])
            c.restoreState()
    c.setFillColor(colors.HexColor("#334155"))
    c.setFont("Helvetica", 7)
    c.drawRightString(x + width, y + height - 6, f"max {max_value:.3g}")


def draw_line_chart(c: canvas.Canvas, title: str, xs: list[float], ys: list[float], x: float, y: float, width: float, height: float) -> None:
    c.setFont("Helvetica-Bold", 11)
    c.drawString(x, y + height + 10, title)
    if not ys:
        c.setFont("Helvetica", 8)
        c.drawString(x, y + height / 2, "No data available")
        return
    min_y, max_y = min(ys), max(ys)
    span_y = max(max_y - min_y, 1e-9)
    min_x, max_x = min(xs), max(xs)
    span_x = max(max_x - min_x, 1e-9)
    bottom = y + 18
    chart_height = height - 24
    c.setStrokeColor(colors.HexColor("#64748b"))
    c.line(x, bottom, x + width, bottom)
    c.line(x, bottom, x, bottom + chart_height)
    points = []
    for xv, yv in zip(xs, ys):
        px = x + width * (xv - min_x) / span_x
        py = bottom + chart_height * (yv - min_y) / span_y
        points.append((px, py))
    c.setStrokeColor(colors.HexColor("#2563eb"))
    c.setLineWidth(2)
    for start, end in zip(points, points[1:]):
        c.line(start[0], start[1], end[0], end[1])
    c.setFillColor(colors.HexColor("#2563eb"))
    for px, py in points:
        c.circle(px, py, 2, stroke=0, fill=1)
    c.setFillColor(colors.HexColor("#334155"))
    c.setFont("Helvetica", 7)
    c.drawString(x, y, f"min {min_y:.3g}")
    c.drawRightString(x + width, y, f"max {max_y:.3g}")


class ChartPage(Flowable):
    def __init__(self, charts):
        super().__init__()
        self.charts = charts

    def wrap(self, avail_width, avail_height):
        return avail_width, 7.0 * inch

    def drawOn(self, canv, x, y, _sW=0):
        current_y = y + 5.6 * inch
        for chart in self.charts:
            kind, title, labels_or_xs, values = chart
            if kind == "line":
                draw_line_chart(canv, title, labels_or_xs, values, x + 10, current_y, 6.6 * inch, 1.65 * inch)
            else:
                draw_bar_chart(canv, title, labels_or_xs, values, x + 10, current_y, 6.6 * inch, 1.65 * inch)
            current_y -= 2.25 * inch


def build_pdf() -> Path:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    metrics = read_json(OUTPUT_DIR / "metrics.json")
    config = read_json(OUTPUT_DIR / "config.json")
    agents = read_csv(OUTPUT_DIR / "agents.csv")
    decisions = read_csv(OUTPUT_DIR / "decisions.csv")
    completed = read_csv(OUTPUT_DIR / "completed_projects.csv")
    monthly = read_csv(OUTPUT_DIR / "monthly.csv")
    recommendations = read_csv(OUTPUT_DIR / "recommendations.csv")
    matrix_evolution = read_csv(OUTPUT_DIR / "matrix_evolution.csv")
    scenario = read_csv(OUTPUT_DIR / "scenario_analysis.csv")
    sensitivity = read_csv(OUTPUT_DIR / "sensitivity_analysis.csv")

    styles = getSampleStyleSheet()
    styles.add(ParagraphStyle(name="CenterTitle", parent=styles["Title"], alignment=TA_CENTER, fontSize=21, leading=26))
    styles.add(ParagraphStyle(name="Small", parent=styles["BodyText"], fontSize=8, leading=10))

    doc = SimpleDocTemplate(
        str(PDF_PATH),
        pagesize=A4,
        rightMargin=0.55 * inch,
        leftMargin=0.55 * inch,
        topMargin=0.55 * inch,
        bottomMargin=0.55 * inch,
        title="DARMM ABS Simulation Report",
    )

    story = []
    story.append(Paragraph("DARMM-Calibrated ABS Simulation Report V2", styles["CenterTitle"]))
    story.append(Spacer(1, 0.15 * inch))
    story.append(para("Standalone Digital Transformation Adoption Simulator using the two-dimensional DARMM state space: Digital Maturity x Lean Six Sigma Maturity. All data is synthetic and local to the simulator outputs folder.", styles["BodyText"]))
    story.append(Spacer(1, 0.18 * inch))

    overview_rows = [
        ["Generated", datetime.now().strftime("%Y-%m-%d %H:%M")],
        ["MSMEs", config.get("num_msmes", "")],
        ["Horizon months", config.get("horizon_months", "")],
        ["Scenario", config.get("scenario", "")],
        ["Seed", config.get("seed", "")],
        ["Target DARMM state", metrics.get("target_state", "C/L4")],
    ]
    story.append(dataframe_table(pd.DataFrame(overview_rows, columns=["Field", "Value"]), max_rows=12, max_cols=2))
    story.append(Spacer(1, 0.2 * inch))

    metric_rows = [
        ["Average composite maturity", metrics.get("average_composite_maturity", "")],
        ["Average digital level improvement", metrics.get("average_digital_level_improvement", "")],
        ["Average LSS level improvement", metrics.get("average_lss_level_improvement", "")],
        ["Digital transition rate", metrics.get("digital_transition_rate", "")],
        ["LSS transition rate", metrics.get("lss_transition_rate", "")],
        ["Probability reaching target", metrics.get("probability_reaching_target", "")],
        ["Adoption rate", metrics.get("adoption_rate", "")],
        ["Average budget utilization", metrics.get("average_budget_utilization", "")],
        ["Budget utilization ratio", metrics.get("budget_utilization_ratio", "")],
    ]
    story.append(Paragraph("Executive Metrics", styles["Heading2"]))
    story.append(dataframe_table(pd.DataFrame(metric_rows, columns=["Metric", "Value"]), max_rows=10, max_cols=2))

    story.append(PageBreak())
    story.append(Paragraph("Charts", styles["Heading1"]))
    chart_items = []
    if not monthly.empty:
        chart_items.append(("line", "Composite DARMM Maturity Growth", monthly["month"].astype(float).tolist(), monthly["average_composite_maturity"].astype(float).tolist()))
    if not decisions.empty:
        adoption = decisions.groupby("category")["adopted"].mean().sort_values(ascending=False)
        chart_items.append(("bar", "Category Adoption Rates", adoption.index.tolist(), adoption.astype(float).tolist()))
    if not agents.empty:
        agent_comparison = agents.groupby("agent_type")["composite_maturity_score"].mean().sort_values(ascending=False)
        chart_items.append(("bar", "Agent Type Composite Maturity", agent_comparison.index.tolist(), agent_comparison.astype(float).tolist()))
    story.append(ChartPage(chart_items[:3]))

    story.append(PageBreak())
    story.append(Paragraph("Scenario and Sensitivity Analysis", styles["Heading1"]))
    if not scenario.empty:
        story.append(Paragraph("Scenario Comparison", styles["Heading2"]))
        story.append(dataframe_table(scenario, max_rows=12, max_cols=5))
    if not sensitivity.empty:
        story.append(Spacer(1, 0.12 * inch))
        story.append(Paragraph("Sensitivity Analysis", styles["Heading2"]))
        story.append(dataframe_table(sensitivity, max_rows=18, max_cols=5))
        adoption_sens = sensitivity[sensitivity["parameter"] == "adoption_multiplier"]
        cost_sens = sensitivity[sensitivity["parameter"] == "cost_multiplier"]
        charts = []
        if not adoption_sens.empty:
            charts.append(("line", "Sensitivity: Adoption Multiplier", adoption_sens["value"].astype(float).tolist(), adoption_sens["average_composite_maturity"].astype(float).tolist()))
        if not cost_sens.empty:
            charts.append(("line", "Sensitivity: Cost Multiplier", cost_sens["value"].astype(float).tolist(), cost_sens["average_composite_maturity"].astype(float).tolist()))
        if not scenario.empty:
            scenario_sorted = scenario.sort_values("average_composite_maturity", ascending=False)
            charts.append(("bar", "Scenario Composite Ranking", scenario_sorted["scenario"].tolist(), scenario_sorted["average_composite_maturity"].astype(float).tolist()))
        story.append(ChartPage(charts[:3]))

    story.append(PageBreak())
    story.append(Paragraph("Adoption, ROI, and Bottlenecks", styles["Heading1"]))
    for title, key in [
        ("Category-Wise Adoption", "category_wise_adoption"),
        ("Project Success Rates", "project_success_rates"),
        ("Project Outcomes", "project_outcomes"),
        ("ROI Estimates", "roi_estimates"),
        ("Adoption Bottlenecks", "adoption_bottlenecks"),
        ("Network Effects", "network_effects"),
    ]:
        rows = sorted(metrics.get(key, {}).items(), key=lambda item: item[1], reverse=True)
        story.append(Paragraph(title, styles["Heading2"]))
        story.append(dataframe_table(pd.DataFrame(rows, columns=["Name", "Value"]), max_rows=14, max_cols=2))
        story.append(Spacer(1, 0.1 * inch))

    story.append(PageBreak())
    story.append(Paragraph("Data Tables", styles["Heading1"]))
    tables = [
        ("Monthly Timeline", monthly, 14, 8),
        ("Agent Outcomes Sample", agents, 12, 8),
        ("Completed Projects Sample", completed, 12, 8),
        ("DARMM Matrix Evolution Sample", matrix_evolution, 16, 6),
        ("Recommendation Library Sample", recommendations, 12, 8),
    ]
    for title, frame, rows, cols in tables:
        story.append(Paragraph(title, styles["Heading2"]))
        story.append(dataframe_table(frame, max_rows=rows, max_cols=cols))
        story.append(Spacer(1, 0.15 * inch))

    story.append(PageBreak())
    story.append(Paragraph("Output Inventory", styles["Heading1"]))
    inventory = []
    for path in sorted(OUTPUT_DIR.iterdir()):
        if path.is_file() and path.name != PDF_PATH.name:
            inventory.append([path.name, f"{path.stat().st_size / 1024:.1f} KB"])
    story.append(dataframe_table(pd.DataFrame(inventory, columns=["Output file", "Size"]), max_rows=40, max_cols=2))
    story.append(Spacer(1, 0.15 * inch))
    story.append(para("The full CSV and JSON outputs remain available in the same outputs directory for deeper inspection and reproducibility.", styles["Small"]))

    doc.build(story)
    return PDF_PATH


if __name__ == "__main__":
    print(build_pdf())
