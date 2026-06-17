"""Generate a methodology-only PDF for the standalone ABS simulator."""

from __future__ import annotations

from datetime import datetime
from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import inch
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle


ROOT = Path(__file__).resolve().parent
OUTPUT_DIR = ROOT / "outputs"
PDF_PATH = OUTPUT_DIR / "darmm_abs_simulation_methodology.pdf"


def p(text: str, style: ParagraphStyle) -> Paragraph:
    return Paragraph(text.replace("\n", "<br/>"), style)


def table(rows: list[list[str]], widths: list[float] | None = None) -> Table:
    t = Table(rows, colWidths=widths, repeatRows=1)
    t.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1f2937")),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                ("FONTSIZE", (0, 0), (-1, -1), 8),
                ("GRID", (0, 0), (-1, -1), 0.25, colors.HexColor("#cbd5e1")),
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#f8fafc")]),
                ("LEFTPADDING", (0, 0), (-1, -1), 6),
                ("RIGHTPADDING", (0, 0), (-1, -1), 6),
                ("TOPPADDING", (0, 0), (-1, -1), 5),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
            ]
        )
    )
    return t


def build_pdf() -> Path:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    styles = getSampleStyleSheet()
    styles.add(ParagraphStyle(name="TitleCenter", parent=styles["Title"], alignment=TA_CENTER, fontSize=20, leading=25))
    styles.add(ParagraphStyle(name="Formula", parent=styles["Code"], fontName="Courier", fontSize=8, leading=10, backColor=colors.HexColor("#f8fafc"), borderPadding=6))

    doc = SimpleDocTemplate(
        str(PDF_PATH),
        pagesize=A4,
        rightMargin=0.6 * inch,
        leftMargin=0.6 * inch,
        topMargin=0.55 * inch,
        bottomMargin=0.55 * inch,
        title="DARMM ABS Simulation Methodology",
    )

    story = []
    story.append(Paragraph("DARMM-Calibrated Agent-Based Simulation Methodology V2", styles["TitleCenter"]))
    story.append(Spacer(1, 0.15 * inch))
    story.append(p(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M')}", styles["BodyText"]))
    story.append(Spacer(1, 0.12 * inch))

    story.append(Paragraph("1. Methodological Purpose", styles["Heading1"]))
    story.append(p(
        "This methodology defines a standalone agent-based simulation for studying how synthetic MSME decision-makers respond to DARMM-inspired digital transformation recommendations. "
        "The simulator is designed for academic experimentation, scenario analysis, sensitivity analysis, and digital maturity forecasting. It treats DARMM as an external conceptual framework only.",
        styles["BodyText"],
    ))

    story.append(Paragraph("2. Isolation and Data Policy", styles["Heading1"]))
    story.append(p(
        "The simulation is completely isolated from the production DARMM application. It does not connect to Firebase, read production data, write production data, import application modules, modify source code, alter UI components, create migrations, or interact with authentication systems. "
        "All MSME profiles, maturity values, recommendations, adoption decisions, project histories, and results are synthetic.",
        styles["BodyText"],
    ))

    story.append(Paragraph("3. Unit of Analysis", styles["Heading1"]))
    story.append(p(
        "The primary unit of analysis is a virtual MSME represented by an autonomous decision-maker agent. Each agent evaluates a set of synthetic digital transformation recommendations at monthly time steps and decides whether to adopt them based on budget, risk, strategic alignment, expected maturity gain, implementation complexity, available capacity, and industry relevance.",
        styles["BodyText"],
    ))

    story.append(Paragraph("4. Agent Definitions", styles["Heading1"]))
    story.append(table(
        [
            ["Agent type", "Behavioral assumptions"],
            ["Conservative Owner", "Low risk tolerance, strong cost sensitivity, preference for low-cost interventions, and slower adoption tempo."],
            ["Growth-Oriented Owner", "Higher investment willingness, stronger scalability preference, higher risk tolerance, and faster adoption tempo."],
            ["Operations Manager", "Prioritizes operational efficiency, process optimization, automation, and practical implementation feasibility."],
            ["Quality Manager", "Prioritizes standardization, quality control, Lean Six Sigma initiatives, and process consistency."],
        ],
        [1.8 * inch, 4.7 * inch],
    ))
    story.append(Spacer(1, 0.1 * inch))
    story.append(p(
        "Each agent has the following attributes: budget, risk_tolerance, implementation_capacity, digital_level, lss_level, digital_progress, lss_progress, leadership_commitment, employee_resistance, digital_skills_index, change_fatigue, competitive_pressure, government_support_access, vendor_ecosystem_availability, management_quality, technology_readiness, peer_influence, adoption_history, organization_size, and industry_type. "
        "Organization size is sampled as micro, small, or medium. Industry is sampled from manufacturing, retail, food processing, logistics, services, construction, healthcare, and agriculture.",
        styles["BodyText"],
    ))

    story.append(Paragraph("5. Recommendation Library", styles["Heading1"]))
    story.append(p(
        "The recommendation library is generated synthetically and reproducibly from a random seed. Each recommendation has: recommendation_id, title, category, implementation_cost, expected_maturity_gain, implementation_time, risk_level, complexity, scalability_value, efficiency_value, quality_value, and relevant_industries.",
        styles["BodyText"],
    ))
    story.append(table(
        [
            ["Categories"],
            ["Lean Six Sigma; Process Automation; Digital Inventory; IoT Monitoring; Data Analytics; ERP Integration; Workforce Training; Quality Management; Predictive Maintenance; Supply Chain Digitization"],
        ],
        [6.5 * inch],
    ))

    story.append(Paragraph("6. Decision Model", styles["Heading1"]))
    story.append(p("For each recommendation, each agent computes normalized decision factors:", styles["BodyText"]))
    story.append(p(
        "affordability = min(1, available_budget / adjusted_implementation_cost)\n"
        "risk_fit = 1 - max(0, adjusted_risk - agent_risk_tolerance)\n"
        "capacity_fit = min(1, implementation_capacity / adjusted_complexity)\n"
        "maturity_value = min(1, expected_gain / remaining_maturity_room * 8)\n"
        "industry_fit = 1.0 for high relevance, 0.55 otherwise",
        styles["Formula"],
    ))
    story.append(Spacer(1, 0.08 * inch))
    story.append(p("The weighted utility score is then calculated as:", styles["BodyText"]))
    story.append(p(
        "utility =\n"
        "  w_cost * affordability\n"
        "+ w_gain * maturity_value\n"
        "+ w_risk * risk_fit\n"
        "+ w_complexity * (1 - adjusted_complexity)\n"
        "+ w_capacity * capacity_fit\n"
        "+ w_industry * industry_fit\n"
        "+ strategic_priority_terms",
        styles["Formula"],
    ))
    story.append(Spacer(1, 0.08 * inch))
    story.append(p("Adoption probability is produced using a logistic transform:", styles["BodyText"]))
    story.append(p(
        "adoption_probability = logistic((utility - 0.52) * 6) * agent_tempo * scenario_adoption_multiplier\n"
        "where logistic(x) = 1 / (1 + exp(-x))",
        styles["Formula"],
    ))
    story.append(p(
        "A recommendation is adopted only if the agent has sufficient budget and minimum implementation capacity, and a random draw is less than or equal to the adoption probability. "
        "This preserves stochastic variation while keeping adoption behavior tied to transparent assumptions.",
        styles["BodyText"],
    ))

    story.append(Paragraph("7. Monthly Simulation Procedure", styles["Heading1"]))
    story.append(table(
        [
            ["Step", "Monthly operation"],
            ["1", "Agents complete projects whose implementation time has elapsed."],
            ["2", "Completed projects increase digital maturity by realized gain with diminishing returns near maturity 100."],
            ["3", "Budgets and implementation capacity refresh partially."],
            ["4", "Each agent receives a sampled set of candidate recommendations."],
            ["5", "Each recommendation is evaluated using the utility model."],
            ["6", "Agents decide whether to adopt based on feasibility and stochastic adoption probability."],
            ["7", "Adopted projects consume budget and implementation capacity."],
            ["8", "Decisions, active projects, completions, maturity, and budget state are recorded."],
        ],
        [0.55 * inch, 5.95 * inch],
    ))

    story.append(Paragraph("8. Maturity Update", styles["Heading1"]))
    story.append(p(
        "Maturity gains are not applied immediately. Each adopted recommendation becomes an active project and realizes value after its implementation_time. The realized maturity gain is adjusted by scenario success conditions and diminishing returns:",
        styles["BodyText"],
    ))
    story.append(p(
        "diminishing_return = max(0.20, (100 - current_maturity) / 100)\n"
        "realized_gain = expected_maturity_gain * scenario_success_multiplier * diminishing_return\n"
        "new_maturity = min(100, current_maturity + realized_gain)",
        styles["Formula"],
    ))

    story.append(Paragraph("9. Scenario Design", styles["Heading1"]))
    story.append(p(
        "Scenarios modify the operating environment through cost_multiplier, risk_multiplier, complexity_multiplier, gain_multiplier, adoption_multiplier, success_multiplier, and budget_refresh_multiplier.",
        styles["BodyText"],
    ))
    story.append(table(
        [
            ["Scenario", "Interpretation"],
            ["baseline", "Stable market and normal funding conditions."],
            ["economic_downturn", "Reduced liquidity, higher risk perception, and slower adoption."],
            ["increased_government_funding", "Subsidies and technical assistance reduce cost pressure."],
            ["workforce_shortages", "Lower implementation capacity and more difficult execution."],
            ["rapid_technology_adoption", "Favorable ecosystem learning increases adoption and benefits."],
            ["supply_chain_disruptions", "Higher urgency but greater execution risk and cost."],
            ["market_expansion_opportunities", "Growth incentives increase budgets and willingness to adopt."],
        ],
        [2.2 * inch, 4.3 * inch],
    ))

    story.append(Paragraph("10. Experiment Design", styles["Heading1"]))
    story.append(p(
        "Supported synthetic population sizes are 100, 1,000, 10,000, and 100,000 MSMEs. Supported horizons are 12, 24, and 36 months. "
        "Monte Carlo runs repeat the experiment using incremented random seeds. Sensitivity analysis varies selected parameters, including adoption_multiplier and cost_multiplier, to estimate how outcomes change when core assumptions shift.",
        styles["BodyText"],
    ))

    story.append(Paragraph("11. Output Metrics", styles["Heading1"]))
    story.append(p(
        "The simulator calculates average maturity improvement, adoption rates, recommendation success rates, budget utilization, category-wise adoption, maturity distributions, implementation timelines, ROI proxy estimates, adoption bottlenecks, scenario comparisons, and target maturity probabilities.",
        styles["BodyText"],
    ))
    story.append(p(
        "ROI proxy = realized_maturity_gain / implementation_cost",
        styles["Formula"],
    ))

    story.append(Paragraph("12. Reproducibility", styles["Heading1"]))
    story.append(p(
        "Experiments are reproducible through explicit configuration: number of MSMEs, horizon, scenario, random seed, recommendation library size, target maturity, and Monte Carlo run count. "
        "The simulator writes local CSV, JSON, Markdown, HTML, SVG/PNG, and PDF outputs into the standalone outputs directory.",
        styles["BodyText"],
    ))

    story.append(Paragraph("13. Limitations", styles["Heading1"]))
    story.append(p(
        "The model is based on synthetic assumptions rather than observed MSME behavior. It is suitable for method exploration, classroom demonstration, academic prototyping, and hypothesis generation. "
        "Operational forecasting would require empirical calibration, validation against real transformation outcomes, and expert review of category-specific maturity gains and costs.",
        styles["BodyText"],
    ))

    story.append(Paragraph("14. File Location", styles["Heading1"]))
    story.append(p(f"Methodology PDF path: {PDF_PATH}", styles["BodyText"]))

    doc.build(story)
    return PDF_PATH


if __name__ == "__main__":
    print(build_pdf())
