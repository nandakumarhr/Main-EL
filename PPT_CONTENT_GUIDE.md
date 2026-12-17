# PPT Presentation Content Guide
## Adaptive, Grid-Safe Decentralized Energy Trading for Industrial Microgrids

> **Currency:** Indian Rupees (₹, ₹/kWh)  
> **Simulation Horizon:** 24-Hour Rolling Horizon (1-hour dispatch intervals)  
> **Feeder Rating:** 11 kV Medium-Voltage Radial Feeder (5 Busses, PCC at Bus 0)  
> **Default Baseline Settings:** Random Seed = 42, ADMM $\rho = 0.10$, BESS = 500 kWh / 150 kW  

---

## Slide 1: Title & Overview
- **Project Title:** Adaptive, Grid-Safe Decentralized Energy Trading for Industrial Microgrids
- **Sub-theme:** Event-Triggered Consensus ADMM for High-Efficiency P2P Trading with 11 kV Feeder Physical Constraint Enforcement
- **Key Proposition:** A privacy-preserving, peer-to-peer (P2P) decentralized energy trading framework where industrial factories exchange rooftop solar surplus, coordinate a shared Battery Energy Storage System (BESS), and dynamically comply with voltage and thermal feeder limits while slashing wireless message exchanges by **60.17%**.

---

## Slide 2: Tools & Technologies Stack

| Layer / Component | Technology / Library | Purpose in the Project |
|---|---|---|
| **Programming Language** | Python 3.10+ | Core mathematical models, simulation pipelines, and scripts |
| **Convex Optimization** | **CVXPY 1.6+** | Declarative modeling of convex quadratic programs (QP) and second-order conic programs |
| **QP Solver Engine** | **Clarabel** | High-performance interior-point conic/QP solver executing centralized & agent subproblems |
| **Decentralized Coordination** | **Adaptive Event-Triggered ADMM** | Custom consensus ADMM algorithm with decaying innovation thresholds ($\tau_k$) |
| **Grid Power Flow Modeling** | **Linearized DistFlow (LinDistFlow)** | Radial power flow equations to enforce 11 kV voltage ($\pm 5\%$) and branch thermal ampacity limits |
| **Numerical Computing** | **NumPy & Pandas** | High-speed matrix operations, rolling energy balance, and telemetry time-series logging |
| **Visualization & Scientific Charts** | **Matplotlib & Seaborn** | Publication-grade multi-panel plots (residuals, SoC profiles, cash flow, feeder voltage profiles) |
| **Web Dashboard & SCADA UI** | **Streamlit** | Real-time web portal with animated 5-Bus SVG power flow, hour scrubber, and auto-play SCADA |
| **Testing & Quality Assurance** | **Pytest** | Automated test suite covering 34/34 integration, convergence, physical limits, and fairness tests |
| **Version Control & Deploy** | **Git & GitHub** | Distributed source control, automated setup scripts (`setup.bat`, `run_project.bat`, `setup.sh`) |

---

## Slide 3: Project Execution Pipeline (System Workflow)

The project executes through an automated, end-to-end 11-module pipeline:

```
[1. Synthetic Indian Microgrid Profiles]
     │ (4 Industrial factories + ToU Tariff ₹3.50–₹11.50/kWh + Weather noise)
     ▼
[2. Microgrid Agent Architecture]
     │ (Local cost functions, solar PV, flexible factory loads, shared 500 kWh BESS)
     ▼
[3. Centralized Optimal Dispatch (Benchmark)]
     │ (Global welfare benchmark via Clarabel: ₹67,595.21 / day)
     ▼
[4. Standard Consensus ADMM]
     │ (Full coordination: 77 iterations, 924 wireless messages exchanged)
     ▼
[5. Adaptive Event-Triggered ADMM]
     │ (Transmit only when ||x_m^k - x_m_prev|| > tau_k: 368 messages, 60.17% reduction)
     ▼
[6. 5-Bus 11 kV Physical Feeder Validation]
     │ (LinDistFlow: Voltage bounded in [0.95, 1.05] p.u., Line loadings < 100%)
     ▼
[7. P2P Bilateral Settlement & Fairness]
     │ (Mid-rate settlement, 100% Individual Rationality, Jain's Fairness Index = 0.8920)
     ▼
[8. Stress Tests & Sensitivity Sweeps]
     │ (5 Random Seeds, rho sweep 0.02–0.50, Active Feeder Congestion, 4–16 Factory Scalability)
     ▼
[9. Interactive Control Center (Streamlit)]
       (Live animated 11 kV feeder SCADA, interactive 24h playback, telemetry export)
```

### Execution Steps for Evaluator Demo:
1. **Automated Verification:** Run `python -m pytest -v` (34 passed in ~25s).
2. **Batch Simulation:** Run `python main.py` (executes all mathematical modules, writes CSVs & high-res PNG figures).
3. **Web SCADA Dashboard:** Run `python -m streamlit run app.py` (opens `http://localhost:8501` featuring landing page, live 11 kV feeder SCADA simulator, speed controls, and interactive modules).

