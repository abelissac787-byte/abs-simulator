"""Analytics and research summaries for DARMM V2 simulation results."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

from config import DARMM_OBSERVED_FREQUENCIES, DIGITAL_TARGET_LEVEL, LSS_TARGET_LEVEL, SimulationConfig
from scenarios import SCENARIOS
from simulation import SimulationEngine


def _state_distribution(frame: pd.DataFrame, column: str) -> dict[str, int]:
    return frame[column].value_counts().sort_index().astype(int).to_dict() if column in frame else {}


def _matrix_counts(frame: pd.DataFrame, digital_col: str, lss_col: str) -> dict[str, int]:
    if frame.empty:
        return {}
    counts = frame.groupby([digital_col, lss_col]).size()
    return {f"{digital}/{lss}": int(value) for (digital, lss), value in counts.items()}


def calculate_metrics(results: dict[str, pd.DataFrame], target_maturity: float = 75.0) -> dict[str, Any]:
    agents = results["agents"]
    decisions = results["decisions"]
    completed = results["completed_projects"]
    monthly = results["monthly"]
    matrix = results.get("matrix_evolution", pd.DataFrame())

    category_adoption = decisions.groupby("category")["adopted"].mean().sort_values(ascending=False).round(4).to_dict() if not decisions.empty else {}
    project_outcomes = completed["outcome"].value_counts(normalize=True).round(4).to_dict() if not completed.empty and "outcome" in completed else {}
    success_rates = completed.groupby("category")["outcome"].apply(lambda col: (col == "Success").mean()).sort_values(ascending=False).round(4).to_dict() if not completed.empty and "outcome" in completed else {}

    roi_estimate = {}
    if not completed.empty:
        completed = completed.copy()
        completed["combined_gain"] = completed.get("realized_digital_gain", 0) + completed.get("realized_lss_gain", 0)
        completed["roi_proxy"] = completed["combined_gain"] / completed["cost"].replace(0, np.nan)
        roi_estimate = completed.groupby("category")["roi_proxy"].mean().sort_values(ascending=False).round(6).to_dict()

    bottlenecks = {}
    if not decisions.empty:
        rejected = decisions[~decisions["adopted"]]
        bottlenecks = {
            "low_affordability_share": float((rejected["affordability"] < 0.75).mean()) if not rejected.empty else 0.0,
            "low_capacity_share": float((rejected["capacity_fit"] < 0.75).mean()) if not rejected.empty else 0.0,
            "low_readiness_share": float((rejected["readiness_fit"] < 0.75).mean()) if not rejected.empty else 0.0,
            "low_skill_share": float((rejected["skill_fit"] < 0.75).mean()) if not rejected.empty else 0.0,
            "high_risk_share": float((rejected["risk_level"] > 0.65).mean()) if not rejected.empty else 0.0,
            "high_complexity_share": float((rejected["complexity"] > 0.70).mean()) if not rejected.empty else 0.0,
        }

    network_effect = {}
    if not decisions.empty and "network_signal" in decisions:
        networked = decisions[decisions["network_signal"] > 0]
        baseline = decisions[decisions["network_signal"] <= 0]
        network_effect = {
            "network_exposed_decisions": int(len(networked)),
            "network_exposed_adoption_rate": round(float(networked["adopted"].mean()), 4) if not networked.empty else 0.0,
            "non_exposed_adoption_rate": round(float(baseline["adopted"].mean()), 4) if not baseline.empty else 0.0,
        }

    final_distribution = agents["composite_maturity_score"].describe(percentiles=[0.1, 0.25, 0.5, 0.75, 0.9]).round(4).to_dict()
    observed_total = sum(DARMM_OBSERVED_FREQUENCIES.values())
    observed_distribution = {f"{d}/{l}": round(v / observed_total, 4) for (d, l), v in DARMM_OBSERVED_FREQUENCIES.items()}

    return {
        "model_version": "2.0",
        "target_state": f"{DIGITAL_TARGET_LEVEL}/{LSS_TARGET_LEVEL}",
        "observed_calibration_distribution": observed_distribution,
        "initial_matrix_counts": _matrix_counts(agents, "initial_digital_level", "initial_lss_level"),
        "final_matrix_counts": _matrix_counts(agents, "final_digital_level", "final_lss_level"),
        "initial_state_distribution": _state_distribution(agents, "initial_darmm_state"),
        "final_state_distribution": _state_distribution(agents, "final_darmm_state"),
        "average_composite_maturity": round(float(agents["composite_maturity_score"].mean()), 4),
        "average_digital_level_improvement": round(float(agents["digital_level_improvement"].mean()), 4),
        "average_lss_level_improvement": round(float(agents["lss_level_improvement"].mean()), 4),
        "digital_transition_rate": round(float((agents["digital_level_improvement"] > 0).mean()), 4),
        "lss_transition_rate": round(float((agents["lss_level_improvement"] > 0).mean()), 4),
        "both_dimension_transition_rate": round(float(((agents["digital_level_improvement"] > 0) & (agents["lss_level_improvement"] > 0)).mean()), 4),
        "probability_reaching_target": round(float(agents["reached_target_state"].mean()), 4),
        "adoption_rate": round(float(decisions["adopted"].mean()), 4) if not decisions.empty else 0.0,
        "project_outcomes": project_outcomes,
        "project_success_rates": success_rates,
        "average_budget_utilization": round(float(agents["budget_utilized"].mean()), 2),
        "budget_utilization_ratio": round(float((agents["budget_utilized"] / agents["initial_budget"]).replace([np.inf, -np.inf], np.nan).fillna(0).mean()), 4),
        "category_wise_adoption": category_adoption,
        "roi_estimates": roi_estimate,
        "adoption_bottlenecks": bottlenecks,
        "network_effects": network_effect,
        "final_maturity_distribution": final_distribution,
        "monthly_timeline": monthly.to_dict(orient="records"),
        "matrix_evolution_records": int(len(matrix)),
    }


def scenario_analysis(base_config: SimulationConfig, scenarios: list[str] | None = None) -> pd.DataFrame:
    rows: list[dict[str, Any]] = []
    for name in scenarios or list(SCENARIOS):
        config = SimulationConfig(**{**base_config.__dict__, "scenario": name, "save_outputs": False, "generate_plots": False})
        results = SimulationEngine(config).run()
        metrics = calculate_metrics(results, config.target_maturity)
        rows.append(
            {
                "scenario": name,
                "average_composite_maturity": metrics["average_composite_maturity"],
                "average_digital_level_improvement": metrics["average_digital_level_improvement"],
                "average_lss_level_improvement": metrics["average_lss_level_improvement"],
                "probability_reaching_target": metrics["probability_reaching_target"],
                "adoption_rate": metrics["adoption_rate"],
                "budget_utilization_ratio": metrics["budget_utilization_ratio"],
            }
        )
    return pd.DataFrame(rows).sort_values("average_composite_maturity", ascending=False)


def sensitivity_analysis(base_config: SimulationConfig) -> pd.DataFrame:
    rows: list[dict[str, Any]] = []
    values = np.linspace(0.75, 1.25, base_config.sensitivity_samples)
    for parameter in ("adoption_multiplier", "cost_multiplier", "success_multiplier"):
        for factor in values:
            config = SimulationConfig(**{**base_config.__dict__, "save_outputs": False, "generate_plots": False})
            engine = SimulationEngine(config)
            engine.scenario.modifiers[parameter] = float(factor)
            metrics = calculate_metrics(engine.run(), config.target_maturity)
            rows.append(
                {
                    "parameter": parameter,
                    "value": round(float(factor), 4),
                    "average_composite_maturity": metrics["average_composite_maturity"],
                    "average_digital_level_improvement": metrics["average_digital_level_improvement"],
                    "average_lss_level_improvement": metrics["average_lss_level_improvement"],
                    "probability_reaching_target": metrics["probability_reaching_target"],
                    "adoption_rate": metrics["adoption_rate"],
                }
            )
    return pd.DataFrame(rows)


def generate_research_summary(config: SimulationConfig, metrics: dict[str, Any], output_path: Path) -> None:
    summary = f"""# DARMM-Calibrated ABS Research Summary

