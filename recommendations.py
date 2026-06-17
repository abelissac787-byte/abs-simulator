"""DARMM state-targeted synthetic recommendation generation."""

from __future__ import annotations

from dataclasses import asdict, dataclass
from typing import Iterable

import numpy as np
import pandas as pd

from config import DIGITAL_LEVELS, INDUSTRIES, LSS_LEVELS


INDUSTRY_RELEVANCE = {
    "Manufacturing": {"5S", "DMAIC", "Lean Six Sigma", "IoT Monitoring", "Quality Management", "Predictive Maintenance", "ERP Integration", "Digital Twin"},
    "Retail": {"Digital Inventory", "Data Analytics", "Supply Chain Digitization", "Process Automation", "Spreadsheet Tracking"},
    "Food Processing": {"Quality Management", "Digital Defect Logs", "IoT Monitoring", "Lean Six Sigma", "Digital Checklists"},
    "Logistics": {"Supply Chain Digitization", "Data Analytics", "Process Automation", "IoT Monitoring", "ERP Integration"},
    "Services": {"Workforce Training", "Data Analytics", "Process Automation", "ERP Integration", "AI Decision Support"},
    "Construction": {"ERP Integration", "Supply Chain Digitization", "Workforce Training", "Quality Management", "Digital Checklists"},
    "Healthcare": {"Quality Management", "Data Analytics", "Workforce Training", "Process Automation", "Data-Driven QMS"},
    "Agriculture": {"IoT Monitoring", "Digital Inventory", "Supply Chain Digitization", "Workforce Training", "Visual Management"},
}


@dataclass(frozen=True)
class RecommendationTemplate:
    title: str
    category: str
    target_digital: tuple[str, ...]
    target_lss: tuple[str, ...]
    cost: tuple[float, float]
    digital_gain: tuple[float, float]
    lss_gain: tuple[float, float]
    time: tuple[int, int]
    risk: tuple[float, float]
    complexity: tuple[float, float]
    readiness_required: float
    digital_skill_required: float
    network_sensitive: bool


@dataclass(frozen=True)
class Recommendation:
    recommendation_id: str
    title: str
    category: str
    target_digital: tuple[str, ...]
    target_lss: tuple[str, ...]
    implementation_cost: float
    expected_digital_gain: float
    expected_lss_gain: float
    implementation_time: int
    risk_level: float
    complexity: float
    technology_readiness_required: float
    digital_skill_required: float
    network_sensitive: bool
    scalability_value: float
    efficiency_value: float
    quality_value: float
    relevant_industries: tuple[str, ...]

    @property
    def expected_maturity_gain(self) -> float:
        return self.expected_digital_gain + self.expected_lss_gain

    def to_dict(self) -> dict:
        row = asdict(self)
        row["target_digital"] = ";".join(self.target_digital)
        row["target_lss"] = ";".join(self.target_lss)
        row["relevant_industries"] = ";".join(self.relevant_industries)
        return row


