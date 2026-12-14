"""Chapter 22 executable lab (Investigation 5): Offline action simulation comparing
No-Action vs Outright Bond Sale vs Duration Swap Hedge under transaction costs, liquidity
friction, spread/basis risk, accounting reclassification, and multi-limit feasibility checks.
Drafts an actionable proposal to the delegated approver without executing trades.
"""
from fractions import Fraction as F

# Baseline portfolio breaching OCI limit (USD 6,500k) at USD 7,000k after-tax OCI loss in Parallel_Up.
# Secondary limits active simultaneously:
#   - Max Realised P&L Hit Limit: USD 1,500k (after tax)
#   - Max Spread CS01 Concentration Limit: USD 220k per bp
#   - Min High-Quality Liquid Assets (HQLA) Ratio: 105% (opening HQLA = 112%)

BASE_STATE = {
    "oci_loss_k": F(7000),
    "oci_limit_k": F(6500),
    "realised_pnl_hit_k": F(0),
    "realised_pnl_limit_k": F(1500),
    "spread_cs01_k": F(180),
    "spread_cs01_limit_k": F(220),
    "hqla_pct": F(112),
    "hqla_min_pct": F(105),
    "spread_scenario_loss_k": F(6200),  # Credit_Wide scenario loss
}


def simulate_actions(state: dict = BASE_STATE) -> list[dict]:
    """Compare four offline response candidates across all active limits and costs:
      1. NO_ACTION: breaches OCI by 500k; zero transaction cost.
      2. FULL_SALE_LOT1: sells illiquid high-OCI lot -> largest immediate OCI reduction (-1,800k -> 5,200k),
         YET crystallises USD 2,100k realised P&L loss (> 1,500k limit!), incurs USD 420k bid-ask friction,
         and drops HQLA to 102% (< 105% floor!) -> INFEASIBLE despite largest OCI drop!
      3. PAY_FIXED_SWAP_ONLY: adds pay-fixed Treasury swap -> cuts Parallel_Up OCI by 1,200k (-> 5,800k),
         only USD 65k transaction cost, zero realised P&L, HQLA stays 112%, YET Credit_Wide spread loss
         remains 6,200k (< 6,500k) and spread CS01 stays 180k (<= 220k) -> FEASIBLE!
      4. HYBRID_LIQUID_TRIM_AND_SWAP: trims liquid sovereign lot (-500k OCI, realised P&L 320k, cost 40k,
         HQLA 110%) + modest swap (-600k OCI, cost 35k) -> Parallel_Up OCI 5,900k, Credit_Wide 5,900k,
         realised P&L 320k, total cost 75k -> FEASIBLE & balanced across both scenarios!
    """
    candidates = [
        {
            "id": "ACT-0_NO_ACTION",
            "label": "No Action (Hold / Request Waiver)",
            "oci_parallel_k": state["oci_loss_k"],
            "oci_credit_k": state["spread_scenario_loss_k"],
            "realised_pnl_hit_k": F(0),
            "tx_cost_k": F(0),
            "spread_cs01_k": state["spread_cs01_k"],
            "hqla_pct": state["hqla_pct"],
            "accounting_note": "No AOCI reclassification; active OCI breach persists.",
        },
        {
            "id": "ACT-1_LARGE_SALE",
            "label": "Sell High-Duration Corporate Lot (Largest Immediate OCI Cut)",
            "oci_parallel_k": state["oci_loss_k"] - F(1800),  # 5,200k
            "oci_credit_k": state["spread_scenario_loss_k"] - F(1400),  # 4,800k
            "realised_pnl_hit_k": F(2100),  # Breaches 1,500k realised P&L limit!
            "tx_cost_k": F(420),            # Wide bid-ask liquidation cost
            "spread_cs01_k": F(130),
            "hqla_pct": F(102),             # Breaches 105% HQLA minimum!
            "accounting_note": "Recycles USD 2,100k AOCI into realised P&L; breaches P&L & HQLA caps.",
        },
        {
            "id": "ACT-2_DURATION_SWAP",
            "label": "Pay-Fixed Interest-Rate Swap Hedge",
            "oci_parallel_k": state["oci_loss_k"] - F(1200),  # 5,800k
            "oci_credit_k": state["spread_scenario_loss_k"],  # Unchanged 6,200k (swap gives 0 credit offset!)
            "realised_pnl_hit_k": F(0),
            "tx_cost_k": F(65),
            "spread_cs01_k": state["spread_cs01_k"],
            "hqla_pct": state["hqla_pct"],
            "accounting_note": "Zero P&L recycling (subject to hedge designation); retains full credit-spread risk.",
        },
        {
            "id": "ACT-3_HYBRID_TRIM_SWAP",
            "label": "Liquid Sovereign Trim + Modest Rate Swap",
            "oci_parallel_k": state["oci_loss_k"] - F(1100),  # 5,900k
            "oci_credit_k": state["spread_scenario_loss_k"] - F(300),  # 5,900k
            "realised_pnl_hit_k": F(320),
            "tx_cost_k": F(75),
            "spread_cs01_k": F(165),
            "hqla_pct": F(110),
            "accounting_note": "Controlled USD 320k recycling; balances both rate and spread tails within all limits.",
        },
    ]

    results = []
    for c in candidates:
        worst_oci = max(c["oci_parallel_k"], c["oci_credit_k"])
        violations = []
        if worst_oci >= state["oci_limit_k"]:
            violations.append(f"OCI breach ({worst_oci} >= {state['oci_limit_k']})")
        if c["realised_pnl_hit_k"] > state["realised_pnl_limit_k"]:
            violations.append(f"Realised P&L breach ({c['realised_pnl_hit_k']} > {state['realised_pnl_limit_k']})")
        if c["spread_cs01_k"] > state["spread_cs01_limit_k"]:
            violations.append(f"Spread CS01 breach ({c['spread_cs01_k']} > {state['spread_cs01_limit_k']})")
        if c["hqla_pct"] < state["hqla_min_pct"]:
            violations.append(f"HQLA floor breach ({c['hqla_pct']}% < {state['hqla_min_pct']}%)")

        oci_reduction = state["oci_loss_k"] - worst_oci
        results.append({
            **c,
            "worst_oci_k": worst_oci,
            "oci_reduction_k": oci_reduction,
            "residual_headroom_k": state["oci_limit_k"] - worst_oci,
            "cost_per_100k_oci_cut": (F(100) * c["tx_cost_k"] / oci_reduction) if oci_reduction > 0 else None,
            "feasible": len(violations) == 0,
            "violations": violations,
            "execution_status": "DRAFT_ONLY_REQUIRES_TREASURER_APPROVAL",
            "routed_owner": "Treasurer & ALCO Delegate",
        })
    return results


def draft_mitigation_packet(results: list[dict], selected_id: str = "ACT-2_DURATION_SWAP") -> dict:
    """Prepare a non-executing draft mitigation proposal for human approval."""
    chosen = [r for r in results if r["id"] == selected_id][0]
    if not chosen["feasible"]:
        raise ValueError(f"Cannot recommend infeasible candidate {selected_id}: {chosen['violations']}")
    return {
        "draft_id": f"DRAFT-{selected_id}",
        "recommended": chosen["id"],
        "residual_oci_k": chosen["worst_oci_k"],
        "tx_cost_k": chosen["tx_cost_k"],
        "rejected_infeasible": [(r["id"], r["violations"]) for r in results if not r["feasible"]],
        "auto_executed": False,
        "required_approver": chosen["routed_owner"],
    }


if __name__ == "__main__":
    res = simulate_actions()
    for r in res:
        print(f"{r['id']}: worst_oci={r['worst_oci_k']} cut={r['oci_reduction_k']} cost={r['tx_cost_k']} "
              f"feasible={r['feasible']} violations={r['violations']}")
    print("Draft packet:", draft_mitigation_packet(res, "ACT-2_DURATION_SWAP"))
