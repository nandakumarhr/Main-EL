"""
Main Execution Script (`main.py`)
=================================
Executes the complete end-to-end simulation pipeline for:
"Adaptive, Grid-Safe Decentralized Energy Trading for Industrial Microgrids"
All monetary tariffs and costs are modeled in Indian Rupees (INR, ₹).

Steps executed:
1. Generate synthetic industrial solar, demand, and Indian TOU price profiles (Module 1).
2. Instantiate and simulate industrial buyers, sellers, and BESS agents (Module 2).
3. Run centralized convex energy market optimization via CVXPY + CLARABEL (Module 3).
4. Run standard Exchange ADMM distributed optimization across autonomous agents (Module 4).
5. Run Adaptive Event-Triggered ADMM distributed optimization (Module 6).
6. Validate electrical grid feasibility on a 5-bus 11 kV radial distribution network (Module 7).
7. Compute Per-Factory P2P Financial Settlement, Individual Rationality & Jain's Fairness Index (Module 8).
8. Run Multi-Seed Robustness & Penalty Parameter (rho) Sensitivity Research Experiments (Module 9).
"""

import argparse
from pathlib import Path

from src.data_generator import apply_factory_contingency, generate_energy_profiles, plot_energy_profiles
from src.agents import simulate_agents_over_horizon
from src.centralized_optimizer import MicrogridParameters
from src.adaptive_admm_optimizer import analyze_contingency_redispatch, solve_adaptive_admm_market
from src.evaluation import evaluate_and_compare_algorithms
from src.experiments_and_settlement import (
    compute_participant_settlement,
    run_research_experiments,
)
from src.scalability_and_congestion import run_congestion_and_scalability_study


