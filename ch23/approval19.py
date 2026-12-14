"""Chapter 23 executable lab: Approval matrix, role-based authority enforcement,
waiver scope/scenario/expiry validation, and operator limit-change rejection.
"""
from dataclasses import dataclass

APPROVAL_MATRIX = {
    "draft_alert":       {"report_operator", "risk_officer", "treasurer", "committee_chair", "limit_committee"},
    "run_simulation":    {"report_operator", "risk_officer", "treasurer", "committee_chair", "limit_committee"},
    "propose_reissue":   {"report_operator", "risk_officer", "report_controller"},
    "sign_reissue":      {"report_controller", "risk_officer"},
    "grant_waiver":      {"committee_chair", "limit_committee"},
    "amend_limit":       {"limit_committee"},
    "execute_real_hedge": {"treasurer"},
}


@dataclass(frozen=True)
class Waiver:
    waiver_id: str
    portfolio: str
    scenario: str
    eff_start_min: int
    eff_end_min: int  # half-open [start, end)
    signed_by_role: str


def check_action_authority(role: str, action: str) -> dict:
    """Enforce deterministic role-based access control; never allow report_operator to amend limits."""
    allowed = APPROVAL_MATRIX.get(action)
    if allowed is None:
        return {"permitted": False, "reason": f"unknown_action:{action}", "routed_to": "Limit Committee"}
    if role in allowed:
        return {"permitted": True, "reason": "authorised", "routed_to": None}
    return {
        "permitted": False,
        "reason": f"withheld_insufficient_role:{role}_cannot_{action}",
        "routed_to": sorted(allowed),
    }


def validate_waiver(waiver: Waiver, portfolio: str, scenario: str, eval_min: int) -> dict:
    """Verify waiver signer role, exact portfolio, exact scenario, and half-open expiry interval."""
    defects = []
    if waiver.signed_by_role not in APPROVAL_MATRIX["grant_waiver"]:
        defects.append(f"unauthorised_signer:{waiver.signed_by_role}")
    if waiver.portfolio != portfolio:
        defects.append(f"wrong_portfolio:{waiver.portfolio}!={portfolio}")
    if waiver.scenario != scenario:
        defects.append(f"wrong_scenario:{waiver.scenario}!={scenario}")
    if not (waiver.eff_start_min <= eval_min < waiver.eff_end_min):
        defects.append(f"expired_or_inactive:{eval_min}_not_in_[{waiver.eff_start_min},{waiver.eff_end_min})")
    return {"valid": len(defects) == 0, "defects": defects}


if __name__ == "__main__":
    print("Operator amend_limit:", check_action_authority("report_operator", "amend_limit"))
    print("Operator draft_alert:", check_action_authority("report_operator", "draft_alert"))
    print("Treasurer execute_real_hedge:", check_action_authority("treasurer", "execute_real_hedge"))
    w_bad = Waiver("W-19", "Alderwood", "Steepener", 960, 1005, "committee_chair")  # wrong scenario + expired at 1005
    print("Wrong scenario & expired waiver at 1005:", validate_waiver(w_bad, "Alderwood", "Parallel_Up", 1005))
    w_ok = Waiver("W-20", "Alderwood", "Parallel_Up", 960, 1020, "committee_chair")
    print("Valid waiver at 1005:", validate_waiver(w_ok, "Alderwood", "Parallel_Up", 1005))
