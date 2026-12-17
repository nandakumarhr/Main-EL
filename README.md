# Adaptive, Grid-Safe Decentralized Energy Trading for Industrial Microgrids

## 1. Project Overview
This repository implements a complete software simulation, convex optimization benchmark, adaptive event-triggered distributed optimization algorithm, 5-bus 11 kV radial distribution grid validator, per-factory financial settlement & fairness evaluator, multi-seed / $\rho$-sensitivity research testbed, and interactive Streamlit dashboard for peer-to-peer (P2P) energy trading in an industrial microgrid (modeled in **Indian Rupees ₹ INR**).

### Completed Modules
- **Module 0 (`requirements.txt`, `.venv`):** Python 3.14 environment with `numpy`, `pandas`, `matplotlib`, `scipy`, `cvxpy`, `clarabel`, `pytest`, and `streamlit`.
- **Module 1 (`src/data_generator.py`):** Reproducible synthetic 24-hour solar PV generation, multi-shift industrial factory demand profiles (`Factory_A` to `Factory_D`), net surplus/deficit calculations, and Indian HT Time-of-Use (TOU) electricity tariffs (`₹6.00/kWh` off-peak, `₹8.50/kWh` daytime, `₹11.50/kWh` peak; feed-in `₹3.00–₹4.20/kWh`).
- **Module 2 (`src/agents.py`):** Object-oriented industrial microgrid participants (`BuyerAgent`, `SellerAgent`, and `BatteryAgent`) with strict State-of-Charge (SoC) transition physics, round-trip charging/discharging efficiencies, and capacity/power limit enforcement.
- **Module 3 (`src/centralized_optimizer.py`):** Multi-period centralized convex market optimization solved via `CVXPY` + `CLARABEL` minimizing net utility import cost, P2P wheeling fees (`₹0.10/kWh`), and battery degradation (`₹0.50/kWh`).
- **Module 4 (`src/admm_optimizer.py`):** Standard Exchange Alternating Direction Method of Multipliers (ADMM) distributed optimization across $M = 6$ autonomous agents.
- **Module 5 (`src/evaluation.py` & `main.py`):** Quantitative performance comparison across Uncoordinated Baseline, Centralized Convex Optimization, Standard ADMM, and Adaptive Event-Triggered ADMM.
- **Module 6 (`src/adaptive_admm_optimizer.py`):** **Adaptive Event-Triggered ADMM** with doubly-adaptive summable triggering thresholds, reducing inter-agent message broadcasts by **60.17%** while matching the centralized optimal cost within **`0.002%` (`₹1.34`)**.
- **Module 7 (`src/grid_validator.py` & `app.py`):** **5-Bus 11 kV Radial Distribution Grid Feasibility Validator** (verifying nodal voltages within `[0.95, 1.05] p.u.` and feeder thermal loading `< 100%`) and **Interactive Streamlit Dashboard**.
- **Modules 8 & 9 (`src/experiments_and_settlement.py` & `tests/test_experiments_and_settlement.py`):** **Per-Factory P2P Financial Settlement, Individual Rationality, Jain's Fairness Index (`0.8920` on net savings)**, and **Multi-Seed / Penalty Parameter $\rho$ Sensitivity Research Experiments**.
- **Module 10 (`app.py`, `main.py`, `PROJECT_PARTIAL_RESULTS_AND_EVALUATION.md`):** **Interactive 6-Tab Streamlit Dashboard, End-to-End Pipeline Integration, and Complete Faculty Evaluation & Viva Guide in Indian Rupees (`₹ INR`)**.
- **Module 11 (`src/scalability_and_congestion.py` & `tests/test_scalability_and_congestion.py`):** **Active 11 kV Feeder Congestion Mitigation** and **Participant Scalability Analysis ($N = 4, 8, 12, 16$ industrial factories; 34/34 total unit tests passing)**.

---

## 2. Quick Setup for Teammates (New Laptop)

