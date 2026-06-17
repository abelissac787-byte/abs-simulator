"""Configuration defaults for the standalone DARMM ABS simulator.

The values in this file are synthetic research assumptions. The simulator does
not import, read, or write any production DARMM resources.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parent
OUTPUT_DIR = PROJECT_ROOT / "outputs"
DATASET_DIR = PROJECT_ROOT / "datasets"
EXPERIMENT_DIR = PROJECT_ROOT / "experiments"


AGENT_TYPES = (
    "Conservative Owner",
    "Growth-Oriented Owner",
    "Operations Manager",
    "Quality Manager",
)

INDUSTRIES = (
    "Manufacturing",
    "Retail",
    "Food Processing",
    "Logistics",
    "Services",
    "Construction",
    "Healthcare",
    "Agriculture",
)

ORG_SIZES = ("micro", "small", "medium")

RECOMMENDATION_CATEGORIES = (
    "5S",
    "Visual Management",
    "Awareness Workshops",
    "Paper Checklists",
    "Kaizen",
    "Manual OEE Tracking",
    "Lean Six Sigma",
    "DMAIC",
    "Process Automation",
    "Digital Inventory",
    "Digital Defect Logs",
    "Spreadsheet Tracking",
    "Digital Checklists",
    "IoT Monitoring",
    "Data Analytics",
    "ERP Integration",
    "Workforce Training",
    "Quality Management",
    "Data-Driven QMS",
    "Predictive Quality Analytics",
    "Predictive Maintenance",
    "Supply Chain Digitization",
    "Digital Twin",
    "Continuous Optimization",
    "AI Decision Support",
)

DIGITAL_LEVELS = ("A", "B", "C", "D")
LSS_LEVELS = ("L1", "L2", "L3", "L4", "L5")

DIGITAL_LEVEL_NAMES = {
    "A": "Analogue",
    "B": "Basic Digital",
    "C": "Intermediate",
    "D": "Advanced",
}

LSS_LEVEL_NAMES = {
    "L1": "Unaware",
    "L2": "Aware",
    "L3": "Partial",
    "L4": "Structured",
    "L5": "Integrated",
}

DARMM_OBSERVED_FREQUENCIES = {
    ("A", "L1"): 28,
    ("A", "L2"): 31,
    ("A", "L3"): 13,
    ("A", "L4"): 5,
    ("A", "L5"): 2,
    ("B", "L1"): 6,
    ("B", "L2"): 14,
    ("B", "L3"): 6,
    ("B", "L4"): 4,
    ("B", "L5"): 1,
    ("C", "L1"): 2,
    ("C", "L2"): 3,
    ("C", "L3"): 2,
    ("C", "L4"): 2,
    ("C", "L5"): 1,
    ("D", "L1"): 0,
    ("D", "L2"): 1,
    ("D", "L3"): 1,
    ("D", "L4"): 0,
    ("D", "L5"): 0,
}

DIGITAL_TARGET_LEVEL = "C"
LSS_TARGET_LEVEL = "L4"


@dataclass(frozen=True)
class SimulationConfig:
    """Runtime options for a reproducible simulation experiment."""

    num_msmes: int = 1000
    horizon_months: int = 24
    seed: int = 42
    recommendations_per_month: int = 4
    recommendation_library_size: int = 80
    output_dir: Path = OUTPUT_DIR
    scenario: str = "baseline"
    monte_carlo_runs: int = 1
    target_maturity: float = 75.0
    save_outputs: bool = True
    generate_plots: bool = True
    sensitivity_samples: int = 7
    monthly_capacity_refresh: float = 0.35
    monthly_budget_refresh: float = 0.03
    max_maturity: float = 100.0
    metadata: dict[str, str] = field(default_factory=dict)


def ensure_directories() -> None:
    """Create local-only output directories used by the simulator."""

    for path in (OUTPUT_DIR, DATASET_DIR, EXPERIMENT_DIR):
        path.mkdir(parents=True, exist_ok=True)