def main(
    num_nodes: int = 4,
    stop_supply: list | None = None,
    stop_receiving: list | None = None,
    contingency_hour: int = 0,
) -> None:
    print("=" * 94)
    print("  ADAPTIVE, GRID-SAFE DECENTRALIZED ENERGY TRADING FOR INDUSTRIAL MICROGRIDS")
    print(f"  Event-Triggered ADMM Priority Pipeline ({num_nodes} Factory Nodes | Currency: INR ₹)")
    print("=" * 94)

    # 1. Module 1: Generate Synthetic Energy Data & Profile Graphs
    print(f"\n[1/9] Generating synthetic energy profiles ({num_nodes} industrial factories, 24h, INR ₹/kWh)...")
    df_base = generate_energy_profiles(
        num_intervals=24,
        seed=42,
        num_nodes=num_nodes,
        output_csv_path="data/generated/energy_profiles.csv",
    )

    scale_factor = max(1.0, num_nodes / 4.0)
    params = MicrogridParameters(
        battery_capacity_kwh=500.0 * scale_factor,
        battery_min_soc_kwh=50.0 * scale_factor,
        battery_init_soc_kwh=200.0 * scale_factor,
        battery_terminal_min_soc_kwh=200.0 * scale_factor,
        battery_charge_limit_kw=150.0 * scale_factor,
        battery_discharge_limit_kw=150.0 * scale_factor,
        pcc_max_kw=2000.0 * scale_factor,
    )

    contingency_events = []
    pre_res = None
    if stop_supply or stop_receiving:
        pre_res = solve_adaptive_admm_market(
            df_base,
            params=params,
            rho=0.10,
            output_schedule_csv=None,
            output_history_csv=None,
            output_graph_path=None,
        )
        df_profiles, contingency_events = apply_factory_contingency(
            df_base,
            stop_supply_factories=stop_supply,
            stop_receiving_factories=stop_receiving,
            contingency_start_hour=contingency_hour,
        )
        df_profiles.to_csv("data/generated/energy_profiles.csv", index=False)
        print("\n" + "!" * 94)
        print("  [HEAVY CONTINGENCY ALERT] FACTORY SUPPLY / RECEIVING OUTAGE DETECTED")
        for ev in contingency_events:
            print(f"  * [{ev['severity']}] {ev['message']}")
        print("!" * 94)
    else:
        df_profiles = df_base

    graph_paths = plot_energy_profiles(df_profiles, output_dir="results/graphs")
    print(f"      -> Saved dataset: data/generated/energy_profiles.csv ({len(df_profiles)} rows)")

    # 2. Module 2: Create & Simulate Industrial Energy Agents
    print("[2/9] Simulating industrial Buyer, Seller, and Battery (BESS) agents...")
    agent_df = simulate_agents_over_horizon(
        df_profiles,
        output_csv_path="results/tables/agent_results.csv",
    )
    print(f"      -> Saved table  : results/tables/agent_results.csv ({len(agent_df)} rows)")

    # 3-7. Modules 3, 4, 5, 6 & 7
    print("[3/9] Solving Centralized Convex Market Optimization (CLARABEL, INR ₹)...")
    print("[4/9] Solving Standard Exchange ADMM Distributed Optimization (rho = 0.10)...")
    print("[5/9] Solving Adaptive Event-Triggered ADMM Distributed Optimization (Module 6)...")
    print("[6/9] Validating 5-Bus 11 kV Distribution Grid Voltage & Thermal Feasibility (Module 7)...")
    print("[7/9] Evaluating and comparing all algorithms (Module 5)...")

    params = MicrogridParameters(
        battery_capacity_kwh=500.0 * scale_factor,
        battery_min_soc_kwh=50.0 * scale_factor,
        battery_init_soc_kwh=200.0 * scale_factor,
        battery_terminal_min_soc_kwh=200.0 * scale_factor,
        battery_charge_limit_kw=150.0 * scale_factor,
        battery_discharge_limit_kw=150.0 * scale_factor,
        pcc_max_kw=2000.0 * scale_factor,
    )
    eval_res = evaluate_and_compare_algorithms(
        df=df_profiles,
        params=params,
        admm_rho=0.10,
        admm_max_iters=150,
        admm_abs_tol=1e-3,
        admm_rel_tol=1e-4,
        comparison_csv_path="results/tables/algorithm_comparison.csv",
        comparison_graph_path="results/graphs/algorithm_comparison.png",
        convergence_graph_path="results/graphs/admm_convergence.png",
        adaptive_graph_path="results/graphs/adaptive_event_triggered_comparison.png",
        grid_csv_path="results/tables/grid_feasibility_results.csv",
        grid_graph_path="results/graphs/grid_feasibility_profile.png",
    )

    # 8. Module 8: Per-Factory P2P Settlement & Fairness Analysis
    print("[8/9] Computing Per-Factory P2P Financial Settlement & Jain's Fairness Index (Module 8)...")
    settle_res = compute_participant_settlement(
        df_profiles=df_profiles,
        schedule_df=eval_res["adaptive_admm"]["schedule_df"],
        seller_allocations=eval_res["adaptive_admm"]["seller_allocations"],
        params=params,
        output_csv_path="results/tables/participant_settlement.csv",
        output_graph_path="results/graphs/participant_settlement_chart.png",
    )

    # 9. Module 9: Multi-Seed & Penalty Parameter (rho) Research Experiments
    print("[9/10] Running Multi-Seed Robustness & Rho Sensitivity Research Experiments (Module 9)...")
    exp_res = run_research_experiments(
        seeds=[42, 101, 202, 303, 404],
        rho_values=[0.02, 0.05, 0.10, 0.20, 0.50],
        output_multi_seed_csv="results/tables/multi_seed_experiments.csv",
        output_rho_sweep_csv="results/tables/rho_sensitivity_experiments.csv",
        output_graph_path="results/graphs/research_experiments_summary.png",
    )

    # 10. Module 11: Active 11 kV Feeder Congestion Mitigation & Participant Scalability
    print("[10/10] Running Active Feeder Congestion Mitigation & Participant Scalability N=4..16 (Module 11)...")
    scal_res = run_congestion_and_scalability_study(
        output_congestion_csv="results/tables/feeder_congestion_study.csv",
        output_scalability_csv="results/tables/scalability_study.csv",
        output_graph_path="results/graphs/scalability_and_congestion.png",
    )

    comp_df = eval_res["comparison_df"]
    adap_comm = eval_res["adaptive_admm"]["agent_communication_summary"]
    grid_val = eval_res["grid_validation"]

    print("\n" + "=" * 94)
    print("  1. EXECUTIVE SUMMARY: ALGORITHM COMPARISON (24-HOUR HORIZON, INDIAN RUPEES ₹)")
    print("=" * 94)
    print(
        comp_df[
            [
                "algorithm",
                "total_trading_cost_inr",
                "cost_savings_vs_baseline_inr",
                "cost_savings_vs_baseline_pct",
                "computation_time_sec",
                "iterations",
                "messages_exchanged",
                "communication_savings_vs_std_admm_pct",
                "grid_safe",
            ]
        ].to_string(index=False)
    )

    print("\n" + "-" * 94)
    print("  2. MODULE 6: PER-AGENT EVENT-TRIGGERED COMMUNICATION BREAKDOWN")
    print("-" * 94)
    for ag, st in adap_comm.items():
        print(
            f"  {ag:<24}: Broadcasts Sent = {st['broadcasts_sent']:<3} | "
            f"Suppressed = {st['broadcasts_skipped']:<3} | "
            f"Comm Saved = {st['saving_pct']:.1f}%"
        )

    print("\n" + "-" * 94)
    print("  3. MODULE 7: 5-BUS 11 kV RADIAL DISTRIBUTION GRID FEASIBILITY SUMMARY")
    print("-" * 94)
    print(f"  All 24 Intervals Grid-Safe       : {grid_val['all_intervals_grid_safe']}")
    print(f"  Nodal Voltage Range (Safe: 0.95-1.05): [{grid_val['min_voltage_pu']:.5f}, {grid_val['max_voltage_pu']:.5f}] p.u.")
    print(f"  Peak Feeder Branch Thermal Load  : {grid_val['peak_line_loading_pct']:.2f}% (Limit: 100%)")
    print(f"  Peak PCC Transformer Load        : {grid_val['peak_pcc_loading_pct']:.2f}% (Limit: 100%)")
    print(f"  Estimated 24h Distribution Losses: {grid_val['total_network_losses_kwh']:.2f} kWh")

    print("\n" + "-" * 94)
    print("  4. MODULE 8: PER-FACTORY P2P FINANCIAL SETTLEMENT & FAIRNESS (INR ₹)")
    print("-" * 94)
    print(settle_res["settlement_df"].to_string(index=False))
    print(f"\n  All Factories Individually Rational (Save > ₹0) : {settle_res['all_individually_rational']}")
    print(f"  Jain's Fairness Index (Activity-Weighted)       : {settle_res['jains_fairness_index']:.4f}")

    print("\n" + "-" * 94)
    print("  5. MODULE 9: MULTI-SEED STOCHASTIC ROBUSTNESS & RHO SENSITIVITY SUMMARY")
    print("-" * 94)
    print(exp_res["multi_seed_df"].to_string(index=False))
    print(f"\n  Mean 24h Cost Savings Across 5 Seeds            : {exp_res['mean_savings_vs_baseline_pct']:.2f}%")
    print(f"  Mean Communication Savings Across 5 Seeds       : {exp_res['mean_comm_savings_pct']:.2f}%")
    print(f"  Max Cost Gap vs. Centralized Across 5 Seeds     : {exp_res['max_cost_gap_pct']:.4f}%")

    print("\n" + "-" * 94)
    print("  6. MODULE 11: ACTIVE 11 kV FEEDER CONGESTION MITIGATION & PARTICIPANT SCALABILITY")
    print("-" * 94)
    print(scal_res["congestion_df"].to_string(index=False))
    print("\n" + scal_res["scalability_df"].to_string(index=False))
    print("=" * 94)


    if contingency_events and pre_res is not None:
        cont_comp = analyze_contingency_redispatch(
            baseline_schedule_df=pre_res["schedule_df"],
            contingency_schedule_df=eval_res["adaptive_admm"]["schedule_df"],
            contingency_events=contingency_events,
        )
        print("\n" + "!" * 94)
        print("  [EVENT-TRIGGERED ADMM] BACKUP SOURCE RE-DISPATCH SUMMARY")
        for alert in cont_comp["alerts"]:
            print(f"  * [{alert['severity']}] {alert['message']}")
        print("!" * 94)

    for ev in eval_res["adaptive_admm"].get("event_notifications", [])[:6]:
        print(f"  [ADMM EVENT | Iter {ev['iteration']:>3}] {ev['title']}: {ev['message']}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Run Adaptive Event-Triggered ADMM Microgrid Simulation")
    parser.add_argument("--nodes", type=int, default=4, help="Number of industrial factory nodes (3..24)")
    parser.add_argument("--stop-supply", nargs="*", default=[], help="Factory IDs that stop supplying energy")
    parser.add_argument("--stop-receiving", nargs="*", default=[], help="Factory IDs that stop receiving energy")
    parser.add_argument("--contingency-hour", type=int, default=0, help="Start hour (0-23) for factory outage")
    args = parser.parse_args()
    main(
        num_nodes=args.nodes,
        stop_supply=args.stop_supply,
        stop_receiving=args.stop_receiving,
        contingency_hour=args.contingency_hour,
    )