**Prerequisites:** [Python 3.10+](https://www.python.org/downloads/) (tick **"Add Python to PATH"** during install) and [Git](https://git-scm.com/downloads).

```powershell
git clone https://github.com/Akashgouda619/Adaptive-Grid-Safe-Decentralized-Energy-Trading-for-Industrial-Microgrids.git
cd Adaptive-Grid-Safe-Decentralized-Energy-Trading-for-Industrial-Microgrids
```
(Or on GitHub click **Code → Download ZIP** and extract it.)

| OS | Step 1: Install everything (once) | Step 2: Run the project |
| :--- | :--- | :--- |
| **Windows** | Double-click **`setup.bat`** | Double-click **`run_project.bat`** (menu: simulation / dashboard / tests) |
| **macOS / Linux** | `bash setup.sh` | `.venv/bin/python main.py` or `.venv/bin/python -m streamlit run app.py` |

`setup.bat` / `setup.sh` automatically find Python, create a `.venv` virtual environment, install all packages from `requirements.txt` (needs internet), and run the 34 tests to confirm the install.

See [PROJECT_GUIDE.md](PROJECT_GUIDE.md) for a full explanation of the simulation, graphs, and results.

---

## 3. How to Run
### A. Execute Full End-to-End Simulation & Research Experiments
```powershell
.\.venv\Scripts\python.exe main.py
```
### B. Run Complete Unit Test Suite (33 Tests)
```powershell
.\.venv\Scripts\python.exe -m pytest -v
```
### C. Launch Interactive Streamlit Dashboard
```powershell
.\.venv\Scripts\python.exe -m streamlit run app.py
```

---

## 4. Summary of Final Benchmark Results (24-Hour Horizon, Indian Rupees ₹ INR)

| Algorithm | Total Net Trading Cost (₹ INR) | Savings vs. Baseline (₹) | Savings (%) | Solve Time (s) | Iterations | Messages Exchanged | Comm. Savings vs. Std ADMM (%) | Grid-Safe (5-Bus 11 kV) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **Uncoordinated Baseline** | ₹83,264.10 | ₹0.00 | 0.00% | 0.0010 s | 1 | 0 | — | True |
| **Centralized Optimization (Clarabel)** | ₹67,595.21 | ₹15,668.88 | 18.82% | 0.3075 s | 1 | 12 | — | True |
| **Standard Exchange ADMM ($\rho=0.10$)** | ₹67,596.56 | ₹15,667.54 | 18.82% | 0.6512 s | 77 | 924 | 0.00% | True |
| **Adaptive Event-Triggered ADMM ($\rho=0.10$)** | **₹67,596.55** | **₹15,667.54** | **18.82%** | **0.5567 s** | **77** | **368** | **60.17%** | **True** |

### Per-Factory Financial Settlement & Individual Rationality (Module 8)
| Participant | Factory Archetype | P2P Bought (kWh) | P2P Sold (kWh) | Standalone Bill (₹) | Cooperative Bill (₹) | Net 24h Savings (₹) | Individually Rational? |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **Factory_A** | Solar_Rich_Assembly | 40.53 | 1,116.72 | ₹1,203.00 | -₹1,615.89 | **+₹2,818.88** | True |
| **Factory_B** | Heavy_Foundry_24_7 | 2,376.04 | 0.00 | ₹57,714.38 | ₹51,764.79 | **+₹5,949.59** | True |
| **Factory_C** | Chemical_Processing_TwoShift | 750.90 | 0.85 | ₹28,250.26 | ₹26,285.03 | **+₹1,965.23** | True |
| **Factory_D** | Eco_Warehouse_SolarHub | 37.89 | 1,991.44 | -₹3,903.55 | -₹8,837.38 | **+₹4,933.84** | True |
| **Total / Summary** | **Jain's Fairness Index (Savings): `0.8920`** | **3,205.36** | **3,109.01** | **₹83,264.10** | **₹67,596.55** | **+₹15,667.54** | **100% (4/4)** |

### Multi-Seed Robustness & $\rho$ Sensitivity Summary (Module 9)
- **Across 5 Independent Random Seeds (`42, 101, 202, 303, 404`):**
  - Mean 24h cost savings vs. uncoordinated baseline: **`18.86%`** (`18.48%` to `19.12%`).
  - Mean communication reduction of Adaptive Event-Triggered ADMM vs. Standard ADMM: **`62.48%`** (`60.17%` to `63.42%`).
  - Maximum optimality gap vs. centralized solver: **`0.0037%`**.
- **Across Penalty Parameter $\rho \in \{0.02, 0.05, 0.10, 0.20, 0.50\}$:**
  - Adaptive Event-Triggered ADMM consistently saves **`60.17% – 66.67%`** of inter-agent messages while remaining within **`0.036%`** of the centralized optimum.

### 5-Bus 11 kV Distribution Grid Validation Summary
- **Nodal Voltage Range:** `[0.99122 p.u., 1.00507 p.u.]` (strictly within IEEE / Indian Grid Code safe limits `[0.95, 1.05] p.u.`).
- **Peak Feeder Branch Loading:** `82.96%` (strictly below `100%` thermal rating).
- **Peak PCC Transformer Loading:** `36.57%` of `2000 kVA` rating.
- **Estimated 24h Distribution Ohmic Losses:** `58.75 kWh`.
