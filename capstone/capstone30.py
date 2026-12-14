"""Chapters 27-30 executable lab:
- Ch 27: Birch Regional two-file / two-role single-file close with SHA-256 four-eyes verification.
- Ch 28: Stress-day triage prioritising simultaneous spread shock, stale FX, and expiring exception
         without dropping unpriced positions.
- Ch 29: Capital committee defence comparing US Reg Q Opt-Out vs Full CET1 Inclusion + RWA shift
         using exact bp formula 10,000 * [(C + dC)/(R + dR) - C/R].
- Ch 30: Capstone all-variants registry with implemented, inapplicable, owner_confirmation_needed,
         examiner's new entity with no approved limit, idempotent replay (0 duplicates), and
         dated capital-mapping gate.
"""
from fractions import Fraction as F
import hashlib
import json


# ---------------------------------------------------------------------------
# Chapter 27: Birch Regional controlled two-file, two-role EOD close
# ---------------------------------------------------------------------------

def birch_two_role_close(
    holdings: list[tuple[str, int]],       # (lot_id, par_gbp_k)
    eod_prices: dict[str, tuple[int, int]], # lot_id -> (open_bp_price, stressed_bp_price) in hundredths of %
    tax_rate: F = F(1, 5),                 # 20% confirmed Birch rate
    limit_gbp_k: int = 4800,
    preparer: str = "A. Singh (Treasury Analyst)",
    reviewer: str = "R. Brooks (Regional Treasurer)",
) -> dict:
    if preparer == reviewer:
        raise PermissionError("Four-eyes violation: preparer and independent reviewer must be distinct people")
    assessed_loss = F(0)
    unpriced = []
    for lot_id, par_k in holdings:
        if lot_id not in eod_prices:
            unpriced.append((lot_id, par_k))
            continue
        p_open, p_stress = eod_prices[lot_id]
        gross_loss = F(par_k * (p_open - p_stress), 10000)
        assessed_loss += max(F(0), gross_loss) * (F(1) - tax_rate)

    payload = {"holdings": holdings, "eod_prices": sorted(eod_prices.items()), "assessed_loss": str(assessed_loss)}
    digest = hashlib.sha256(json.dumps(payload, sort_keys=True).encode()).hexdigest()
    state = "UNASSESSED_HOLD" if unpriced else ("BREACH_COMPLETE" if assessed_loss >= limit_gbp_k else "PRIOR_CLOSE_GREEN")
    return {
        "basis": "PRIOR_CLOSE_EOD_ONLY_NO_INTRADAY",
        "preparer": preparer,
        "independent_reviewer": reviewer,
        "four_eyes_verified": True,
        "assessed_loss_gbp_k": assessed_loss,
        "unpriced_lots": unpriced,
        "state": state,
        "file_sha256": digest,
    }


# ---------------------------------------------------------------------------
# Chapter 28: Stress-day triage without dropping unpriced positions
# ---------------------------------------------------------------------------

def stress_day_triage(incidents: list[dict], cutoff_min: int = 1020) -> list[dict]:
    """Deterministically rank simultaneous stress-day alerts by:
      1. Minutes to deadline / expiry (smallest slack first),
      2. Active confirmed breach or unpriced exposure materiality (never drop unpriced!),
      3. Severity / dollar exposure descending.
    """
    ranked = []
    for inc in incidents:
        slack = inc["deadline_min"] - cutoff_min + 20  # relative to 16:40 current clock (1000)
        priority_tuple = (
            inc["deadline_min"],
            0 if inc["kind"] in ("confirmed_breach", "expiring_exception") else 1,
            -inc["materiality_k"],
            inc["id"],
        )
        ranked.append({
            **inc,
            "priority_key": priority_tuple,
            "provisional_reportable": inc["kind"] != "unpriced_hold",
            "retained_in_pack": True,  # Hard invariant: unpriced positions NEVER dropped!
        })
    ranked.sort(key=lambda x: x["priority_key"])
    for rank, item in enumerate(ranked, 1):
        item["triage_rank"] = rank
    return ranked


# ---------------------------------------------------------------------------
# Chapter 29: Capital committee exact CET1 ratio comparison (two treatments)
# ---------------------------------------------------------------------------

