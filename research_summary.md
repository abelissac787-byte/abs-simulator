# DARMM-Calibrated ABS Research Summary

## Methodology

This Version 2 experiment uses a standalone two-dimensional agent-based simulation to forecast MSME movement through the DARMM state space: Digital Maturity (A-D) x Lean Six Sigma Maturity (L1-L5). Agents represent Conservative Owners, Growth-Oriented Owners, Operations Managers, and Quality Managers. No production DARMM systems, databases, APIs, authentication, or application modules are accessed.

## Calibration

The initial virtual population is sampled from the observed DARMM cross-tabulation frequency matrix rather than arbitrary maturity scores.

```json
{
  "A/L1": 0.2295,
  "A/L2": 0.2541,
  "A/L3": 0.1066,
  "A/L4": 0.041,
  "A/L5": 0.0164,
  "B/L1": 0.0492,
  "B/L2": 0.1148,
  "B/L3": 0.0492,
  "B/L4": 0.0328,
  "B/L5": 0.0082,
  "C/L1": 0.0164,
  "C/L2": 0.0246,
  "C/L3": 0.0164,
  "C/L4": 0.0164,
  "C/L5": 0.0082,
  "D/L1": 0.0,
  "D/L2": 0.0082,
  "D/L3": 0.0082,
  "D/L4": 0.0,
  "D/L5": 0.0
}
```

## Decision and Success Model

Agents evaluate recommendations using affordability, risk fit, capacity fit, expected two-dimensional gain, DARMM state fit, industry fit, leadership commitment, employee resistance, digital skills, change fatigue, competitive pressure, government support, vendor ecosystem availability, management quality, technology readiness, and peer influence.

Project outcomes are stochastic: Success, Partial Success, or Failure. Each outcome produces different realized digital and LSS progress.

## Experiment

- MSMEs simulated: 100
- Horizon: 12 months
- Scenario: baseline
- Target DARMM state: C/L4
- Random seed: 42

## Key Findings

- Average composite maturity score: 71.6552
- Average digital level improvement: 0.97
- Average LSS level improvement: 1.97
- Digital transition rate: 0.65
- LSS transition rate: 0.91
- Probability of reaching target state: 0.43
- Overall adoption rate: 0.2256
- Average budget utilization: 18298.24

## Final DARMM Matrix

```json
{
  "A/L2": 9,
  "A/L3": 9,
  "A/L4": 5,
  "A/L5": 5,
  "B/L2": 4,
  "B/L3": 5,
  "B/L4": 7,
  "B/L5": 9,
  "C/L3": 4,
  "C/L4": 6,
  "C/L5": 18,
  "D/L4": 7,
  "D/L5": 12
}
```

## Project Outcomes

```json
{
  "Success": 0.4835,
  "Partial Success": 0.2637,
  "Failure": 0.2527
}
```

## Bottlenecks

```json
{
  "low_affordability_share": 0.814366424535916,
  "low_capacity_share": 0.0021522733387140166,
  "low_readiness_share": 0.10061877858488028,
  "low_skill_share": 0.025020177562550445,
  "high_risk_share": 0.047619047619047616,
  "high_complexity_share": 0.13075060532687652
}
```

## Network Effects

```json
{
  "network_exposed_decisions": 7,
  "network_exposed_adoption_rate": 0.0,
  "non_exposed_adoption_rate": 0.226
}
```

## Limitations

This simulator is calibrated to an observed DARMM frequency matrix but still uses synthetic behavioral parameters, synthetic recommendation costs, and synthetic implementation effects. It is suitable for research design, scenario testing, and hypothesis generation, not production deployment.
