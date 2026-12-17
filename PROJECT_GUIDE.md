# Project Guide: How to Run, How the Simulation Works, and What Every Graph and Value Means

**Project:** Adaptive, Grid-Safe Decentralized Energy Trading for Industrial Microgrids
**Currency:** Indian Rupees (₹, ₹/kWh)
**Test status:** 34 out of 34 automated tests pass (`python -m pytest -v`)

> All numbers in this guide come from the files the code generates with the default settings (seed = 42, battery = 500 kWh / 150 kW, ρ = 0.10). If you change the settings in the dashboard, the numbers change. See [Section 9](#9-important-notes-before-the-demo).

---

## Table of Contents
1. [How to Run the Project (Step by Step)](#1-how-to-run-the-project-step-by-step)
2. [Project in Simple Words](#2-project-in-simple-words)
3. [How the Simulation Works (Pipeline)](#3-how-the-simulation-works-pipeline)
4. [What Is the Random Seed?](#4-what-is-the-random-seed)
5. [What Is the ADMM Penalty Parameter ρ?](#5-what-is-the-admm-penalty-parameter-ρ)
6. [The Website (Streamlit Dashboard) Explained](#6-the-website-streamlit-dashboard-explained)
7. [Every Graph Explained](#7-every-graph-explained)
8. [Every Generated Value Explained](#8-every-generated-value-explained)
9. [Important Notes Before the Demo](#9-important-notes-before-the-demo)
10. [Project Files Map](#10-project-files-map)

---

## 1. How to Run the Project (Step by Step)

### Step 1: Open a terminal in the project folder
In VS Code or Antigravity press `` Ctrl + ` ``, or open Windows PowerShell, then run:
```powershell
cd "C:\Users\Akash\Adaptive, Grid-Safe Decentralized Energy Trading for Industrial Microgrids"
```

### Step 2: Activate the virtual environment (recommended)
```powershell
.\.venv\Scripts\Activate.ps1
```
Your prompt should now start with `(.venv)`.

> If PowerShell blocks the script with an "execution policy" error, run this once and then try again:
> ```powershell
> Set-ExecutionPolicy -Scope CurrentUser RemoteSigned
> ```
> You can also skip activation and use the full path `.\.venv\Scripts\python.exe` in every command below.

### Step 3 (only on a new computer): Install dependencies
```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```
Skip this step on your own laptop. Everything is already installed there.

### Step 4: Run the automated tests
```powershell
python -m pytest -v
```
Expected result: `34 passed` in about 25–30 seconds.

### Step 5: Run the complete simulation
```powershell
python main.py
```
This command:
- runs Modules 1 to 11
- writes all CSV tables to `results/tables/`
- writes all graphs to `results/graphs/`
- prints summary tables in the terminal

It takes about 20–40 seconds because it also runs the multi-seed, ρ-sweep and scalability experiments.

### Step 6: Open the website (dashboard)
```powershell
python -m streamlit run app.py
```
- Your browser opens **http://localhost:8501**. If it does not open, Ctrl + Click the link shown in the terminal.
- To stop the dashboard, click the terminal and press `Ctrl + C`.

> Use `python -m streamlit`, not `streamlit.exe`. The `.exe` launcher is not present in this virtual environment.

### Quick command summary
| Purpose | Command |
|---|---|
| Activate environment | `.\.venv\Scripts\Activate.ps1` |
| Run tests | `python -m pytest -v` |
| Run full simulation | `python main.py` |
| Open dashboard | `python -m streamlit run app.py` |

---

## 2. Project in Simple Words

**Setting:** An industrial estate has 4 factories on one 11 kV electrical feeder. They share one battery and connect to the electricity utility (DISCOM) at a single point called the **PCC (Point of Common Coupling)**.

| Factory | Type | Solar capacity | Base / peak demand | Working hours |
|---|---|---|---|---|
| Factory_A | Solar_Rich_Assembly | 450 kW | 70 / 190 kW | 08:00–17:00 |
| Factory_B | Heavy_Foundry_24_7 | 120 kW | 260 / 380 kW | 06:00–22:00 |
| Factory_C | Chemical_Processing_TwoShift | 240 kW | 130 / 290 kW | 06:00–20:00 |
| Factory_D | Eco_Warehouse_SolarHub | 500 kW | 55 / 115 kW | 07:00–18:00 |

**Shared battery:** 500 kWh capacity, 50 kWh minimum, starts at 200 kWh and must end the day with at least 200 kWh. It charges and discharges at up to 150 kW, with 95% efficiency each way.

**The problem:** At midday, Factories A and D have extra solar power. Without coordination they sell it to the utility for only about ₹3.50/kWh. At the same time, Factories B and C buy from the utility at about ₹8.50/kWh, and at about ₹11.50/kWh in the evening. Money is lost on both sides.

**Our solution:**
1. **Peer-to-peer (P2P) trading.** Factories with extra solar sell to neighbours at a middle price. The battery stores midday solar for the expensive evening.
2. **Optimization.** The computer decides, for every hour, who supplies whom, when the battery charges or discharges, and how much to import or export.
3. **Decentralized (ADMM).** Each factory solves its own small problem and shares only its power requests, never its private data.
4. **Adaptive event-triggered ADMM (our contribution).** A factory sends an update only when its plan has changed noticeably. This cuts communication by about 60%.
5. **Grid safety check.** The final plan is checked on a 5-bus 11 kV feeder model to confirm that voltages and line loads stay within safe limits.
6. **Fair settlement.** We calculate each factory's bill and check that every factory saves money.

---

## 3. How the Simulation Works (Pipeline)

```mermaid
flowchart TD
    A["1. Data Generator<br/>seed -> solar, demand, prices"] --> B[("energy_profiles.csv<br/>96 rows = 4 factories x 24 h")]
    B --> C["2. Agents<br/>simple rule-based simulation"]
    B --> D0["Baseline<br/>no sharing, grid only"]
    B --> D["3. Centralized Optimizer<br/>CVXPY + CLARABEL (true optimum)"]
    B --> E["4. Standard ADMM<br/>6 agents, all send every round"]
    B --> F["6. Adaptive Event-Triggered ADMM<br/>agents send only when needed"]
    F --> G["7. 11 kV Grid Validator<br/>voltages and line loading"]
    D0 --> H["5. Evaluation<br/>comparison table and charts"]
    D --> H
    E --> H
    F --> H
    G --> H
    F --> I["8. Per-Factory Settlement<br/>bills, savings, fairness"]
    B --> J["9. Multi-Seed and rho Experiments"]
    B --> K["11. Congestion and Scalability"]
    H --> L["10. Dashboard app.py / Terminal main.py"]
    I --> L
    J --> L
    K --> L
```

### Step 1: Generate data (`src/data_generator.py`)
For each of the 24 hours (t = 0 to 23), the generator produces three things.

- **Solar output.** A bell-shaped curve between sunrise (06:00) and sunset (18:30), multiplied by a random "cloud" factor:

  $$G_i(t) = C_i \cdot \sin^{1.15}\!\left(\pi \frac{t-6}{18.5-6}\right)\cdot(1+\varepsilon_t), \quad \varepsilon_t \sim \mathcal{N}(0,\,0.07)$$

  The cloud factor $(1+\varepsilon_t)$ is clipped to the range 0.55–1.05.

- **Demand.** Each factory has a base load plus a shift pattern that depends on its type:
  - Foundry: steady high load
  - Two-shift chemical plant: a lunch-time dip
  - Warehouse: morning and evening peaks

  Random noise of ±5% is added.

- **Prices (Indian HT time-of-use tariff).** A small random jitter is added to each hour.

  | Time | Grid buy price | Feed-in (sell) price |
  |---|---|---|
  | 17:00–21:00 (peak) | ≈ ₹11.50 | ≈ ₹4.20 |
  | 08:00–17:00 (day) | ≈ ₹8.50 | ≈ ₹3.50 |
  | Night | ≈ ₹6.00 | ≈ ₹3.00 |

  The P2P reference price is the midpoint: $\pi_{p2p} = (\pi_{buy} + \pi_{sell})/2$.

- **Surplus and deficit** for each factory:
  - Surplus = max(0, solar − demand)
  - Deficit = max(0, demand − solar)

### Step 2: Rule-based agents (`src/agents.py`)
`BuyerAgent`, `SellerAgent` and `BatteryAgent` objects follow simple hour-by-hour rules. This shows the physical limits, such as battery state of charge (SoC) and power limits. It is not the optimizer.

### Step 3: Baseline (no cooperation)
Every factory buys its whole deficit from the grid and sells its whole surplus to the grid. **Baseline cost = ₹83,264.10 per day.**

### Step 4: Centralized optimization (`src/centralized_optimizer.py`)
One solver (CVXPY with the CLARABEL solver) sees everything and minimizes the total daily cost:

$$\min \sum_t \Big[\pi_{buy}(t)\,G_{imp}(t) - \pi_{sell}(t)\,G_{exp}(t) + 0.10\,P_{p2p}(t) + 0.50\,\big(P_{ch}(t)+P_{dis}(t)\big)\Big] + \text{small regularization}$$

The terms are:
- **₹0.10/kWh:** P2P wheeling fee
- **₹0.50/kWh:** battery wear cost

The constraints are:
- **Power balance every hour:** solar sold + battery discharge + grid import = demand + battery charge + grid export
- **Battery limits:** SoC between 50 and 500 kWh, charge and discharge at most 150 kW
- **Battery SoC update:**

  $$SoC(t+1) = SoC(t) + 0.95\,P_{ch}(t) - P_{dis}(t)/0.95$$

**Result:** ₹67,595.21 per day. This is the true optimum, the "answer key".

### Step 5: Standard ADMM (`src/admm_optimizer.py`)
The same problem is split across **6 agents**: the 4 factories, the battery and the PCC/grid agent. In every round (iteration):
1. Each agent solves its own small problem, using the current "price signal".
2. The agents report their planned power, and the coordinator computes the average imbalance $\bar{x}$.
3. The price signal is updated: $u \leftarrow u + \bar{x}$. If demand is higher than supply, the price goes up.
4. This repeats until the imbalance (primal residual) and the change between rounds (dual residual) are both very small.

Every agent sends and receives one message per round. So 77 rounds × 6 agents × 2 = **924 messages**.

### Step 6: Adaptive event-triggered ADMM (`src/adaptive_admm_optimizer.py`)
The rounds work the same way, but an agent **transmits only if its plan changed by more than a threshold τ**:

$$\text{send if } \|x_m^{k} - \hat{x}_m\| > \tau_k, \qquad \tau_k = \text{clip}\Big(\big(0.25\,\tfrac{r_{k-1}}{\sqrt{6}} + 5.0\big)\cdot 0.90^{k},\ 10^{-5},\ 50\Big)$$

where:
- $\hat{x}_m$ is the last value the agent sent
- $r_{k-1}$ is the previous primal residual
- $k$ is the round number

The threshold shrinks every round, so the final answer stays accurate. Factories whose plans stop changing simply stop sending. **Result:** 368 messages instead of 924, a 60.17% saving, at almost the same cost (₹67,596.55).

### Step 7: Grid safety check (`src/grid_validator.py`)
The adaptive ADMM schedule is placed on a 5-bus radial feeder:

> PCC (Bus 0) → Factory_A (Bus 1) → Factory_B (Bus 2) → Factory_C + Battery (Bus 3) → Factory_D (Bus 4)

For every hour the validator:
- computes the line flows
- computes the bus voltages with a simplified linear model: $V_j = V_i - r_{ij}\,P_{ij}/P_{base}$
- checks voltages are within 0.95–1.05 p.u.
- checks line loading is at most 100% of the line rating (lines rated 1200, 800, 700 and 700 kW; PCC 2000 kW)

### Step 8: Settlement and fairness (`src/experiments_and_settlement.py`)
Each factory's local purchases and sales are priced at the P2P reference price (± half the wheeling fee). Grid trades are priced at grid prices. The battery's net benefit is shared in proportion to each factory's P2P trading volume. The code then:
- compares each factory's bill with its standalone (no-sharing) bill
- calculates **Jain's fairness index**

### Step 9: Experiments
- **Multi-seed:** repeats everything for 5 different days (seeds 42, 101, 202, 303 and 404).
- **ρ sensitivity:** repeats ADMM for ρ = 0.02, 0.05, 0.10, 0.20 and 0.50.

### Step 10: Congestion and scalability (`src/scalability_and_congestion.py`)
- **Congestion:** lowers the PCC/feeder rating, shows that the normal plan overloads it, and shows that adding the limit to ADMM fixes the overload.
- **Scalability:** repeats the study with 4, 8, 12 and 16 factories. The battery is scaled with the number of factories.

---

## 4. What Is the Random Seed?

The data uses random numbers for clouds, demand noise and price jitter. A computer's random numbers come from a formula that needs a starting number, called the **seed**.

- **Same seed → exactly the same data every time.** Seed 42 always gives the same solar, demand and prices, which is why our results are repeatable.
- **Different seed → a different "day".** It might be cloudier or have different load noise. The factory types and the tariff structure stay the same.
- In the code: `rng = np.random.default_rng(seed)` in `generate_energy_profiles()`.
- We use **seed 42** for the main results. **Seeds 42, 101, 202, 303 and 404** are used to show the results do not depend on one lucky day.

**Simple viva answer:** *"The seed fixes the random number generator so the synthetic day is reproducible. Changing the seed simulates a different day with different weather and load noise. We tested 5 seeds and got 18.48% to 19.12% cost savings every time."*

| Seed | Baseline cost | Optimal cost | Cost saving | Message saving |
|---|---|---|---|---|
| 42 | ₹83,264.10 | ₹67,595.21 | 18.82% | 60.17% |
| 101 | ₹83,129.57 | ₹67,366.93 | 18.96% | 62.50% |
| 202 | ₹85,610.87 | ₹69,238.59 | 19.12% | 63.42% |
| 303 | ₹83,140.71 | ₹67,420.59 | 18.91% | 63.08% |
| 404 | ₹87,234.84 | ₹71,113.81 | 18.48% | 63.25% |
| **Mean** | | | **18.86%** | **62.48%** |

---

## 5. What Is the ADMM Penalty Parameter ρ?

ADMM is like a negotiation. In each round every agent proposes a plan, the coordinator measures the total mismatch, and a price signal is adjusted. **ρ (rho)** controls **how strongly each agent is pulled toward agreement** in every round.

Each agent minimizes:

$$\text{own cost} + \frac{\rho}{2}\,\big\|\,x_m - \text{target}_m\,\big\|^2$$

| ρ value | Behaviour |
|---|---|
| Small (e.g. 0.02) | Agents mostly follow their own cost and change their plans a lot each round. Fewer rounds here, but it can be less precise. |
| Large (e.g. 0.50) | Agents are pushed hard to stay near the target, so they move in tiny steps. Convergence is slow, and the run hit the 150-round limit. |
| 0.10 (our default) | Good balance: 77 rounds and a cost within 0.002% of the optimum. |

**Why 0.10?** Prices are in rupees, around ₹6–11/kWh. ρ has to be on a similar scale to the price gradients. When we switched from US dollars to rupees (about 50× larger numbers), ρ was scaled from 0.002 to 0.10.

**Results of the ρ sweep (seed 42):**

| ρ | Rounds | Std ADMM messages | Adaptive messages | Message saving | Cost gap vs optimum |
|---|---|---|---|---|---|
| 0.02 | 44 | 528 | 176 | 66.67% | 0.0272% |
| 0.05 | 54 | 648 | 252 | 61.11% | 0.0359% |
| **0.10** | **77** | **924** | **368** | **60.17%** | **0.0020%** |
| 0.20 | 150 (limit) | 1,800 | 706 | 60.78% | 0.0022% |
| 0.50 | 150 (limit) | 1,800 | 644 | 64.22% | 0.0214% |

**Conclusion:** Adaptive ADMM saved 60–67% of messages for every ρ value tested. ρ = 0.10 gave the best accuracy in a reasonable number of rounds.

**Simple viva answer:** *"ρ is the penalty weight in ADMM's augmented Lagrangian. It sets how strongly agents are pushed to agree each round. Too small and agreement is loose. Too large and progress is slow. We tested five values and chose 0.10."*

---

## 6. The Website (Streamlit Dashboard) Explained

The command `python -m streamlit run app.py` opens an interactive industrial energy management portal (or double-click `run_project.bat`).

### Landing / Entry Page
When the app first loads, an **Entry / Splash Page** appears introducing the system:
- **System Architecture:** 5-Bus 11 kV Feeder, 4 Industrial Prosumers, 500 kWh Shared Battery, Clarabel Solver, Adaptive ADMM.
- **Key Engineering Highlights:** 60.17% communication reduction, 18.82% cost savings (₹15,668/day), 100% individual rationality, grid voltage safety within ±5% (0.95–1.05 p.u.).
- **"🚀 Enter 11 kV Cluster Control Center" Button:** Click to launch the full live monitoring and control dashboard.
- **Return anytime:** A button labeled **"🏠 Back to Entry Page"** is available in the left sidebar to return to the landing overview.

### Left sidebar: inputs & settings
| Control | What it changes |
|---|---|
| **Random Seed** | Which synthetic day is simulated (default: 42; see Section 4) |
| **Battery Capacity (kWh)** | Size of the shared battery (200–1000 kWh; default: 500 kWh) |
| **Battery Power Limit (kW)** | Maximum battery charge/discharge rate (50–300 kW; default: 150 kW) |
| **ADMM Penalty (ρ)** | Penalty factor ρ for both ADMM methods (default: 0.10; see Section 5) |
| **Navigation Section** | Quick sidebar links to jump directly to any of the 7 workspace modules |

### Top Overview & Interactive Pill Tabs
The dashboard follows a clean white-card and warm solar-amber (`#F5B800`) light theme. You can switch between modules using the large pill buttons at the top or the **◀ Prev / Next ▶** step navigation buttons.

| Tab | Name | Interactive Features & Displays |
|---|---|---|
| 1 | **⚡ Real-time Overview** | Net 24h cooperative cost (₹67,596.55), live P2P solar sharing chart, unit status list with mini sparkline trends, and communication efficiency summary. |
| 2 | **🔌 11 kV Feeder Flow** | **Interactive 24-hour Feeder SCADA Simulator:**<br>• **▶ Auto-Play 24h** with fast playback (~7s per 24h cycle) and a live speed selector (`⚡ 0.2s`, `▶ 0.3s`, `⏱ 0.5s` per hour step).<br>• **Slider & Step buttons (◀ -1h / +1h ▶):** Scrub to any hour (00:00 to 23:00).<br>• **Animated 5-Bus Feeder SVG:** Visualizes power direction and magnitude (Bus 0 PCC → Bus 1 Factory A → Bus 2 Factory B → Bus 3 Factory C+BESS → Bus 4 Factory D), bus voltages in p.u., battery SoC, and live ToU tariff rates.<br>• **Hourly Feeder Telemetry Table:** Complete 24h tabular log. |
| 3 | **🌞 Solar & Demand** | 24-hour solar generation, industrial load curves, net prosumer balance, and peak midday surplus analysis. |
| 4 | **⚖️ Market & Battery** | Side-by-side cost comparisons, battery state-of-charge trajectory, and grid import/export reduction. |
| 5 | **📡 Adaptive ADMM** | Event-triggered communication savings (368 vs 924 messages), primal & dual residual convergence curves, and per-agent transmission frequency. |
| 6 | **💰 Factory Settlement** | Per-factory financial breakdown in ₹ INR, cost savings per unit, 100% individual rationality verification, and Jain's Fairness Index (0.8920). |
| 7 | **📊 Experiments & Feeder Safety** | Multi-seed robustness (5 seeds), ρ sensitivity sweep, 4–16 factory scalability, and active 11 kV feeder congestion mitigation. |

---

## 7. Every Graph Explained

All graphs are saved in `results/graphs/`.

### 7.1 `solar_demand_profile.png`: input data (3 panels)
1. **Solar PV generation vs time.** Each factory's solar output is zero at night, rises after 06:00, peaks around noon and falls to zero by 18:30. Factory_D (500 kW) and Factory_A (450 kW) are the largest. The small dips come from the random cloud factor.
2. **Electricity demand vs time.**
   - Foundry (B): highest, steady load
   - Chemical plant (C): lunch-time dip
   - Warehouse (D): two small peaks
   - Assembly (A): day-shift hump
3. **Net surplus (+) / deficit (−).** Above zero means the factory has spare solar to sell. Below zero means it must buy. A and D are positive at midday, while B and C are negative almost all day. **This mismatch is why trading is useful.**

The single-panel versions are `solar_generation.png`, `industrial_demand.png` and `net_surplus_deficit.png`.

**What to say:** *"At midday, A and D have surplus while B and C are short of power. That is exactly when local trading saves money."*

### 7.2 `algorithm_comparison.png`: main comparison (3 panels)
1. **Total 24h cost bars.** Baseline ₹83,264.10 compared with Centralized ₹67,595.21, Standard ADMM ₹67,596.56 and Adaptive ADMM ₹67,596.55. The three optimized bars are almost the same height, which means **ADMM reaches the optimum**.
2. **PCC net grid import (+) / export (−).** Shows how much the microgrid buys from or sells to the utility each hour. The optimized lines sit below the baseline: less import and much less midday export, because the solar is used locally.
3. **Battery SoC trajectory.** The battery starts at 200 kWh, charges at night and at midday when power is cheap, discharges in the 17:00–21:00 peak (₹11.50) and ends at 200 kWh or more. The centralized and ADMM lines overlap, meaning **the same schedule was found**.

### 7.3 `admm_convergence.png`: Standard ADMM convergence (2 panels)
1. **Residuals vs iteration (log scale).**
   - **Primal residual:** how far supply and demand are from balancing.
   - **Dual residual:** how much the plans changed since the last round.

   Both fall steadily. ADMM stops at round 77, when both are below their tolerances. Final values: primal 0.0212, dual 0.0225.
2. **Total cost vs iteration.** The cost moves around in early rounds and then settles at about ₹67,596. This shows the negotiation converging.

### 7.4 `adaptive_event_triggered_comparison.png`: our contribution (3 panels)
1. **Cumulative messages.** The Standard ADMM line rises steeply to 924. The Adaptive line rises slowly and ends at 368, a **60.17% saving**.
2. **Per-agent triggering activity.** Shows how often each agent actually sent an update:

   | Agent | Sent | Skipped | Saving |
   |---|---|---|---|
   | Factory_A | 3 | 74 | 96.1% |
   | Factory_B | 1 | 76 | 98.7% |
   | Factory_C | 2 | 75 | 97.4% |
   | Factory_D | 24 | 53 | 68.8% |
   | Battery | 77 | 0 | 0% |
   | PCC/Grid | 77 | 0 | 0% |

   The factories' plans settle quickly, so they stop sending. The battery and grid agents keep adjusting every round, which is why they never skip.
3. **Residuals and threshold τ.** The trigger threshold τ shrinks geometrically. The residuals still fall to tolerance, which shows that skipping messages did **not** spoil convergence.

### 7.5 `grid_feasibility_profile.png`: 11 kV safety (2 panels)
1. **Bus voltages (p.u.) over 24 hours.** All lines stay inside the dashed 0.95–1.05 limits.
   - **Minimum 0.99122 p.u.** occurs at 06:00 at the end of the feeder. Load is heavy and there is no solar yet.
   - **Maximum 1.00507 p.u.** occurs at 12:00 at Bus 4. Factory_D's solar export pushes the voltage up slightly.
2. **Line and PCC loading (%).** All lines stay below 100%.
   - **Peak line loading is 82.96%** on the Factory_A→Factory_B section at 06:00.
   - Peak PCC loading is 36.57%.

**What to say:** *"The economic plan is also electrically safe: every hour passes both the voltage and the thermal checks."*

### 7.6 `participant_settlement_chart.png`: fairness (2 panels)
1. **Standalone bill vs cooperative bill for each factory.** Every cooperative bar is lower than the standalone bar. A negative bill means the factory earns more from selling solar than it pays.
2. **Net savings per factory**, with Jain's index in the title:
   - A: ₹2,818.88
   - B: ₹5,949.59
   - C: ₹1,965.23
   - D: ₹4,933.84

### 7.7 `research_experiments_summary.png`: robustness (2 panels)
1. **Multi-seed message counts.** Standard ADMM sends about 900–950 messages, Adaptive about 340–370, for every seed. The saving is 60–63% on every simulated day.
2. **ρ sensitivity.** Messages and rounds for each ρ (see the table in Section 5). The saving holds for all ρ values.

### 7.8 `scalability_and_congestion.png`: extensions (2 panels)
1. **Feeder congestion.** Red bars show the normal plan; green bars show the plan with the feeder limit added. At 680 kW and 640 kW ratings the red bars go above 100% (107.55% and 114.28%, overloaded). The green bars stay just under 100% (safe), for an extra cost of ₹126.05 and ₹315.02 per day.
2. **Scalability.** Message counts for 4, 8, 12 and 16 factories. The Adaptive bars are always about 60–65% lower than Standard ADMM.

---

## 8. Every Generated Value Explained

### 8.1 Main comparison: `results/tables/algorithm_comparison.csv`
| Method | Cost (₹/day) | Saving | Time (s) | Rounds | Messages | Grid import (kWh) | Grid export (kWh) | P2P traded (kWh) | Grid safe |
|---|---|---|---|---|---|---|---|---|---|
| Baseline | 83,264.10 | 0% | 0.001 | 1 | 0 | 12,379.62 | 4,176.25 | 0 | True |
| Centralized | 67,595.21 | 18.82% | ≈0.37 | 1 | 12 | 9,332.16 | 1,067.21 | 3,679.04 | True |
| Standard ADMM | 67,596.56 | 18.82% | ≈0.59 | 77 | 924 | 9,332.17 | 1,067.23 | 3,679.02 | True |
| Adaptive ADMM | 67,596.55 | 18.82% | ≈0.51 | 77 | 368 | 9,332.17 | 1,067.23 | 3,679.02 | True |

Computation times vary slightly from run to run.

| Column | Meaning | Conclusion |
|---|---|---|
| `total_trading_cost_inr` | Daily cost of grid energy + P2P fees + battery wear | Cooperation saves ₹15,668.88 per day (≈ ₹57 lakh per year for this 4-factory model) |
| `regularized_objective` | Cost plus the small mathematical regularization term (used only by the solver) | Not a real rupee amount |
| `cost_savings_vs_baseline_*` | Rupees and % saved compared with the baseline | 18.82% |
| `computation_time_sec` | Solver run time on this laptop | All methods finish in under 1 second |
| `iterations` | ADMM negotiation rounds (1 for one-shot methods) | 77 |
| `messages_exchanged` | Messages sent between agents and coordinator | Adaptive uses 60.17% fewer |
| `primal_residual_kw` | Leftover power imbalance at the end (lower is better) | About 0.02, which is tiny |
| `dual_residual` | How much plans were still changing at the end | About 0.02, so converged |
| `total_p2p_traded_kwh` | Energy traded locally between participants | About 3,679 kWh per day kept inside the microgrid |
| `total_grid_import_kwh` / `export` | Energy bought from / sold to the utility | Import down 24.6%; export down 74% |
| `grid_import_mae_vs_centralized_kw` | Average hourly difference between the ADMM and optimal grid schedules | About 0.29 kW, essentially identical |
| `battery_soc_mae_vs_centralized_kwh` | Average difference in battery SoC from the optimum | About 0.32 kWh, essentially identical |
| `grid_safe` | Passed the 11 kV voltage and thermal checks | True |

### 8.2 Grid check: `grid_feasibility_results.csv` (24 rows, one per hour)
| Column | Meaning |
|---|---|
| `v_bus0..v_bus4` | Voltage at each bus in per-unit (1.0 = nominal 11 kV) |
| `line_x_y_flow_kw` | Power on each line section (negative means flowing back toward the PCC because of solar export) |
| `max_line_loading_pct` | Highest line loading that hour, as % of its rating |
| `pcc_transformer_loading_pct` | PCC loading as % of 2000 kW |
| `estimated_network_loss_kw` | Approximate line losses (24h total = 58.75 kWh) |
| `voltage_safe` / `thermal_safe` / `grid_safe` | Pass/fail flags for the voltage and thermal checks |

### 8.3 Settlement: `participant_settlement.csv`
| Factory | P2P bought (kWh) | P2P sold (kWh) | Standalone bill | Cooperative bill | Saving | Benefit % | Rational? |
|---|---|---|---|---|---|---|---|
| A | 40.53 | 1,116.72 | ₹1,203.00 | −₹1,615.89 | ₹2,818.88 | 234.32% | True |
| B | 2,376.04 | 0.00 | ₹57,714.38 | ₹51,764.79 | ₹5,949.59 | 10.31% | True |
| C | 750.90 | 0.85 | ₹28,250.26 | ₹26,285.03 | ₹1,965.23 | 6.96% | True |
| D | 37.89 | 1,991.44 | −₹3,903.55 | −₹8,837.38 | ₹4,933.84 | 126.39% | True |

- **Negative bill:** the factory earns money overall from solar sales.
- **Individually rational = True:** that factory is better off joining the microgrid than staying alone. All 4 factories are.
- **Relative benefit %:** saving ÷ |standalone bill|. It looks very large for A and D because their standalone bills are close to zero.
- **Jain's fairness index = 0.892:**

  $$J = \frac{(\sum s_i)^2}{N\sum s_i^2}$$

  It ranges from 0.25 (one factory gets everything) to 1.0 (perfectly even). In our code, $s_i$ is each factory's saving divided by its share of P2P trading activity, so it measures fairness relative to how much each factory contributes.

### 8.4 Experiments: `multi_seed_experiments.csv` and `rho_sensitivity_experiments.csv`
See the tables in Sections 4 and 5. `cost_gap_pct` is the percentage difference between the Adaptive ADMM cost and the centralized optimum. Across 5 seeds the maximum gap is 0.0037%.

### 8.5 Congestion: `feeder_congestion_study.csv`
| Feeder rating | Normal plan peak load | Safe? | Constrained plan peak load | Safe? | Extra cost |
|---|---|---|---|---|---|
| 800 kW | 91.42% | Yes | 91.42% | Yes | ₹0.00 |
| 750 kW | 97.52% | Yes | 97.43% | Yes | −₹0.64 (solver tolerance noise) |
| 680 kW | 107.55% | **No** | 99.89% | Yes | +₹126.05 |
| 640 kW | 114.28% | **No** | 99.85% | Yes | +₹315.02 |

**Meaning:** If the feeder is weak, adding its limit to the optimization shifts battery charging away from the 06:00 peak. This removes the overload at a small extra cost (at most 0.47%).

### 8.6 Scalability: `scalability_study.csv`
| Factories | Agents | Cost saving | Std ADMM messages | Adaptive messages | Message saving |
|---|---|---|---|---|---|
| 4 | 6 | 19.59% | 924 | 358 | 61.26% |
| 8 | 10 | 17.91% | 1,480 | 588 | 60.27% |
| 12 | 14 | 17.47% | 1,876 | 742 | 60.45% |
| 16 | 18 | 16.04% | 2,268 | 802 | 64.64% |

**Meaning:** The communication saving holds as the microgrid grows. Larger systems were capped at 100 ADMM rounds, so their ADMM costs are a little further from the optimum (up to about 0.03%).

### 8.7 Other files
| File | Contents |
|---|---|
| `data/generated/energy_profiles.csv` | 96 rows of input data: solar, demand, surplus, deficit and prices for each factory and hour |
| `agent_results.csv` | Rule-based agent simulation, hour by hour |
| `centralized_results.csv` | Optimal hourly schedule |
| `admm_results.csv`, `adaptive_admm_results.csv` | ADMM hourly schedules |
| `admm_convergence_history.csv`, `adaptive_admm_history.csv` | Residuals, cost, threshold τ and messages for every round |

---

## 9. Important Notes Before the Demo

> [!IMPORTANT]
> **The dashboard overwrites the result files.** Clicking "Run Full Microgrid Simulation" with a different seed or battery size writes over the CSVs and graphs in `results/`. **Run `python main.py` again before the evaluation** so the files match the numbers in this guide.

> [!WARNING]
> **ADMM can show a slightly lower cost than centralized** (for example seed 46 with an 800 kWh battery: ₹65,734.03 vs ₹65,746.44). This does **not** mean ADMM beat the optimum. ADMM stops at a small tolerance, so a tiny power imbalance (the primal residual) remains, which makes the cost look a little lower. Always describe the centralized result as the true optimum and ADMM as "matching it within a few hundredths of a percent".

**Honest limitations to mention if asked:**
- The data is synthetic (no real factory meter data).
- The solar and demand profiles for the day are assumed to be known in advance.
- The grid check uses a simplified linear voltage model, not full AC power flow.
- The penalty ρ is fixed during a run (it does not adapt).
- This is a simulation; no real electricity or money changes hands.

---

## 10. Project Files Map

| File | Module | Role |
|---|---|---|
| `src/data_generator.py` | 1 | Synthetic solar, demand and prices |
| `src/agents.py` | 2 | Buyer, Seller and Battery agent classes |
| `src/centralized_optimizer.py` | 3 | Baseline and centralized CVXPY optimizer |
| `src/admm_optimizer.py` | 4 | Standard exchange ADMM |
| `src/evaluation.py` | 5 | Runs and compares all methods |
| `src/adaptive_admm_optimizer.py` | 6 | Adaptive event-triggered ADMM |
| `src/grid_validator.py` | 7 | 5-bus 11 kV safety check |
| `src/experiments_and_settlement.py` | 8, 9 | Settlement, fairness, multi-seed and ρ sweep |
| `app.py`, `main.py` | 10 | Dashboard and command-line pipeline |
| `src/scalability_and_congestion.py` | 11 | Feeder congestion and scalability |
| `tests/` | – | 34 automated tests |
| `results/tables/`, `results/graphs/` | – | All generated outputs |