def committee_capital_comparison(
    after_tax_oci_loss_m: F = F(12),
    cet1_open_m: F = F(1200),
    rwa_open_m: F = F(10000),
    rwa_delta_m: F = F(200),  # Simultaneous credit/spread RWA expansion!
) -> dict:
    """Compare Policy A (Eligible Opt-Out: dC=0, RWA still expands!) vs Policy B (Full CET1 Inclusion: dC=-12, dR=+200)
    and separate exact ratio bp change from numerator-only approximation.
    """
    r0 = cet1_open_m / rwa_open_m  # 12.00%

    def exact_bp(dc: F, dr: F) -> F:
        return F(10000) * ((cet1_open_m + dc) / (rwa_open_m + dr) - r0)

    # Policy A: Opt-Out -> after-tax OCI (-12m) filtered out of CET1 (dC = 0), YET RWA shift (+200m) STILL hits ratio!
    pol_a_bp = exact_bp(F(0), rwa_delta_m)
    pol_a_num_only_bp = exact_bp(F(0), F(0))

    # Policy B: Full CET1 Inclusion -> dC = -12m AND dR = +200m
    pol_b_exact_bp = exact_bp(-after_tax_oci_loss_m, rwa_delta_m)
    pol_b_num_only_bp = exact_bp(-after_tax_oci_loss_m, F(0))
    pol_b_denom_effect_bp = pol_b_exact_bp - pol_b_num_only_bp

    return {
        "after_tax_oci_loss_m": float(after_tax_oci_loss_m),
        "opening_cet1_pct": float(r0 * 100),
        "policy_a_opt_out": {
            "capital_dollars_delta_m": 0.0,
            "numerator_only_bp": round(float(pol_a_num_only_bp), 2),
            "exact_with_rwa_bp": round(float(pol_a_bp), 2),
        },
        "policy_b_full_inclusion": {
            "capital_dollars_delta_m": float(-after_tax_oci_loss_m),
            "numerator_only_bp": round(float(pol_b_num_only_bp), 2),
            "exact_with_rwa_bp": round(float(pol_b_exact_bp), 2),
            "denominator_extra_drag_bp": round(float(pol_b_denom_effect_bp), 2),
        },
        "specialist_opinion_required": [
            "Confirm current legal election & Category III/IV eligibility for Opt-Out",
            "Confirm tax-controller DTA recoverability & prudential 250% RWA threshold",
        ],
    }


# ---------------------------------------------------------------------------
# Chapter 30: Capstone Variant Family Registry & Replay Engine
# ---------------------------------------------------------------------------