## Methodology

This Version 2 experiment uses a standalone two-dimensional agent-based simulation to forecast MSME movement through the DARMM state space: Digital Maturity (A-D) x Lean Six Sigma Maturity (L1-L5). Agents represent Conservative Owners, Growth-Oriented Owners, Operations Managers, and Quality Managers. No production DARMM systems, databases, APIs, authentication, or application modules are accessed.

## Calibration

The initial virtual population is sampled from the observed DARMM cross-tabulation frequency matrix rather than arbitrary maturity scores.

```json
{json.dumps(metrics["observed_calibration_distribution"], indent=2)}
```

## Decision and Success Model

Agents evaluate recommendations using affordability, risk fit, capacity fit, expected two-dimensional gain, DARMM state fit, industry fit, leadership commitment, employee resistance, digital skills, change fatigue, competitive pressure, government support, vendor ecosystem availability, management quality, technology readiness, and peer influence.

Project outcomes are stochastic: Success, Partial Success, or Failure. Each outcome produces different realized digital and LSS progress.

## Experiment

- MSMEs simulated: {config.num_msmes}
- Horizon: {config.horizon_months} months
- Scenario: {config.scenario}
- Target DARMM state: {metrics["target_state"]}
- Random seed: {config.seed}

## Key Findings

- Average composite maturity score: {metrics["average_composite_maturity"]}
- Average digital level improvement: {metrics["average_digital_level_improvement"]}
- Average LSS level improvement: {metrics["average_lss_level_improvement"]}
- Digital transition rate: {metrics["digital_transition_rate"]}
- LSS transition rate: {metrics["lss_transition_rate"]}
- Probability of reaching target state: {metrics["probability_reaching_target"]}
- Overall adoption rate: {metrics["adoption_rate"]}
- Average budget utilization: {metrics["average_budget_utilization"]}

