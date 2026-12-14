"""Chapter 21 executable lab: Alert investigation, incremental vs stand-alone contribution
in the winning joint scenario, and alert merging across variants preserving every owner
and earliest governing deadline. Pure Python stdlib + SQLite.
"""
from fractions import Fraction as F
from pathlib import Path
import sqlite3

BASE = Path(__file__).resolve().parent

# Four lots across three joint scenarios (Parallel_Up, Steepener, Credit_Wide) in USD thousands (after-tax OCI loss, positive = loss)
DRILL_MATRIX = {
    "Parallel_Up": {"LOT-1": 2400, "LOT-2": 2100, "LOT-3": 1900, "LOT-4": 600},   # Total = 7,000 (Winning scenario!)
    "Steepener":   {"LOT-1": 3600, "LOT-2": -400, "LOT-3": 1200, "LOT-4": 800},   # Total = 5,200 (LOT-1 stand-alone max!)
    "Credit_Wide": {"LOT-1":  500, "LOT-2": 3200, "LOT-3": 1400, "LOT-4": 1100},  # Total = 6,200 (LOT-2 stand-alone max!)
}


def drill_down(matrix: dict = DRILL_MATRIX, limit_k: int = 6500) -> dict:
    """Identify winning joint scenario, additive lot contributions, marginal leave-one-out
    effects, and stand-alone maxima to expose ranking reversals.
    """
    totals = {s: sum(lots.values()) for s, lots in matrix.items()}
    win_loss = max(totals.values())
    winners = [s for s, v in totals.items() if v == win_loss]
    win_scen = winners[0]
    lots = sorted(next(iter(matrix.values())).keys())

    # Exact additive contribution inside winning scenario (sums exactly to win_loss!)
    win_contrib = {lot: matrix[win_scen][lot] for lot in lots}
    assert sum(win_contrib.values()) == win_loss

    # Leave-one-out incremental contribution to portfolio maximum: max_all - max_without_lot
    incremental = {}
    for lot in lots:
        without = {s: sum(v for k, v in row.items() if k != lot) for s, row in matrix.items()}
        incremental[lot] = win_loss - max(without.values())

    # Stand-alone worst loss per lot across all scenarios (the dangerous non-additive ranking!)
    standalone_max = {lot: max(matrix[s][lot] for s in matrix) for lot in lots}

    ranked_by_win = sorted(lots, key=lambda l: (-win_contrib[l], l))
    ranked_by_inc = sorted(lots, key=lambda l: (-incremental[l], l))
    ranked_by_standalone = sorted(lots, key=lambda l: (-standalone_max[l], l))

    return {
        "totals": totals,
        "winners": winners,
        "winning_scenario": win_scen,
        "winning_loss_k": win_loss,
        "overage_k": max(0, win_loss - limit_k),
        "breach": win_loss >= limit_k,
        "winning_contrib": win_contrib,
        "incremental_contrib": incremental,
        "standalone_max": standalone_max,
        "ranked_by_win": ranked_by_win,
        "ranked_by_inc": ranked_by_inc,
        "ranked_by_standalone": ranked_by_standalone,
    }


def merge_variant_alerts(alerts: list[dict]) -> dict:
    """Merge related variant breaches into one grouped investigative pack while preserving
    100% of underlying variants, all accountable owners, and the earliest governing deadline.
    """
    if not alerts:
        raise ValueError("Cannot merge empty alert list")
    breached = [a for a in alerts if a["breach"]]
    if not breached:
        raise ValueError("No breached variants to merge")
    owners = sorted({a["owner"] for a in breached})
    earliest_deadline = min(a["deadline_min"] for a in breached)
    governing_variants = [a["variant_id"] for a in breached if a["deadline_min"] == earliest_deadline]
    return {
        "group_id": "GRP-" + "-".join(sorted(a["variant_id"] for a in breached)),
        "variant_count": len(breached),
        "underlying_variants": [
            {
                "variant_id": a["variant_id"],
                "basis": a["basis"],
                "loss_k": a["loss_k"],
                "limit_k": a["limit_k"],
                "overage_k": a["loss_k"] - a["limit_k"],
                "owner": a["owner"],
                "deadline_min": a["deadline_min"],
                "scenario": a["scenario"],
            }
            for a in breached
        ],
        "preserved_owners": owners,
        "earliest_deadline_min": earliest_deadline,
        "governing_deadline_variants": governing_variants,
    }


SAMPLE_ALERTS = [
    {"variant_id": "V-PRETAX", "basis": "Pre-tax Gross OCI", "loss_k": 9333, "limit_k": 8500, "breach": True,
     "owner": "Treasury Risk Lead", "deadline_min": 1020, "scenario": "Parallel_Up"},      # 17:00 UTC
    {"variant_id": "V-AFTERTAX", "basis": "After-tax Accounting OCI", "loss_k": 7000, "limit_k": 6500, "breach": True,
     "owner": "Financial Controller", "deadline_min": 1010, "scenario": "Parallel_Up"},    # 16:50 UTC
    {"variant_id": "V-CET1", "basis": "CET1 Capital Impact (EUR Sub)", "loss_k": 7000, "limit_k": 6000, "breach": True,
     "owner": "Capital Reporting Lead", "deadline_min": 1000, "scenario": "Parallel_Up"},  # 16:40 UTC (tightest!)
]


if __name__ == "__main__":
    d = drill_down()
    print("Winning scenario:", d["winning_scenario"], "loss:", d["winning_loss_k"], "overage:", d["overage_k"])
    print("Winning contrib:", d["winning_contrib"], "sum:", sum(d["winning_contrib"].values()))
    print("Incremental LOO:", d["incremental_contrib"])
    print("Stand-alone max:", d["standalone_max"])
    print("Rankings -> win:", d["ranked_by_win"], "inc:", d["ranked_by_inc"], "standalone:", d["ranked_by_standalone"])
    m = merge_variant_alerts(SAMPLE_ALERTS)
    print("Merged alert:", m["group_id"], "owners:", m["preserved_owners"], "earliest deadline:", m["earliest_deadline_min"])