def run_capstone_registry(extra_variants: list[dict] | None = None) -> dict:
    """Deliver daily all-variants coverage matrix with implemented, inapplicable,
    owner_confirmation_needed, unpriced book, threshold conflict, examiner's new entity
    with no approved limit, idempotent replay (0 duplicates), and dated capital-mapping gate.
    """
    variants = [
        {"id": "CAP-ALDER-AFT", "entity": "Alder Domestic", "state": "implemented", "par_k": 400_000,
         "loss_k": 5400, "limit_k": 5000, "priced": True, "conflict": False,
         "capital_mapping_dated": True, "rwa_k": 10_000_000},
        {"id": "CAP-EU-CET1", "entity": "Soundings EU Sub", "state": "implemented", "par_k": 125_000,
         "loss_k": None, "limit_k": 4000, "priced": False, "conflict": False,
         "capital_mapping_dated": True, "rwa_k": 2_500_000},  # One unpriced book!
        {"id": "CAP-SOUND-CONF", "entity": "Soundings Overlap", "state": "implemented", "par_k": 90_000,
         "loss_k": 2600, "limit_k": 2500, "priced": True, "conflict": True,  # One threshold conflict!
         "capital_mapping_dated": False, "rwa_k": None},
        {"id": "CAP-BIRCH-INTRADAY", "entity": "Birch Regional", "state": "inapplicable", "par_k": 0,
         "loss_k": None, "limit_k": None, "priced": False, "conflict": False,
         "reason": "Regional entity has no intraday feed; monitored on EOD variant only."},
        {"id": "CAP-NEW-FX-OPT", "entity": "Alder Structured", "state": "owner_confirmation_needed", "par_k": 60_000,
         "loss_k": None, "limit_k": None, "priced": False, "conflict": False,
         "reason": "Awaiting Tax & Accounting eligibility sign-off."},
    ]
    if extra_variants:
        variants.extend(extra_variants)

    alerts_store = set()
    dispositions = []

    def process_once():
        new_alerts = 0
        out = []
        for v in variants:
            if v["state"] != "implemented":
                disp = v["state"].upper()
                cap_claim_allowed = False
            elif v["limit_k"] is None:
                disp = "EXCEPTION_NO_APPROVED_LIMIT"
                cap_claim_allowed = False
            elif not v["priced"] or v["loss_k"] is None:
                disp = "UNASSESSED_UNPRICED_BOOK"
                cap_claim_allowed = False
            elif v["conflict"]:
                disp = "HOLD_THRESHOLD_CONFLICT"
                cap_claim_allowed = False
            else:
                disp = "BREACH" if v["loss_k"] >= v["limit_k"] else "QUIET"
                cap_claim_allowed = bool(v.get("capital_mapping_dated") and v.get("rwa_k"))

            if disp in ("BREACH", "EXCEPTION_NO_APPROVED_LIMIT", "HOLD_THRESHOLD_CONFLICT"):
                key = f"{v['id']}:{disp}"
                if key not in alerts_store:
                    alerts_store.add(key)
                    new_alerts += 1

            out.append({
                "id": v["id"],
                "entity": v["entity"],
                "registry_state": v["state"],
                "par_k": v["par_k"],
                "disposition": disp,
                "capital_claim_allowed": cap_claim_allowed,
            })
        return out, new_alerts

    first_run, first_alerts = process_once()
    second_run, replay_duplicates = process_once()
    assert replay_duplicates == 0  # Hard capstone acceptance rule: zero duplicate alerts on replay!

    total_par = sum(v["par_k"] for v in variants)
    assessed_par = sum(v["par_k"] for v in first_run if v["disposition"] in ("BREACH", "QUIET"))
    return {
        "total_variants": len(first_run),
        "total_par_k": total_par,
        "assessed_par_k": assessed_par,
        "unassessed_par_k": total_par - assessed_par,
        "first_run_alerts": first_alerts,
        "replay_duplicate_alerts": replay_duplicates,
        "rows": first_run,
    }


if __name__ == "__main__":
    print("=== Ch 27 Birch Two-Role Close ===")
    print(birch_two_role_close([("B-1", 100_000), ("B-2", 80_000)], {"B-1": (10000, 9750), "B-2": (10000, 9800)}))
    print("\n=== Ch 28 Stress-Day Triage ===")
    incs = [
        {"id": "INC-EXP", "kind": "expiring_exception", "deadline_min": 1015, "materiality_k": 340},
        {"id": "INC-SPREAD", "kind": "confirmed_breach", "deadline_min": 1020, "materiality_k": 5400},
        {"id": "INC-FX-STALE", "kind": "unpriced_hold", "deadline_min": 1020, "materiality_k": 125000},
    ]
    for row in stress_day_triage(incs):
        print(row["triage_rank"], row["id"], row["kind"], "retained:", row["retained_in_pack"])
    print("\n=== Ch 29 Committee Capital Comparison ===")
    print(committee_capital_comparison())
    print("\n=== Ch 30 Capstone + Examiner New Entity Without Limit ===")
    examiner_entity = [{"id": "CAP-SOLENT-NEW", "entity": "Solent Subsidiary", "state": "implemented",
                        "par_k": 75_000, "loss_k": 1800, "limit_k": None, "priced": True, "conflict": False}]
    cap = run_capstone_registry(examiner_entity)
    print("Variants:", cap["total_variants"], "Assessed par:", cap["assessed_par_k"], "Unassessed par:", cap["unassessed_par_k"],
          "First alerts:", cap["first_run_alerts"], "Replay dups:", cap["replay_duplicate_alerts"])
    for r in cap["rows"]:
        print(" ", r)
