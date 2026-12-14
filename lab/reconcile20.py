"""Chapter 24 executable lab: Controller reconciliation tying the scenario risk book
to the reference general ledger across scope, valuation time, clean/dirty price, and
off-balance-sheet derivatives, plus first-unreconciled-transformation detector and RCSA audit.
"""
from fractions import Fraction as F


def reconcile_ledger_to_risk_book(
    gl_total_securities_k: int = 850_000,      # Total GL Investment Securities carrying value (dirty)
    exclude_htm_k: int = -240_000,             # Scope diff 1: Held-to-Maturity excluded from OCI monitor
    exclude_trading_k: int = -110_000,         # Scope diff 2: Trading (FVTPL) excluded from OCI monitor
    valuation_time_diff_k: int = -1_800,       # 16:00 risk snap vs 17:00 GL accounting close mark diff
    accrued_interest_k: int = -6_200,          # Dirty GL carrying -> Clean market value for OCI stress
    off_bs_forward_hedge_k: int = 12_000,      # Off-balance-sheet designated swap PV included in net risk book
    reported_risk_book_k: int = 504_000,       # Expected risk book basis after all valid bridge items
) -> dict:
    """Walk step-by-step from GL total to Scenario Risk Book, pinpointing first unreconciled step."""
    steps = [
        ("S0_GL_Total_Securities_Dirty", gl_total_securities_k),
        ("S1_Scope_Exclude_HTM", exclude_htm_k),
        ("S2_Scope_Exclude_Trading_FVTPL", exclude_trading_k),
        ("S3_Valuation_Time_1600_vs_1700", valuation_time_diff_k),
        ("S4_Strip_Accrued_Interest_Dirty_to_Clean", accrued_interest_k),
        ("S5_Add_Off_BS_Designated_Hedge_PV", off_bs_forward_hedge_k),
    ]
    running = 0
    bridge = []
    for name, delta in steps:
        running += delta
        bridge.append({"step": name, "delta_k": delta, "running_balance_k": running})

    residual_k = reported_risk_book_k - running
    return {
        "gl_opening_k": gl_total_securities_k,
        "reconciled_target_k": running,
        "reported_risk_book_k": reported_risk_book_k,
        "unreconciled_residual_k": residual_k,
        "is_reconciled": residual_k == 0,
        "bridge": bridge,
        "stress_is_accounting_journal": False,
    }


def first_unreconciled_step(expected_bridge: list[dict], observed_bridge: list[dict]) -> dict | None:
    """Identify the exact earliest transformation step where observed diverges from expected."""
    for e, o in zip(expected_bridge, observed_bridge):
        if e["delta_k"] != o["delta_k"] or e["running_balance_k"] != o["running_balance_k"]:
            return {
                "first_failing_step": e["step"],
                "expected_delta_k": e["delta_k"],
                "observed_delta_k": o["delta_k"],
                "step_error_k": o["delta_k"] - e["delta_k"],
            }
    return None


if __name__ == "__main__":
    clean = reconcile_ledger_to_risk_book()
    print("Clean bridge reconciled:", clean["is_reconciled"], "target:", clean["reconciled_target_k"])
    # Planted defect: forgot to strip accrued interest (-6,200 -> 0) so risk book reports 510,200
    broken = reconcile_ledger_to_risk_book(accrued_interest_k=0, reported_risk_book_k=510_200)
    print("First unreconciled step:", first_unreconciled_step(clean["bridge"], broken["bridge"]))
