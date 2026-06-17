# DARMM ABS Simulator V2

Standalone DARMM-calibrated Digital Transformation Forecasting Simulator.

This project is intentionally isolated from the DARMM production application. It does not connect to Firebase, read production data, write production data, import DARMM modules, modify UI code, create migrations, alter APIs, or interact with authentication systems. All agents, recommendations, project histories, and outputs are generated locally.

## Purpose

Version 2 upgrades the simulator from a single maturity score into a two-dimensional DARMM state-space model:

```text
Digital Maturity x Lean Six Sigma Maturity
```

Digital maturity levels:

- A: Analogue
- B: Basic Digital
- C: Intermediate
- D: Advanced

Lean Six Sigma maturity levels:

- L1: Unaware
- L2: Aware
- L3: Partial
- L4: Structured
- L5: Integrated

The simulator forecasts how synthetic MSMEs move through the full matrix, such as `A/L1 -> B/L3 -> C/L4`.

## DARMM Calibration

Initial agents are sampled from the observed DARMM cross-tabulation matrix:

```text
A/L1 28   A/L2 31   A/L3 13   A/L4 5   A/L5 2
B/L1 6    B/L2 14   B/L3 6    B/L4 4   B/L5 1
C/L1 2    C/L2 3    C/L3 2    C/L4 2   C/L5 1
D/L1 0    D/L2 1    D/L3 1    D/L4 0   D/L5 0
```

These states are not collapsed into one score. Digital and Lean Six Sigma progress are tracked independently.

## Agent Variables

Agent types:

- Conservative Owner
- Growth-Oriented Owner
- Operations Manager
- Quality Manager

Each agent includes budget, implementation capacity, risk tolerance, industry type, organization size, leadership commitment, employee resistance, digital skills index, change fatigue, competitive pressure, government support access, vendor ecosystem availability, management quality, technology readiness, and peer influence.

## Recommendation Engine

Recommendations are targeted to DARMM states. Examples:

- `A/L1`: 5S, visual management, awareness workshops
- `A/L3`: Kaizen, manual OEE tracking
- `B/L2`: digital defect logs, spreadsheet tracking
- `B/L4`: automated data collection
- `C/L4`: ERP-integrated QMS, predictive quality analytics
- `D/L4`: predictive maintenance, digital twins
- `D/L5`: advanced analytics, continuous optimization, AI-assisted decision support

Each recommendation carries separate digital gain and LSS gain, plus cost, risk, complexity, implementation time, readiness requirements, skill requirements, and network sensitivity.

## Decision Model

Agents evaluate recommendations using:

```text
utility =
  w_cost * affordability
  + w_gain * expected_two_dimensional_gain
  + w_risk * risk_fit
  + w_capacity * capacity_fit
  + w_state * DARMM_state_fit
  + w_industry * industry_fit
  + w_org * organizational_enablers
  + prerequisite_fit
  + peer_effect
  + strategic_terms
```

Adoption probability:

```text
P(adoption) = logistic((utility - 0.54) * 6.2)
              * agent_tempo
              * scenario_adoption_multiplier
              * fatigue_penalty
```

Projects can end in Success, Partial Success, or Failure. Outcomes change realized digital and LSS gains.

## Network Effects

Each MSME has a synthetic peer network biased toward similar industries. Successful implementation of ERP, IoT, analytics, automation, predictive maintenance, digital twins, or AI decision support increases adoption probability for neighboring firms through peer influence.

## Scenarios

Available scenarios:

- baseline
- economic_downturn
- increased_government_funding
- workforce_shortages
- rapid_technology_adoption
- supply_chain_disruptions
- market_expansion_opportunities
- national_digitalization_push
- industry_4_0_incentive_program
- skilled_labor_crisis
- technology_vendor_boom

## Run

Install:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

Run:

```bash
python main.py --num-msmes 1000 --horizon-months 24 --scenario baseline
```

Supported population sizes:

```bash
--num-msmes 100
--num-msmes 1000
--num-msmes 10000
--num-msmes 100000
```

Supported horizons:

```bash
--horizon-months 12
--horizon-months 24
--horizon-months 36
```

Fast verification:

```bash
python main.py --num-msmes 100 --horizon-months 12 --skip-scenario-analysis --skip-sensitivity
```

Monte Carlo:

```bash
python main.py --num-msmes 1000 --horizon-months 36 --scenario national_digitalization_push --monte-carlo-runs 10
```

## Outputs

Local outputs are written to `outputs/`:

- `agents.csv`
- `decisions.csv`
- `completed_projects.csv`
- `monthly.csv`
- `matrix_evolution.csv`
- `recommendations.csv`
- `metrics.json`
- `scenario_analysis.csv`
- `sensitivity_analysis.csv`
- `agent_distribution_report.csv`
- `transformation_pathway_report.csv`
- `recommendation_pathway_report.csv`
- `darmm_matrix_evolution_report.csv`
- `maturity_transition_heatmap.csv`
- `research_summary.md`
- `dashboard.html`
- `darmm_abs_simulation_report.pdf`
- `darmm_abs_simulation_methodology.pdf`

When Matplotlib is installed, charts are written as PNG files. If Matplotlib is unavailable, the simulator writes lightweight SVG charts.

## Research Use

This module produces publication-oriented artifacts covering assumptions, equations, calibration methodology, maturity transitions, adoption pathways, bottlenecks, project outcomes, network effects, scenario analysis, sensitivity analysis, and matrix evolution.

