"""DARMM-calibrated two-dimensional simulation engine."""

from __future__ import annotations

from dataclasses import asdict
from typing import Any

import numpy as np
import pandas as pd

from agents import MSMEAgent, generate_agents
from config import DIGITAL_TARGET_LEVEL, LSS_TARGET_LEVEL, SimulationConfig
from recommendations import Recommendation, generate_recommendation_library, recommendations_to_frame, state_relevance
from scenarios import get_scenario


NETWORK_CATEGORIES = {"ERP Integration", "IoT Monitoring", "Data Analytics", "Process Automation", "Digital Twin", "Predictive Maintenance", "AI Decision Support"}


class SimulationEngine:
    """Run DARMM state-space digital transformation adoption experiments."""

    def __init__(self, config: SimulationConfig):
        self.config = config
        self.rng = np.random.default_rng(config.seed)
        self.scenario = get_scenario(config.scenario)
        self.recommendations = generate_recommendation_library(config.recommendation_library_size, config.seed)
        self.agents = generate_agents(
            config.num_msmes,
            self.rng,
            config.monthly_budget_refresh,
            config.monthly_capacity_refresh,
        )
        self.neighbors = self._create_network()
        self.recent_success_by_agent: dict[int, set[str]] = {}
        self.decisions: list[dict[str, Any]] = []
        self.completed_projects: list[dict[str, Any]] = []
        self.monthly_snapshots: list[dict[str, Any]] = []
        self.matrix_evolution: list[dict[str, Any]] = []

    def _create_network(self) -> dict[int, list[int]]:
        ids = [agent.agent_id for agent in self.agents]
        network: dict[int, list[int]] = {}
        if not ids:
            return network
        degree = min(8, max(2, int(np.sqrt(len(ids)) // 4 + 2)))
        for agent in self.agents:
            same_industry = [other.agent_id for other in self.agents if other.agent_id != agent.agent_id and other.industry_type == agent.industry_type]
            pool = same_industry if len(same_industry) >= degree else [other_id for other_id in ids if other_id != agent.agent_id]
            sample_size = min(degree, len(pool))
            network[agent.agent_id] = [int(item) for item in self.rng.choice(pool, size=sample_size, replace=False)] if sample_size else []
        return network

    def _network_signal(self, agent: MSMEAgent, recommendation: Recommendation) -> float:
        if recommendation.category not in NETWORK_CATEGORIES:
            return 0.0
        neighbors = self.neighbors.get(agent.agent_id, [])
        if not neighbors:
            return 0.0
        successes = sum(1 for neighbor_id in neighbors if recommendation.category in self.recent_success_by_agent.get(neighbor_id, set()))
        signal = successes / len(neighbors)
        return min(1.0, signal * self.scenario.modifiers.get("network_multiplier", 1.0))

    def _candidate_recommendations(self, agent: MSMEAgent) -> list[Recommendation]:
        relevant = sorted(
            self.recommendations,
            key=lambda rec: state_relevance(rec, agent.digital_level, agent.lss_level),
            reverse=True,
        )
        top_pool = relevant[: max(self.config.recommendations_per_month * 4, 10)]
        size = min(self.config.recommendations_per_month, len(top_pool))
        indices = self.rng.choice(len(top_pool), size=size, replace=False)
        return [top_pool[int(i)] for i in indices]

    def _target_reached(self, agent: MSMEAgent) -> bool:
        return agent.digital_level >= DIGITAL_TARGET_LEVEL and agent.lss_level >= LSS_TARGET_LEVEL

    def _record_matrix(self, month: int) -> None:
        for agent in self.agents:
            self.matrix_evolution.append(
                {
                    "month": month,
                    "agent_id": agent.agent_id,
                    "digital_level": agent.digital_level,
                    "lss_level": agent.lss_level,
                    "darmm_state": agent.maturity_state,
                    "composite_maturity_score": agent.composite_maturity_score,
                }
            )

    def step(self, month: int) -> None:
        modifiers = self.scenario.modifiers
        current_success: dict[int, set[str]] = {}
        month_completed = 0
        month_success = 0
        month_partial = 0
        month_failure = 0

        for agent in self.agents:
            completed = agent.advance_month(month, modifiers, self.rng)
            for project in completed:
                if project.get("outcome") == "Success" and project["category"] in NETWORK_CATEGORIES:
                    current_success.setdefault(agent.agent_id, set()).add(project["category"])
                if project.get("outcome") == "Success":
                    month_success += 1
                elif project.get("outcome") == "Partial Success":
                    month_partial += 1
                else:
                    month_failure += 1
            self.completed_projects.extend(completed)
            month_completed += len(completed)

        for agent in self.agents:
            for rec in self._candidate_recommendations(agent):
                network_signal = self._network_signal(agent, rec)
                evaluation = agent.evaluate_recommendation(rec, modifiers, network_signal)
                adopted_project = agent.maybe_adopt(rec, evaluation, month, self.rng)
                self.decisions.append(
                    {
                        "month": month,
                        "agent_id": agent.agent_id,
                        "agent_type": agent.agent_type,
                        "organization_size": agent.organization_size,
                        "industry_type": agent.industry_type,
                        "digital_level": agent.digital_level,
                        "lss_level": agent.lss_level,
                        "darmm_state": agent.maturity_state,
                        "recommendation_id": rec.recommendation_id,
                        "category": rec.category,
                        "utility_score": evaluation["utility_score"],
                        "adoption_probability": evaluation["adoption_probability"],
                        "project_success_probability": evaluation["project_success_probability"],
                        "adopted": adopted_project is not None,
                        "cost": evaluation["adjusted_cost"],
                        "expected_digital_gain": evaluation["expected_digital_gain"],
                        "expected_lss_gain": evaluation["expected_lss_gain"],
                        "risk_level": evaluation["adjusted_risk"],
                        "complexity": evaluation["adjusted_complexity"],
                        "affordability": evaluation["affordability"],
                        "capacity_fit": evaluation["capacity_fit"],
                        "state_fit": evaluation["state_fit"],
                        "industry_fit": evaluation["industry_fit"],
                        "readiness_fit": evaluation["readiness_fit"],
                        "skill_fit": evaluation["skill_fit"],
                        "network_signal": evaluation["network_signal"],
                        "peer_effect": evaluation["peer_effect"],
                    }
                )

        self.recent_success_by_agent = current_success
        self._record_matrix(month)
        composite = np.array([agent.composite_maturity_score for agent in self.agents])
        budgets = np.array([agent.budget for agent in self.agents])
        active_projects = sum(len(agent.active_projects) for agent in self.agents)
        self.monthly_snapshots.append(
            {
                "month": month,
                "average_composite_maturity": round(float(composite.mean()), 4),
                "median_composite_maturity": round(float(np.median(composite)), 4),
                "average_digital_index": round(float(np.mean([agent.digital_index for agent in self.agents])), 4),
                "average_lss_index": round(float(np.mean([agent.lss_index for agent in self.agents])), 4),
                "average_budget_remaining": round(float(budgets.mean()), 2),
                "active_projects": active_projects,
                "completed_projects": month_completed,
                "success_projects": month_success,
                "partial_success_projects": month_partial,
                "failed_projects": month_failure,
                "target_share": round(float(np.mean([self._target_reached(agent) for agent in self.agents])), 4),
            }
        )

    def run(self) -> dict[str, pd.DataFrame]:
        self._record_matrix(0)
        for month in range(1, self.config.horizon_months + 1):
            self.step(month)
        return self.results()

    def results(self) -> dict[str, pd.DataFrame]:
        agents_frame = pd.DataFrame(
            [
                {
                    "agent_id": agent.agent_id,
                    "agent_type": agent.agent_type,
                    "organization_size": agent.organization_size,
                    "industry_type": agent.industry_type,
                    "initial_digital_level": agent.initial_digital_level,
                    "initial_lss_level": agent.initial_lss_level,
                    "initial_darmm_state": f"{agent.initial_digital_level}/{agent.initial_lss_level}",
                    "final_digital_level": agent.digital_level,
                    "final_lss_level": agent.lss_level,
                    "final_darmm_state": agent.maturity_state,
                    "digital_level_improvement": agent.digital_index - {"A": 0, "B": 1, "C": 2, "D": 3}[agent.initial_digital_level],
                    "lss_level_improvement": agent.lss_index - {"L1": 0, "L2": 1, "L3": 2, "L4": 3, "L5": 4}[agent.initial_lss_level],
                    "composite_maturity_score": agent.composite_maturity_score,
                    "initial_budget": agent.initial_budget,
                    "remaining_budget": agent.budget,
                    "budget_utilized": max(0.0, agent.initial_budget - agent.budget),
                    "adoptions": len(agent.adoption_history),
                    "active_projects": len(agent.active_projects),
                    "failed_adoption_checks": agent.failed_adoption_checks,
                    "reached_target_state": self._target_reached(agent),
                    "leadership_commitment": agent.leadership_commitment,
                    "employee_resistance": agent.employee_resistance,
                    "digital_skills_index": agent.digital_skills_index,
                    "change_fatigue": agent.change_fatigue,
                    "competitive_pressure": agent.competitive_pressure,
                    "government_support_access": agent.government_support_access,
                    "vendor_ecosystem_availability": agent.vendor_ecosystem_availability,
                    "management_quality": agent.management_quality,
                    "technology_readiness": agent.technology_readiness,
                    "peer_influence": agent.peer_influence,
                }
                for agent in self.agents
            ]
        )
        metadata = pd.DataFrame(
            [
                {
                    **asdict(self.config),
                    "target_digital_level": DIGITAL_TARGET_LEVEL,
                    "target_lss_level": LSS_TARGET_LEVEL,
                    "scenario_description": self.scenario.description,
                    "scenario_modifiers": self.scenario.modifiers,
                }
            ]
        )
        return {
            "agents": agents_frame,
            "decisions": pd.DataFrame(self.decisions),
            "completed_projects": pd.DataFrame(self.completed_projects),
            "monthly": pd.DataFrame(self.monthly_snapshots),
            "matrix_evolution": pd.DataFrame(self.matrix_evolution),
            "recommendations": recommendations_to_frame(self.recommendations),
            "metadata": metadata,
        }


def run_monte_carlo(config: SimulationConfig) -> pd.DataFrame:
    rows: list[dict[str, Any]] = []
    for run_id in range(config.monte_carlo_runs):
        run_config = SimulationConfig(**{**asdict(config), "seed": config.seed + run_id, "monte_carlo_runs": 1, "save_outputs": False, "generate_plots": False})
        engine = SimulationEngine(run_config)
        results = engine.run()
        agents = results["agents"]
        decisions = results["decisions"]
        rows.append(
            {
                "run_id": run_id + 1,
                "seed": run_config.seed,
                "scenario": config.scenario,
                "num_msmes": config.num_msmes,
                "horizon_months": config.horizon_months,
                "average_composite_maturity": agents["composite_maturity_score"].mean(),
                "average_digital_level_improvement": agents["digital_level_improvement"].mean(),
                "average_lss_level_improvement": agents["lss_level_improvement"].mean(),
                "target_probability": agents["reached_target_state"].mean(),
                "adoption_rate": decisions["adopted"].mean() if not decisions.empty else 0.0,
                "average_budget_utilized": agents["budget_utilized"].mean(),
            }
        )
    return pd.DataFrame(rows)

