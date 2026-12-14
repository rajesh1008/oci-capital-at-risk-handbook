# The OCI Capital at Risk and Limit Monitoring Handbook — Companion Code Repository

Official companion code, SQL schemas, synthetic fixtures, Jupyter notebooks, and automated verification tests for **The OCI Capital at Risk and Limit Monitoring Handbook** (*AI Practitioner Playbooks*, Book 02) by **Rajesh Ranjan Mahapatra**.

- **Author:** Rajesh Ranjan Mahapatra ([rajeshrmahapatra.com](https://rajeshrmahapatra.com) · [LinkedIn](https://linkedin.com/in/rajeshranjanmahapatra) · [Amazon Author Page](https://amazon.com/stores/author/B0HQPJXTBD))
- **Scope:** 30 chapters organized chapter-wise (`ch01/`–`ch30/`), unified runnable package (`lab/`), `capstone/`, and `exams/assessor_keys/`.
- **Verification:** **256 / 256 automated unit tests** + **18 / 18 executable Jupyter notebooks** using strictly Python standard library (zero external API keys, strictly synthetic teaching data).

## Quick Start

```bash
git clone https://github.com/rajesh1008/oci-capital-at-risk-handbook.git
cd oci-capital-at-risk-handbook
python3 run_all_tests.py
```

## Chapter-Wise Directory Index

| Chapter | Subject | Primary Modules |
|:--|:--|:--|
| Chapter 01 | [The Bond on Yesterday's Balance Sheet](ch01/) | `starter.py`, `desk.py`, `hand_oracle.py` |
| Chapter 02 | [Tax Recognition, Disposals, and Equity Reconciliation](ch02/) | `bridge.py`, `bridge.ipynb`, `test_bridge.py` |
| Chapter 03 | [Escalation Clocks, Review Queues, and Handover Authority](ch03/) | `handover.py`, `handover.ipynb`, `test_handover.py` |
| Chapter 04 | [Yield Curves, Non-Linear Repricing, and Convexity Error](ch04/) | `valuation.py`, `valuation.ipynb`, `test_valuation.py` |
| Chapter 05 | [Rounding Boundaries, Close Controls, and Relief Shifts](ch05/) | `close5.py`, `relief.py`, `controls.ipynb` |
| Chapter 06 | [Credit Allowance Allocation and Multi-Currency Translation](ch06/) | `south.py`, `south.ipynb`, `test_south.py` |
| Chapter 07 | [Reserve Bridges, Coupons Forgone, and Revision Continuity](ch07/) | `reserve.py`, `reserve.ipynb`, `test_reserve.py` |
| Chapter 08 | [Capital Ratios, DTA Thresholds, and Shared Tax Pools](ch08/) | `capital.py`, `capital.ipynb`, `test_capital.py` |
| Chapter 09 | [Loss-Absorption Capacity and Workbench Diagnostics](ch09/) | `workbench.py`, `workbench.ipynb`, `test_workbench.py` |
| Chapter 10 | [Risk-Factor Shocks, Pairwise Interactions, and Annex Governance](ch10/) | `factors.py`, `annex.py`, `factors.ipynb` |
| Chapter 11 | [Scenario Stress Construction and Hedge Reserve Caps](ch11/) | `scenario.py`, `scenario.ipynb`, `test_scenario.py` |
| Chapter 12 | [Minimax Disposal Ridge and Advanced Portfolio Optimization](ch12/) | `advanced_oracle.py`, `test_advanced_ridge.py`, `experiments.py` |
| Chapter 13 | [Solent Zero-Limit Invariance and Sovereign Hedging Limits](ch13/) | `inlet.py`, `inlet.ipynb`, `test_inlet.py` |
| Chapter 14 | [Joint Portfolio Repricing, Order Statistics, and Tail Quantiles](ch14/) | `joint.py`, `joint_trials.py`, `joint.ipynb` |
| Chapter 15 | [Gross-to-Net Ranking Reversals and Hedge-Drift Controls](ch15/) | `export_registry.py`, `check_b6.py`, `b6_catalogue.csv` |
| Chapter 16 | [Overlapping Book Perimeters, Effective Clocks, and Waiver Grants](ch16/) | `approved.sql`, `assign.sql`, `coverage.sql` |
| Chapter 17 | [Signed Multi-State Loss Matrices and Pairwise Verification](ch17/) | `newpair.csv`, `pairs_blank.csv`, `precedence_blank.csv` |
| Chapter 18 | [Bi-Temporal Episode State Machines and Hysteresis Recovery](ch18/) | `episodes14.py`, `episodes14.ipynb`, `episodes14.sql` |
| Chapter 19 | [Data-Quality Firewalls, Stale-Price Quarantine, and Override Clocks](ch19/) | `quality15.py`, `quality15.ipynb`, `quality15.sql` |
| Chapter 20 | [Immutable Restatements, V1/V2 Variance Bridges, and QSRAP Tie-Outs](ch20/) | `restate16.py`, `restate16.ipynb`, `restate16.sql` |
| Chapter 21 | [Attribution Drill-Down, Ranking Reversals, and Alert Merging](ch21/) | `investigate17.py`, `test_ch21_22.py` |
| Chapter 22 | [Action Simulation, Feasibility Frontiers, and Collateral Rebalancing](ch22/) | `simulate18.py`, `test_ch21_22.py` |
| Chapter 23 | [Approval Workflows, Waiver Controls, and Protected Dissent Escalation](ch23/) | `approval19.py`, `test_ch23_25.py` |
| Chapter 24 | [Controller Reconciliation Bridges and Cross-Schedule Consistency](ch24/) | `reconcile20.py`, `test_ch23_25.py` |
| Chapter 25 | [Constrained Agentic Risk Monitoring, Stage 6 Parity, and Chaos Resilience](ch25/) | `agent21.py`, `part5_agent.ipynb`, `test_ch23_25.py` |
| Chapter 26 | [Callable Bond Lattice Practicum and Quantitative Model Risk Management](ch26/) | `callable26.py`, `test_part6.py` |
| Chapter 27 | [Birch Regional Bank Community-Bank OCAR, Call Report, and FHLB Playbook](ch27/) | `capstone30.py`, `test_part6.py` |
| Chapter 28 | [Live Systemic Crisis Transcripts and Repo-First Survival Execution](ch28/) | `capstone30.py`, `simulate18.py`, `test_part6.py` |
| Chapter 29 | [Board Capital Strategy, CCAR SCB / EBA SREP, AT1 MDA, and SRT Optimization](ch29/) | `capstone30.py`, `test_part6.py` |
| Chapter 30 | [Three-Role Independent Capstone Defence and 30-60-90-Day Enterprise Rollout](ch30/) | `capstone30.py`, `part6_capstone.ipynb`, `test_part6.py` |

## License

Synthetic educational code and fixtures accompanying *The OCI Capital at Risk and Limit Monitoring Handbook*. © Rajesh Ranjan Mahapatra.