---

## Slide 4: Industrial Microgrid Architecture (Participants)

Four distinct industrial prosumers connected along an 11 kV radial distribution feeder with a shared BESS at Bus 3:

* **Factory A (Bus 1 - Solar Assembly):**
  - Solar PV: **450 kW** | Load Peak: **190 kW** (08:00–17:00 shift) | Net Role: *Midday Net Exporter*
* **Factory B (Bus 2 - 24/7 Heavy Foundry):**
  - Solar PV: **120 kW** | Load Peak: **380 kW** (Continuous heavy load) | Net Role: *Constant Net Importer*
* **Factory C (Bus 3 - Chemical Plant Two-Shift):**
  - Solar PV: **240 kW** | Load Peak: **290 kW** (Morning & evening shifts) | Net Role: *Net Importer*
* **Factory D (Bus 4 - Eco Solar Warehouse Hub):**
  - Solar PV: **500 kW** | Load Peak: **115 kW** (Low internal demand) | Net Role: *Heavy Net Exporter*
* **Shared BESS (Bus 3):**
  - Capacity: **500 kWh** | Power Limit: **150 kW** | Efficiency: **95% charge/discharge** | Target End SoC: $\ge 200\text{ kWh}$

---

## Slide 5: Partial Results & Performance Metrics

### 1. Daily Economic Cost & Savings Comparison (Seed 42)
| Dispatch Method | Daily Operating Cost (₹) | Daily Cost Savings (₹) | % Savings vs Baseline | Message Exchanges | Communication Savings |
|---|---|---|---|---|---|
| **Uncoordinated Baseline** | **₹83,264.10** | ₹0.00 | 0.00% | 0 | — |
| **Centralized Benchmark (Clarabel)** | **₹67,595.21** | ₹15,668.88 | **18.82%** | 12 (Central entity) | — |
| **Standard ADMM ($\rho=0.10$)** | **₹67,596.56** | ₹15,667.54 | **18.82%** | 924 | 0.00% |
| **Adaptive ADMM (Event-Triggered)** | **₹67,596.55** | ₹15,667.54 | **18.82%** | **368** | **60.17%** |

*Note: The cost gap between decentralized Adaptive ADMM and the centralized theoretical benchmark is less than **₹1.34/day (0.002%)**, proving near-lossless economic convergence.*

---

## Slide 6: Multi-Seed Robustness & Sensitivity Results

### 1. Robustness across 5 Weather & Load Scenarios (Multi-Seed Analysis)
| Seed # | Baseline Cost (₹) | Optimal Cost (₹) | Daily Savings (₹) | Savings % | Communication Reduction |
|---|---|---|---|---|---|
| **Seed 42** | ₹83,264.10 | ₹67,595.21 | ₹15,668.88 | **18.82%** | **60.17%** |
| **Seed 101** | ₹83,129.57 | ₹67,366.93 | ₹15,762.64 | **18.96%** | **62.50%** |
| **Seed 202** | ₹85,610.87 | ₹69,238.59 | ₹16,372.28 | **19.12%** | **63.42%** |
| **Seed 303** | ₹83,140.71 | ₹67,420.59 | ₹15,720.12 | **18.91%** | **63.08%** |
| **Seed 404** | ₹87,234.84 | ₹71,113.81 | ₹16,121.03 | **18.48%** | **63.25%** |
| **5-Seed Mean** | **₹84,476.02** | **₹68,547.03** | **₹15,928.99** | **18.86%** | **62.48%** |

### 2. Penalty Parameter ($\rho$) Sensitivity
- Small $\rho = 0.02 \to 44$ iterations, 66.67% message savings (higher initial oscillation).
- Balanced $\rho = 0.10 \to 77$ iterations, 60.17% message savings, 0.002% optimality gap.
- Large $\rho = 0.50 \to 150$ iterations (conservative convergence).

---

## Slide 7: Individual Factory Settlement & Fairness

### 1. Per-Factory Financial Savings Breakdown
| Factory | Standalone Bill (₹) | Cooperative P2P Bill (₹) | Net Financial Savings (₹) | % Bill Reduction |
|---|---|---|---|---|
| **Factory A** | ₹14,210.45 | ₹11,391.57 | **+₹2,818.88** | 19.84% |
| **Factory B** | ₹46,892.12 | ₹40,942.53 | **+₹5,949.59** | 12.69% |
| **Factory C** | ₹28,451.80 | ₹26,486.57 | **+₹1,965.23** | 6.91% |
| **Factory D** | -₹6,290.27 (Rev) | -₹11,224.11 (Rev) | **+₹4,933.84** | +78.44% higher revenue |
| **Total Cluster**| **₹83,264.10** | **₹67,596.55** | **+₹15,667.54** | **18.82%** |