TEMPLATES = (
    RecommendationTemplate("5S workplace organization", "5S", ("A", "B"), ("L1", "L2"), (800, 3500), (0.0, 0.12), (0.50, 1.05), (1, 3), (0.05, 0.20), (0.10, 0.30), 0.05, 0.05, False),
    RecommendationTemplate("Visual management boards", "Visual Management", ("A", "B"), ("L1", "L2"), (600, 2800), (0.0, 0.10), (0.35, 0.80), (1, 3), (0.04, 0.18), (0.10, 0.28), 0.02, 0.02, False),
    RecommendationTemplate("Digital transformation awareness workshops", "Awareness Workshops", ("A",), ("L1", "L2"), (900, 4200), (0.18, 0.45), (0.25, 0.65), (1, 2), (0.05, 0.18), (0.12, 0.30), 0.05, 0.05, False),
    RecommendationTemplate("Paper-based process checklists", "Paper Checklists", ("A",), ("L2", "L3"), (500, 2400), (0.0, 0.08), (0.35, 0.75), (1, 3), (0.03, 0.15), (0.08, 0.25), 0.00, 0.00, False),
    RecommendationTemplate("Kaizen improvement routines", "Kaizen", ("A", "B"), ("L2", "L3"), (1200, 5200), (0.05, 0.20), (0.55, 1.15), (2, 5), (0.10, 0.30), (0.20, 0.45), 0.10, 0.10, False),
    RecommendationTemplate("Manual OEE tracking", "Manual OEE Tracking", ("A", "B"), ("L3",), (900, 3800), (0.08, 0.22), (0.45, 0.95), (2, 4), (0.08, 0.24), (0.18, 0.42), 0.10, 0.08, False),
    RecommendationTemplate("DMAIC problem-solving program", "DMAIC", ("B", "C"), ("L3", "L4"), (3500, 14000), (0.05, 0.20), (0.90, 1.70), (3, 8), (0.18, 0.45), (0.35, 0.65), 0.20, 0.15, False),
    RecommendationTemplate("Digital defect logs", "Digital Defect Logs", ("B",), ("L2", "L3"), (1800, 7200), (0.45, 0.95), (0.30, 0.70), (2, 5), (0.12, 0.32), (0.25, 0.55), 0.18, 0.18, True),
    RecommendationTemplate("Spreadsheet performance tracking", "Spreadsheet Tracking", ("B",), ("L2", "L3"), (900, 4000), (0.35, 0.75), (0.12, 0.35), (1, 4), (0.08, 0.24), (0.18, 0.45), 0.12, 0.12, False),
    RecommendationTemplate("Digital process checklists", "Digital Checklists", ("B", "C"), ("L3",), (2200, 9000), (0.55, 1.05), (0.25, 0.65), (2, 5), (0.15, 0.35), (0.30, 0.58), 0.25, 0.22, True),
    RecommendationTemplate("Digital inventory system", "Digital Inventory", ("A", "B"), ("L2", "L3"), (2500, 12000), (0.75, 1.45), (0.10, 0.35), (2, 7), (0.18, 0.45), (0.32, 0.62), 0.25, 0.20, True),
    RecommendationTemplate("Operational dashboards", "Data Analytics", ("B", "C"), ("L3", "L4"), (3500, 16000), (0.65, 1.35), (0.25, 0.65), (3, 8), (0.24, 0.58), (0.38, 0.72), 0.38, 0.35, True),
    RecommendationTemplate("Automated data collection", "Process Automation", ("B", "C"), ("L4",), (4500, 21000), (0.85, 1.70), (0.15, 0.45), (3, 9), (0.28, 0.68), (0.45, 0.80), 0.42, 0.36, True),
    RecommendationTemplate("ERP utilization improvement", "ERP Integration", ("C",), ("L3", "L4"), (12000, 54000), (1.05, 2.10), (0.45, 1.10), (6, 14), (0.42, 0.86), (0.62, 1.00), 0.55, 0.48, True),
    RecommendationTemplate("ERP-integrated QMS", "Data-Driven QMS", ("C",), ("L4",), (9000, 38000), (0.75, 1.45), (0.75, 1.55), (5, 12), (0.35, 0.75), (0.55, 0.90), 0.52, 0.42, True),
    RecommendationTemplate("Predictive quality analytics", "Predictive Quality Analytics", ("C", "D"), ("L4", "L5"), (11000, 42000), (0.95, 1.80), (0.60, 1.30), (5, 12), (0.38, 0.78), (0.58, 0.92), 0.62, 0.56, True),
    RecommendationTemplate("IoT monitoring", "IoT Monitoring", ("C", "D"), ("L3", "L4"), (7000, 30000), (1.00, 2.05), (0.25, 0.75), (4, 10), (0.35, 0.80), (0.52, 0.90), 0.58, 0.45, True),
    RecommendationTemplate("Predictive maintenance", "Predictive Maintenance", ("D",), ("L4", "L5"), (8500, 34000), (0.85, 1.65), (0.35, 0.85), (5, 12), (0.38, 0.82), (0.58, 0.95), 0.62, 0.50, True),
    RecommendationTemplate("Digital twin pilot", "Digital Twin", ("D",), ("L4", "L5"), (18000, 72000), (1.20, 2.35), (0.20, 0.55), (6, 15), (0.48, 0.92), (0.70, 1.00), 0.78, 0.64, True),
    RecommendationTemplate("Continuous optimization system", "Continuous Optimization", ("D",), ("L5",), (13000, 56000), (0.75, 1.55), (0.65, 1.30), (5, 13), (0.35, 0.78), (0.55, 0.92), 0.65, 0.55, True),
    RecommendationTemplate("AI-assisted decision support", "AI Decision Support", ("D",), ("L5",), (16000, 68000), (1.00, 2.00), (0.35, 0.90), (6, 14), (0.44, 0.88), (0.65, 0.98), 0.75, 0.65, True),
    RecommendationTemplate("Workforce digital skills training", "Workforce Training", DIGITAL_LEVELS, LSS_LEVELS, (1200, 6500), (0.20, 0.60), (0.15, 0.45), (1, 5), (0.06, 0.25), (0.15, 0.42), 0.05, 0.00, False),
    RecommendationTemplate("Supplier/customer digitization", "Supply Chain Digitization", ("B", "C", "D"), ("L3", "L4"), (6000, 26000), (0.75, 1.60), (0.10, 0.45), (4, 10), (0.30, 0.72), (0.45, 0.86), 0.45, 0.35, True),
)


