"""Command-line entry point for the standalone DARMM ABS simulator."""

from __future__ import annotations

import argparse
import json
from dataclasses import asdict
from pathlib import Path

from analytics import calculate_metrics, generate_publication_reports, generate_research_summary, scenario_analysis, sensitivity_analysis
from config import SimulationConfig, ensure_directories
from dashboard import generate_dashboard
from scenarios import SCENARIOS
from simulation import SimulationEngine, run_monte_carlo


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Standalone DARMM-calibrated two-dimensional Agent-Based Simulation module.")
    parser.add_argument("--num-msmes", type=int, default=1000, choices=[100, 1000, 10000, 100000], help="Number of synthetic MSMEs.")
    parser.add_argument("--horizon-months", type=int, default=24, choices=[12, 24, 36], help="Simulation horizon.")
    parser.add_argument("--scenario", default="baseline", choices=sorted(SCENARIOS), help="Scenario assumption set.")
    parser.add_argument("--seed", type=int, default=42, help="Random seed.")
    parser.add_argument("--target-maturity", type=float, default=75.0, help="Legacy numeric target retained for compatibility; V2 target state is configured as C/L4.")
    parser.add_argument("--monte-carlo-runs", type=int, default=1, help="Number of independent Monte Carlo runs.")
    parser.add_argument("--no-plots", action="store_true", help="Skip PNG visualization generation.")
    parser.add_argument("--no-save", action="store_true", help="Run without saving local output files.")
    parser.add_argument("--skip-scenario-analysis", action="store_true", help="Skip all-scenario comparison.")
    parser.add_argument("--skip-sensitivity", action="store_true", help="Skip sensitivity analysis.")
    return parser.parse_args()


def save_results(results: dict, metrics: dict, config: SimulationConfig, output_dir: Path) -> None:
    output_dir.mkdir(parents=True, exist_ok=True)
    for name, frame in results.items():
        if name == "metadata":
            frame = frame.copy()
            frame["output_dir"] = frame["output_dir"].astype(str)
        frame.to_csv(output_dir / f"{name}.csv", index=False)
    (output_dir / "metrics.json").write_text(json.dumps(metrics, indent=2), encoding="utf-8")
    (output_dir / "config.json").write_text(json.dumps({**asdict(config), "output_dir": str(config.output_dir)}, indent=2, default=str), encoding="utf-8")


def main() -> None:
    args = parse_args()
    ensure_directories()
    config = SimulationConfig(
        num_msmes=args.num_msmes,
        horizon_months=args.horizon_months,
        seed=args.seed,
        scenario=args.scenario,
        monte_carlo_runs=args.monte_carlo_runs,
        target_maturity=args.target_maturity,
        save_outputs=not args.no_save,
        generate_plots=not args.no_plots,
    )

    engine = SimulationEngine(config)
    results = engine.run()
    metrics = calculate_metrics(results, config.target_maturity)

    scenario_frame = None
    sensitivity_frame = None
    plot_paths = []

    if not args.skip_scenario_analysis:
        scenario_frame = scenario_analysis(config)

    if not args.skip_sensitivity:
        sensitivity_frame = sensitivity_analysis(config)

    monte_carlo_frame = None
    if config.monte_carlo_runs > 1:
        monte_carlo_frame = run_monte_carlo(config)

    if config.save_outputs:
        save_results(results, metrics, config, config.output_dir)
        if scenario_frame is not None:
            scenario_frame.to_csv(config.output_dir / "scenario_analysis.csv", index=False)
        if sensitivity_frame is not None:
            sensitivity_frame.to_csv(config.output_dir / "sensitivity_analysis.csv", index=False)
        if monte_carlo_frame is not None:
            monte_carlo_frame.to_csv(config.output_dir / "monte_carlo_runs.csv", index=False)
        generate_research_summary(config, metrics, config.output_dir / "research_summary.md")
        generate_publication_reports(results, config.output_dir)

    if config.generate_plots and config.save_outputs:
        from visualization import generate_visualizations, plot_scenario_comparison

        plot_paths = generate_visualizations(results, config.output_dir)
        if scenario_frame is not None:
            plot_paths.append(plot_scenario_comparison(scenario_frame, config.output_dir))
        generate_dashboard(metrics, scenario_frame, plot_paths, config.output_dir)

    print(json.dumps({
        "status": "completed",
        "scenario": config.scenario,
        "num_msmes": config.num_msmes,
        "horizon_months": config.horizon_months,
        "metrics": metrics,
        "outputs": str(config.output_dir) if config.save_outputs else None,
    }, indent=2))


if __name__ == "__main__":
    main()