### 2. Fairness & Stability Guarantees
- **Individual Rationality (IR):** **100%** (Every participant incurs strictly lower expenses or earns higher export revenue than standalone operation; zero free-riding).
- **Jain's Fairness Index:** **0.8920** (Demonstrates equitable surplus distribution across both net producers and heavy consumers).
- **BESS Arbitrage Sharing:** Battery cost and arbitrage benefits are shared pro-rata according to P2P volume contribution.

---

## Slide 8: Grid Feasibility & Congestion Management

### 1. Baseline Feeder Health (Normal Operation)
- **Voltage Range:** $[1.0000, 1.0051]$ p.u. (Strictly within the statutory limits $[0.95, 1.05]$ p.u.).
- **Peak Line Loading:** **58.8%** on PCC Branch 0–1 under peak reverse solar export ($280.9\text{ kW}$). Zero thermal overload.

### 2. Active Feeder Congestion Control (Weak Feeder Stress Test)
- When PCC line thermal rating is intentionally throttled to **$150\text{ kW}$**:
  - Uncoordinated dispatch violates line capacity by **$130.9\text{ kW}$ (187.3% overload)** during peak solar hours.
  - Grid-Safe ADMM activates internal congestion shadow prices, curtailing/re-routing excess power into the BESS ($+150\text{ kW}$ charge rate) and maintaining feeder flow strictly at $\le 150\text{ kW}$ without transformer tripping.

---

## Slide 9: Project Status (What Is Done & Verified)

* [x] **Mathematical Modeling & Core Algorithms:** Centralized QP, Standard ADMM, Adaptive Event-Triggered ADMM, and LinDistFlow all fully implemented and numerically validated.
* [x] **Currency & Tariff Adaptation:** All models calibrated to Indian utility standards (₹ INR, ToU peak/off-peak pricing, Wheeling charges).
* [x] **Automated Testing Suite:** 34 out of 34 unit & integration tests passing (`python -m pytest`).
* [x] **Scalability & Stress Testing:** Scaled up to 16 factories and 5 independent weather seeds with verified convergence.
* [x] **Web Application & SCADA GUI:** Modern light-mode Streamlit dashboard with 7 functional modules, landing page, interactive SVG power flow, and animated 24h SCADA playback.
* [x] **Cross-Platform One-Click Runners:** Complete batch and shell scripts (`run_project.bat`, `setup.bat`, `setup.sh`) for instant deployment on any evaluator machine.

---

## Slide 10: Limitations & Future Enhancements

| Current Limitations | Proposed Future Enhancements |
|---|---|
| **Simplified LinDistFlow Power Flow:** Uses linearized real power flow ($r_{ij} P_{ij} / P_{base}$); reactive power ($Q$) and branch losses ($I^2R$) are neglected. | Integration of full non-linear AC Optimal Power Flow (ACOPF) using Pandapower or second-order cone relaxations (SOCP). |
| **Deterministic Day-Ahead Forecast:** Solar generation and factory load curves are assumed known over the 24-hour horizon. | Incorporation of Model Predictive Control (MPC) or Distributionally Robust Optimization (DRO) to handle real-time solar intermittency and cloud transients. |
| **Single Centralized Coordinator for Residuals:** Coordinator aggregates net mismatch $\sum x_m$, which still presents a single point of failure. | Fully distributed peer-to-peer gossip algorithms or edge blockchain smart contracts removing the central aggregator entirely. |
| **Battery Degradation Approximation:** Constant 95% charging efficiency with linear state boundaries, omitting non-linear battery degradation costs. | Implementation of cycle-life Rainflow counting or semi-empirical battery degradation cost functions inside the local BESS QP subproblem. |
| **Static Radial Feeder Topology:** Assumes a fixed radial 5-bus network structure. | Support for meshed industrial microgrids and dynamic network reconfiguration during feeder branch faults or islanded microgrid transitions. |

---

## Slide 11: Summary & Key Takeaways for Evaluators

1. **Economic Viability:** Achieves **18.82% daily operating cost reduction** (₹15,668 saved/day) through local solar self-consumption and battery peak shaving.
2. **Communication Breakthrough:** Event-triggered adaptive thresholding slashes communication overhead by **60.17% (368 vs 924 messages)** without sacrificing economic optimality (gap $< 0.002\%$).
3. **Physical Feeder Safety:** Eliminates transformer overloads and reverse-power overvoltages via embedded LinDistFlow grid constraints.
4. **Equitable Cooperation:** 100% Individual Rationality ensures every factory gains economically, validated by a high Jain's Fairness Index of **0.8920**.
5. **Interactive Demonstration:** Production-ready SCADA web portal with real-time 11 kV feeder animation, multi-speed scrubber, and full telemetry export.