def category_relevance(category: str, industry: str) -> float:
    return 1.0 if category in INDUSTRY_RELEVANCE.get(industry, set()) else 0.58


def state_relevance(recommendation: Recommendation, digital_level: str, lss_level: str) -> float:
    digital_fit = 1.0 if digital_level in recommendation.target_digital else 0.45
    lss_fit = 1.0 if lss_level in recommendation.target_lss else 0.45
    return 0.55 * digital_fit + 0.45 * lss_fit


def generate_recommendation_library(size: int = 80, seed: int = 42) -> list[Recommendation]:
    rng = np.random.default_rng(seed)
    library: list[Recommendation] = []

    for idx in range(size):
        template = TEMPLATES[idx % len(TEMPLATES)]
        relevant = tuple(ind for ind in INDUSTRIES if template.category in INDUSTRY_RELEVANCE[ind])
        library.append(
            Recommendation(
                recommendation_id=f"REC-{idx + 1:04d}",
                title=template.title,
                category=template.category,
                target_digital=template.target_digital,
                target_lss=template.target_lss,
                implementation_cost=round(float(rng.uniform(*template.cost)), 2),
                expected_digital_gain=round(float(rng.uniform(*template.digital_gain)), 3),
                expected_lss_gain=round(float(rng.uniform(*template.lss_gain)), 3),
                implementation_time=int(rng.integers(template.time[0], template.time[1] + 1)),
                risk_level=round(float(rng.uniform(*template.risk)), 3),
                complexity=round(float(rng.uniform(*template.complexity)), 3),
                technology_readiness_required=template.readiness_required,
                digital_skill_required=template.digital_skill_required,
                network_sensitive=template.network_sensitive,
                scalability_value=round(float(rng.uniform(0.2, 1.0)), 3),
                efficiency_value=round(float(rng.uniform(0.2, 1.0)), 3),
                quality_value=round(float(rng.uniform(0.2, 1.0)), 3),
                relevant_industries=relevant,
            )
        )
    return library


def recommendations_for_state(recommendations: list[Recommendation], digital_level: str, lss_level: str, limit: int | None = None) -> list[Recommendation]:
    ranked = sorted(recommendations, key=lambda rec: state_relevance(rec, digital_level, lss_level), reverse=True)
    return ranked if limit is None else ranked[:limit]


def recommendations_to_frame(recommendations: Iterable[Recommendation]) -> pd.DataFrame:
    return pd.DataFrame([rec.to_dict() for rec in recommendations])

