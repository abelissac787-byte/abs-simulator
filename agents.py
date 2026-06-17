"""DARMM-calibrated synthetic MSME decision-maker agents."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

import numpy as np

from config import AGENT_TYPES, DARMM_OBSERVED_FREQUENCIES, DIGITAL_LEVELS, INDUSTRIES, LSS_LEVELS, ORG_SIZES
from recommendations import Recommendation, category_relevance, state_relevance


DIGITAL_INDEX = {level: idx for idx, level in enumerate(DIGITAL_LEVELS)}
LSS_INDEX = {level: idx for idx, level in enumerate(LSS_LEVELS)}
SIZE_MULTIPLIERS = {"micro": 0.68, "small": 1.0, "medium": 1.55}

TYPE_PROFILES = {
    "Conservative Owner": {
        "budget": (3500, 18000),
        "risk_tolerance": (0.10, 0.38),
        "capacity": (0.20, 0.55),
        "leadership": (0.25, 0.62),
        "resistance": (0.42, 0.82),
        "skills": (0.12, 0.46),
        "management": (0.25, 0.62),
        "tempo": 0.76,
        "weights": {"cost": 0.24, "gain": 0.12, "risk": 0.13, "capacity": 0.08, "state": 0.10, "industry": 0.06, "org": 0.27},
    },
    "Growth-Oriented Owner": {
        "budget": (12000, 70000),
        "risk_tolerance": (0.50, 0.92),
        "capacity": (0.45, 0.90),
        "leadership": (0.50, 0.92),
        "resistance": (0.12, 0.52),
        "skills": (0.32, 0.78),
        "management": (0.42, 0.86),
        "tempo": 1.18,
        "weights": {"cost": 0.09, "gain": 0.20, "risk": 0.07, "capacity": 0.08, "state": 0.11, "industry": 0.06, "org": 0.24, "scalability": 0.15},
    },
    "Operations Manager": {
        "budget": (6000, 42000),
        "risk_tolerance": (0.28, 0.70),
        "capacity": (0.35, 0.85),
        "leadership": (0.35, 0.78),
        "resistance": (0.20, 0.64),
        "skills": (0.25, 0.68),
        "management": (0.38, 0.82),
        "tempo": 1.02,
        "weights": {"cost": 0.13, "gain": 0.14, "risk": 0.08, "capacity": 0.12, "state": 0.11, "industry": 0.06, "org": 0.23, "efficiency": 0.13},
    },
    "Quality Manager": {
        "budget": (5000, 36000),
        "risk_tolerance": (0.24, 0.64),
        "capacity": (0.30, 0.78),
        "leadership": (0.34, 0.76),
        "resistance": (0.20, 0.62),
        "skills": (0.20, 0.62),
        "management": (0.42, 0.86),
        "tempo": 0.98,
        "weights": {"cost": 0.12, "gain": 0.14, "risk": 0.08, "capacity": 0.09, "state": 0.12, "industry": 0.06, "org": 0.24, "quality": 0.15},
    },
}


def clamp(value: float, low: float = 0.0, high: float = 1.0) -> float:
    return float(max(low, min(high, value)))


def next_level(levels: tuple[str, ...], current: str) -> str:
    idx = levels.index(current)
    return levels[min(idx + 1, len(levels) - 1)]


@dataclass
class MSMEAgent:
    agent_id: int
    agent_type: str
    budget: float
    risk_tolerance: float
    implementation_capacity: float
    organization_size: str
    industry_type: str
    digital_level: str
    lss_level: str
    digital_progress: float
    lss_progress: float
    leadership_commitment: float
    employee_resistance: float
    digital_skills_index: float
    change_fatigue: float
    competitive_pressure: float
    government_support_access: float
    vendor_ecosystem_availability: float
    management_quality: float
    technology_readiness: float
    peer_influence: float
    monthly_budget_refresh: float
    monthly_capacity_refresh: float
    adoption_history: list[dict[str, Any]] = field(default_factory=list)
    active_projects: list[dict[str, Any]] = field(default_factory=list)
    initial_budget: float = 0.0
    initial_digital_level: str = ""
    initial_lss_level: str = ""
    failed_adoption_checks: int = 0

    def __post_init__(self) -> None:
        self.initial_budget = self.budget if self.initial_budget == 0.0 else self.initial_budget
        self.initial_digital_level = self.digital_level if not self.initial_digital_level else self.initial_digital_level
        self.initial_lss_level = self.lss_level if not self.initial_lss_level else self.initial_lss_level

    @property
    def digital_index(self) -> int:
        return DIGITAL_INDEX[self.digital_level]

    @property
    def lss_index(self) -> int:
        return LSS_INDEX[self.lss_level]

    @property
    def maturity_state(self) -> str:
        return f"{self.digital_level}/{self.lss_level}"

    @property
    def composite_maturity_score(self) -> float:
        digital_score = self.digital_index if self.digital_level == DIGITAL_LEVELS[-1] else self.digital_index + self.digital_progress
        lss_score = self.lss_index if self.lss_level == LSS_LEVELS[-1] else self.lss_index + self.lss_progress
        composite = (digital_score / 3.0) * 50.0 + (lss_score / 4.0) * 50.0
        return round(float(min(100.0, composite)), 4)

    def evaluate_recommendation(self, recommendation: Recommendation, scenario_modifiers: dict[str, float], network_signal: float = 0.0) -> dict[str, float]:
        adjusted_cost = recommendation.implementation_cost * scenario_modifiers.get("cost_multiplier", 1.0) * (1.0 - 0.28 * self.government_support_access)
        adjusted_risk = clamp(recommendation.risk_level * scenario_modifiers.get("risk_multiplier", 1.0) - 0.08 * self.vendor_ecosystem_availability)
        adjusted_complexity = min(1.25, recommendation.complexity * scenario_modifiers.get("complexity_multiplier", 1.0))
        digital_gain = recommendation.expected_digital_gain * scenario_modifiers.get("gain_multiplier", 1.0)
        lss_gain = recommendation.expected_lss_gain * scenario_modifiers.get("gain_multiplier", 1.0)

        affordability = min(1.0, self.budget / max(adjusted_cost, 1.0))
        risk_fit = clamp(1.0 - max(0.0, adjusted_risk - (self.risk_tolerance + 0.15 * self.competitive_pressure)))
        capacity_fit = min(1.0, self.implementation_capacity / max(adjusted_complexity, 0.05))
        expected_gain = min(1.0, (digital_gain + lss_gain) / 2.8)
        industry_fit = category_relevance(recommendation.category, self.industry_type)
        state_fit = state_relevance(recommendation, self.digital_level, self.lss_level)
        readiness_fit = 1.0 if self.technology_readiness >= recommendation.technology_readiness_required else self.technology_readiness / max(recommendation.technology_readiness_required, 0.05)
        skill_fit = 1.0 if self.digital_skills_index >= recommendation.digital_skill_required else self.digital_skills_index / max(recommendation.digital_skill_required, 0.05)
        peer_effect = self.peer_influence * network_signal if recommendation.network_sensitive else 0.0

        org_enablers = (
            0.20 * self.leadership_commitment
            + 0.16 * (1.0 - self.employee_resistance)
            + 0.14 * self.digital_skills_index
            + 0.12 * (1.0 - self.change_fatigue)
            + 0.10 * self.competitive_pressure
            + 0.09 * self.government_support_access
            + 0.08 * self.vendor_ecosystem_availability
            + 0.11 * self.management_quality
        )
        prerequisite_fit = 0.55 * readiness_fit + 0.45 * skill_fit

        weights = TYPE_PROFILES[self.agent_type]["weights"]
        strategic = (
            weights.get("efficiency", 0.0) * recommendation.efficiency_value
            + weights.get("quality", 0.0) * recommendation.quality_value
            + weights.get("scalability", 0.0) * recommendation.scalability_value
        )
        utility = (
            weights.get("cost", 0.0) * affordability
            + weights.get("gain", 0.0) * expected_gain
            + weights.get("risk", 0.0) * risk_fit
            + weights.get("capacity", 0.0) * capacity_fit
            + weights.get("state", 0.0) * state_fit
            + weights.get("industry", 0.0) * industry_fit
            + weights.get("org", 0.0) * org_enablers
            + 0.11 * prerequisite_fit
            + 0.06 * peer_effect
            + strategic
        )
        utility = clamp(utility, 0.0, 1.35)
        fatigue_penalty = 1.0 - 0.35 * self.change_fatigue
        tempo = TYPE_PROFILES[self.agent_type]["tempo"] * scenario_modifiers.get("adoption_multiplier", 1.0)
        probability = 1.0 / (1.0 + np.exp(-6.2 * (utility - 0.54)))
        probability = clamp(probability * tempo * fatigue_penalty)

        return {
            "utility_score": round(float(utility), 4),
            "adoption_probability": round(float(probability), 4),
            "project_success_probability": round(float(self.project_success_probability(recommendation, scenario_modifiers, prerequisite_fit)), 4),
            "adjusted_cost": round(float(adjusted_cost), 2),
            "adjusted_risk": round(float(adjusted_risk), 4),
            "adjusted_complexity": round(float(adjusted_complexity), 4),
            "expected_digital_gain": round(float(digital_gain), 4),
            "expected_lss_gain": round(float(lss_gain), 4),
            "affordability": round(float(affordability), 4),
            "capacity_fit": round(float(capacity_fit), 4),
            "state_fit": round(float(state_fit), 4),
            "industry_fit": round(float(industry_fit), 4),
            "readiness_fit": round(float(readiness_fit), 4),
            "skill_fit": round(float(skill_fit), 4),
            "network_signal": round(float(network_signal), 4),
            "peer_effect": round(float(peer_effect), 4),
        }

    def project_success_probability(self, recommendation: Recommendation, scenario_modifiers: dict[str, float], prerequisite_fit: float) -> float:
        probability = (
            0.22 * self.leadership_commitment
            + 0.20 * self.management_quality
            + 0.15 * (1.0 - self.employee_resistance)
            + 0.14 * self.digital_skills_index
            + 0.12 * self.vendor_ecosystem_availability
            + 0.12 * prerequisite_fit
            + 0.05 * self.government_support_access
        )
        probability *= scenario_modifiers.get("success_multiplier", 1.0)
        probability *= 1.0 - 0.30 * self.change_fatigue
        probability -= 0.08 * recommendation.complexity
        return clamp(probability, 0.02, 0.98)

    def maybe_adopt(self, recommendation: Recommendation, evaluation: dict[str, float], month: int, rng: np.random.Generator) -> dict[str, Any] | None:
        affordable = self.budget >= evaluation["adjusted_cost"]
        enough_capacity = self.implementation_capacity >= min(evaluation["adjusted_complexity"], 1.0) * 0.30
        prerequisites = evaluation["readiness_fit"] >= 0.55 and evaluation["skill_fit"] >= 0.50
        adopted = affordable and enough_capacity and prerequisites and rng.random() <= evaluation["adoption_probability"]
        if not adopted:
            self.failed_adoption_checks += 1
            return None

        self.budget -= evaluation["adjusted_cost"]
        self.implementation_capacity = max(0.0, self.implementation_capacity - min(evaluation["adjusted_complexity"], 1.0) * 0.26)
        self.change_fatigue = clamp(self.change_fatigue + 0.05 + 0.08 * evaluation["adjusted_complexity"])
        project = {
            "agent_id": self.agent_id,
            "month_started": month,
            "month_completed": month + recommendation.implementation_time,
            "recommendation_id": recommendation.recommendation_id,
            "category": recommendation.category,
            "digital_before": self.digital_level,
            "lss_before": self.lss_level,
            "state_before": self.maturity_state,
            "cost": evaluation["adjusted_cost"],
            "expected_digital_gain": evaluation["expected_digital_gain"],
            "expected_lss_gain": evaluation["expected_lss_gain"],
            "utility_score": evaluation["utility_score"],
            "adoption_probability": evaluation["adoption_probability"],
            "project_success_probability": evaluation["project_success_probability"],
            "status": "active",
        }
        self.active_projects.append(project)
        self.adoption_history.append(project.copy())
        return project

    def _apply_progress(self, digital_gain: float, lss_gain: float) -> tuple[int, int]:
        digital_transitions = 0
        lss_transitions = 0
        self.digital_progress += digital_gain
        self.lss_progress += lss_gain
        while self.digital_progress >= 1.0 and self.digital_level != DIGITAL_LEVELS[-1]:
            self.digital_progress -= 1.0
            self.digital_level = next_level(DIGITAL_LEVELS, self.digital_level)
            digital_transitions += 1
        if self.digital_level == DIGITAL_LEVELS[-1]:
            self.digital_progress = min(self.digital_progress, 0.99)
        while self.lss_progress >= 1.0 and self.lss_level != LSS_LEVELS[-1]:
            self.lss_progress -= 1.0
            self.lss_level = next_level(LSS_LEVELS, self.lss_level)
            lss_transitions += 1
        if self.lss_level == LSS_LEVELS[-1]:
            self.lss_progress = min(self.lss_progress, 0.99)
        return digital_transitions, lss_transitions

    def advance_month(self, month: int, scenario_modifiers: dict[str, float], rng: np.random.Generator) -> list[dict[str, Any]]:
        completed: list[dict[str, Any]] = []
        remaining: list[dict[str, Any]] = []
        for project in self.active_projects:
            if project["month_completed"] <= month:
                draw = rng.random()
                success_probability = project["project_success_probability"]
                if draw <= success_probability:
                    outcome = "Success"
                    outcome_factor = 1.0
                elif draw <= success_probability + 0.25:
                    outcome = "Partial Success"
                    outcome_factor = 0.45
                else:
                    outcome = "Failure"
                    outcome_factor = 0.08
                fatigue_penalty = 1.0 - 0.25 * self.change_fatigue
                management_boost = 0.75 + 0.25 * self.management_quality
                digital_gain = project["expected_digital_gain"] * outcome_factor * fatigue_penalty * management_boost
                lss_gain = project["expected_lss_gain"] * outcome_factor * fatigue_penalty * management_boost
                before_state = self.maturity_state
                digital_transitions, lss_transitions = self._apply_progress(digital_gain, lss_gain)
                project.update(
                    {
                        "status": "completed",
                        "outcome": outcome,
                        "realized_digital_gain": round(float(digital_gain), 4),
                        "realized_lss_gain": round(float(lss_gain), 4),
                        "digital_after": self.digital_level,
                        "lss_after": self.lss_level,
                        "state_after": self.maturity_state,
                        "state_changed": before_state != self.maturity_state,
                        "digital_transitions": digital_transitions,
                        "lss_transitions": lss_transitions,
                    }
                )
                completed.append(project)
            else:
                remaining.append(project)
        self.active_projects = remaining
        self.budget += self.initial_budget * self.monthly_budget_refresh * scenario_modifiers.get("budget_refresh_multiplier", 1.0) * (0.75 + 0.25 * self.leadership_commitment)
        self.implementation_capacity = min(1.0, self.implementation_capacity + self.monthly_capacity_refresh * (0.75 + 0.25 * self.management_quality))
        self.change_fatigue = clamp(self.change_fatigue - 0.045)
        self.peer_influence = clamp(self.peer_influence * 0.96)
        self.technology_readiness = clamp(self.technology_readiness + 0.004 + 0.006 * self.digital_skills_index)
        return completed


def sample_darmm_states(num_agents: int, rng: np.random.Generator) -> list[tuple[str, str]]:
    states = list(DARMM_OBSERVED_FREQUENCIES)
    weights = np.array([DARMM_OBSERVED_FREQUENCIES[state] for state in states], dtype=float)
    weights = weights / weights.sum()
    indices = rng.choice(len(states), size=num_agents, replace=True, p=weights)
    return [states[int(idx)] for idx in indices]


def generate_agents(num_agents: int, rng: np.random.Generator, monthly_budget_refresh: float, monthly_capacity_refresh: float) -> list[MSMEAgent]:
    agents: list[MSMEAgent] = []
    type_probs = np.array([0.34, 0.25, 0.22, 0.19])
    size_probs = np.array([0.42, 0.38, 0.20])
    states = sample_darmm_states(num_agents, rng)

    for idx, (digital_level, lss_level) in enumerate(states):
        agent_type = str(rng.choice(AGENT_TYPES, p=type_probs))
        org_size = str(rng.choice(ORG_SIZES, p=size_probs))
        industry = str(rng.choice(INDUSTRIES))
        profile = TYPE_PROFILES[agent_type]
        digital_idx = DIGITAL_INDEX[digital_level]
        lss_idx = LSS_INDEX[lss_level]
        state_advancement = (digital_idx / 3.0 + lss_idx / 4.0) / 2.0
        size_mult = SIZE_MULTIPLIERS[org_size]
        agent = MSMEAgent(
            agent_id=idx + 1,
            agent_type=agent_type,
            budget=round(float(rng.uniform(*profile["budget"]) * size_mult * (0.8 + 0.4 * state_advancement)), 2),
            risk_tolerance=round(float(rng.uniform(*profile["risk_tolerance"])), 3),
            implementation_capacity=round(float(rng.uniform(*profile["capacity"])), 3),
            organization_size=org_size,
            industry_type=industry,
            digital_level=digital_level,
            lss_level=lss_level,
            digital_progress=round(float(rng.uniform(0.0, 0.35)), 3),
            lss_progress=round(float(rng.uniform(0.0, 0.35)), 3),
            leadership_commitment=round(float(rng.uniform(*profile["leadership"])), 3),
            employee_resistance=round(float(rng.uniform(*profile["resistance"])), 3),
            digital_skills_index=round(float(clamp(rng.uniform(*profile["skills"]) + 0.12 * digital_idx)), 3),
            change_fatigue=round(float(rng.uniform(0.02, 0.22)), 3),
            competitive_pressure=round(float(rng.beta(2.2, 2.2)), 3),
            government_support_access=round(float(rng.beta(1.8, 3.0)), 3),
            vendor_ecosystem_availability=round(float(clamp(rng.beta(2.0, 2.2) + 0.08 * digital_idx)), 3),
            management_quality=round(float(rng.uniform(*profile["management"])), 3),
            technology_readiness=round(float(clamp(rng.uniform(0.08, 0.42) + 0.16 * digital_idx + 0.04 * lss_idx)), 3),
            peer_influence=round(float(rng.beta(2.0, 4.0)), 3),
            monthly_budget_refresh=monthly_budget_refresh,
            monthly_capacity_refresh=monthly_capacity_refresh,
        )
        agents.append(agent)
    return agents
