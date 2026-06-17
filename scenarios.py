"""Scenario assumptions for synthetic forecasting experiments."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class Scenario:
    name: str
    description: str
    modifiers: dict[str, float]


SCENARIOS = {
    "baseline": Scenario(
        "baseline",
        "Stable market and normal funding conditions.",
        {
            "cost_multiplier": 1.0,
            "risk_multiplier": 1.0,
            "complexity_multiplier": 1.0,
            "gain_multiplier": 1.0,
            "adoption_multiplier": 1.0,
            "success_multiplier": 1.0,
            "budget_refresh_multiplier": 1.0,
        },
    ),
    "economic_downturn": Scenario(
        "economic_downturn",
        "Reduced liquidity, higher risk perception, and slower adoption.",
        {
            "cost_multiplier": 1.08,
            "risk_multiplier": 1.18,
            "complexity_multiplier": 1.05,
            "gain_multiplier": 0.92,
            "adoption_multiplier": 0.78,
            "success_multiplier": 0.94,
            "budget_refresh_multiplier": 0.55,
        },
    ),
    "increased_government_funding": Scenario(
        "increased_government_funding",
        "Subsidies and technical assistance reduce cost pressure.",
        {
            "cost_multiplier": 0.78,
            "risk_multiplier": 0.92,
            "complexity_multiplier": 0.95,
            "gain_multiplier": 1.05,
            "adoption_multiplier": 1.16,
            "success_multiplier": 1.04,
            "budget_refresh_multiplier": 1.28,
        },
    ),
    "workforce_shortages": Scenario(
        "workforce_shortages",
        "Lower implementation capacity and more difficult execution.",
        {
            "cost_multiplier": 1.03,
            "risk_multiplier": 1.10,
            "complexity_multiplier": 1.22,
            "gain_multiplier": 0.90,
            "adoption_multiplier": 0.84,
            "success_multiplier": 0.88,
            "budget_refresh_multiplier": 0.92,
        },
    ),
    "rapid_technology_adoption": Scenario(
        "rapid_technology_adoption",
        "Favorable ecosystem learning effects increase adoption and benefits.",
        {
            "cost_multiplier": 0.94,
            "risk_multiplier": 0.86,
            "complexity_multiplier": 0.88,
            "gain_multiplier": 1.16,
            "adoption_multiplier": 1.24,
            "success_multiplier": 1.08,
            "budget_refresh_multiplier": 1.05,
        },
    ),
    "supply_chain_disruptions": Scenario(
        "supply_chain_disruptions",
        "Disruptions increase urgency but raise execution risk and cost.",
        {
            "cost_multiplier": 1.14,
            "risk_multiplier": 1.22,
            "complexity_multiplier": 1.10,
            "gain_multiplier": 1.02,
            "adoption_multiplier": 0.96,
            "success_multiplier": 0.92,
            "budget_refresh_multiplier": 0.88,
        },
    ),
    "market_expansion_opportunities": Scenario(
        "market_expansion_opportunities",
        "Growth incentives increase budgets and willingness to adopt.",
        {
            "cost_multiplier": 1.0,
            "risk_multiplier": 0.95,
            "complexity_multiplier": 0.98,
            "gain_multiplier": 1.12,
            "adoption_multiplier": 1.20,
            "success_multiplier": 1.05,
            "budget_refresh_multiplier": 1.22,
        },
    ),
    "national_digitalization_push": Scenario(
        "national_digitalization_push",
        "Broad public campaign increases awareness, readiness, adoption, and vendor quality.",
        {
            "cost_multiplier": 0.90,
            "risk_multiplier": 0.90,
            "complexity_multiplier": 0.92,
            "gain_multiplier": 1.12,
            "adoption_multiplier": 1.28,
            "success_multiplier": 1.10,
            "budget_refresh_multiplier": 1.18,
            "network_multiplier": 1.20,
        },
    ),
    "industry_4_0_incentive_program": Scenario(
        "industry_4_0_incentive_program",
        "Targeted subsidies for advanced ERP, IoT, analytics, automation, and digital twins.",
        {
            "cost_multiplier": 0.82,
            "risk_multiplier": 0.88,
            "complexity_multiplier": 0.90,
            "gain_multiplier": 1.18,
            "adoption_multiplier": 1.22,
            "success_multiplier": 1.12,
            "budget_refresh_multiplier": 1.30,
            "network_multiplier": 1.25,
        },
    ),
    "skilled_labor_crisis": Scenario(
        "skilled_labor_crisis",
        "Severe digital skills shortage reduces completion quality and slows complex projects.",
        {
            "cost_multiplier": 1.12,
            "risk_multiplier": 1.18,
            "complexity_multiplier": 1.28,
            "gain_multiplier": 0.86,
            "adoption_multiplier": 0.76,
            "success_multiplier": 0.82,
            "budget_refresh_multiplier": 0.90,
            "network_multiplier": 0.85,
        },
    ),
    "technology_vendor_boom": Scenario(
        "technology_vendor_boom",
        "Improved vendor ecosystem reduces implementation friction and accelerates diffusion.",
        {
            "cost_multiplier": 0.88,
            "risk_multiplier": 0.82,
            "complexity_multiplier": 0.82,
            "gain_multiplier": 1.10,
            "adoption_multiplier": 1.18,
            "success_multiplier": 1.16,
            "budget_refresh_multiplier": 1.05,
            "network_multiplier": 1.35,
        },
    ),
}


def get_scenario(name: str) -> Scenario:
    try:
        scenario = SCENARIOS[name]
        return Scenario(scenario.name, scenario.description, scenario.modifiers.copy())
    except KeyError as exc:
        available = ", ".join(sorted(SCENARIOS))
        raise ValueError(f"Unknown scenario '{name}'. Available scenarios: {available}") from exc