## Final DARMM Matrix

```json
{json.dumps(metrics["final_matrix_counts"], indent=2)}
```

## Project Outcomes

```json
{json.dumps(metrics["project_outcomes"], indent=2)}
```

## Bottlenecks

```json
{json.dumps(metrics["adoption_bottlenecks"], indent=2)}
```

## Network Effects

```json
{json.dumps(metrics["network_effects"], indent=2)}
```

## Limitations

This simulator is calibrated to an observed DARMM frequency matrix but still uses synthetic behavioral parameters, synthetic recommendation costs, and synthetic implementation effects. It is suitable for research design, scenario testing, and hypothesis generation, not production deployment.
"""
    output_path.write_text(summary, encoding="utf-8")


def generate_publication_reports(results: dict[str, pd.DataFrame], output_dir: Path) -> None:
    """Generate named V2 research reports from raw simulation outputs."""

    output_dir.mkdir(parents=True, exist_ok=True)
    agents = results["agents"]
    completed = results["completed_projects"]
    matrix = results["matrix_evolution"]

    agent_distribution = pd.concat(
        [
            agents["initial_darmm_state"].value_counts().rename_axis("darmm_state").reset_index(name="initial_count"),
            agents["final_darmm_state"].value_counts().rename_axis("darmm_state").reset_index(name="final_count"),
        ],
        axis=0,
        ignore_index=True,
    ).groupby("darmm_state", as_index=False).sum(numeric_only=True)
    agent_distribution["initial_share"] = agent_distribution["initial_count"] / max(agent_distribution["initial_count"].sum(), 1)
    agent_distribution["final_share"] = agent_distribution["final_count"] / max(agent_distribution["final_count"].sum(), 1)
    agent_distribution.to_csv(output_dir / "agent_distribution_report.csv", index=False)

    pathway = agents.groupby(["initial_darmm_state", "final_darmm_state"]).size().reset_index(name="agent_count")
    pathway["share"] = pathway["agent_count"] / max(len(agents), 1)
    pathway.sort_values("agent_count", ascending=False).to_csv(output_dir / "transformation_pathway_report.csv", index=False)

    if not completed.empty:
        category_pathway = completed.groupby(["category", "state_before", "state_after", "outcome"]).size().reset_index(name="project_count")
        category_pathway.sort_values("project_count", ascending=False).to_csv(output_dir / "recommendation_pathway_report.csv", index=False)

    matrix_report = matrix.groupby(["month", "digital_level", "lss_level", "darmm_state"]).size().reset_index(name="agent_count")
    matrix_report.to_csv(output_dir / "darmm_matrix_evolution_report.csv", index=False)

    final_month = matrix["month"].max()
    heatmap = matrix[matrix["month"] == final_month].groupby(["lss_level", "digital_level"]).size().unstack(fill_value=0)
    heatmap.to_csv(output_dir / "maturity_transition_heatmap.csv")
