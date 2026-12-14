"""Chapter 19 executable lab: Data quality holds, Investigation 4 (previously green report
aging past cutoff), four-way failure classification, unassessed population reconciliation,
and Tamar Savings holiday-vs-stale blind transfer. Pure stdlib + SQLite.
"""
from fractions import Fraction as F
from pathlib import Path
import sqlite3

BASE = Path(__file__).resolve().parent

# Minutes measured from 12:00 UTC on 10 December 2026:
# 15:25 = 205, 15:55 = 235, 16:00 = 240. Freshness window = 30 minutes inclusive (cut - quote_min <= 30).

HARBOUR_SEED = """
INSERT INTO expected_lot VALUES
  ('HR-1', 'GovCore',  120000, 118500, 0, 'L1_liquid'),
  ('HR-2', 'MuniLong',  80000,  78000, 0, 'L3_illiquid'),
  ('HR-3', 'Covered',  100000,  99000, 0, 'L1_liquid'),
  ('HR-4', 'CorpHdg',   90000,  88500, 1, 'L2_observable'),
  ('HR-5', 'GovShort', 110000, 108000, 0, 'L1_liquid');

INSERT INTO quote_feed VALUES
  ('HR-1', 205, 3200,   4, 1),   -- 15:25 quote: fresh at 15:55 (age 30m), STALE at 16:00 (age 35m)!
  ('HR-2', 238, 1800, 185, 0),   -- Illiquid L3 without Valuation Control Committee sign-off
  ('HR-3', 239, 4000,   6, 1),   -- Fresh price, but tax assumption missing below
  ('HR-4', 239, 3600,  12, 1),   -- Fresh bond price, but hedge link broken below
  ('HR-5', 239, 4400,   3, 1);   -- Clean assessed lot: 4,400 gross -> 3,300 after-tax (25%)

INSERT INTO tax_register VALUES
  ('HR-1', 'confirmed', 2500),
  ('HR-2', 'confirmed', 2500),
  ('HR-3', 'missing',   NULL),
  ('HR-4', 'confirmed', 2500),
  ('HR-5', 'confirmed', 2500);

INSERT INTO hedge_link VALUES
  ('HR-4', 'SW-4', 'broken_missing_swap', NULL);
"""

# Investigation 4: All-clean green baseline at 15:55 (cut=235) where every lot is liquid, taxed, hedged, and fresh.
INV4_GREEN_SEED = """
INSERT INTO expected_lot VALUES
  ('HR-1', 'GovCore',  120000, 118500, 0, 'L1_liquid'),
  ('HR-2', 'MuniLong',  80000,  78000, 0, 'L1_liquid'),
  ('HR-3', 'Covered',  100000,  99000, 0, 'L1_liquid'),
  ('HR-4', 'CorpHdg',   90000,  88500, 1, 'L1_liquid'),
  ('HR-5', 'GovShort', 110000, 108000, 0, 'L1_liquid');

INSERT INTO quote_feed VALUES
  ('HR-1', 205, 3200, 4, 1),   -- 15:25 quote: age 30m at 15:55 (fresh), age 35m at 16:00 (STALE)
  ('HR-2', 232, 1600, 8, 1),   -- 15:52 quote
  ('HR-3', 234, 2400, 6, 1),   -- 15:54 quote
  ('HR-4', 233, 2800, 9, 1),   -- 15:53 quote, hedge offsets 1,600 -> net pre-tax 1,200
  ('HR-5', 234, 4000, 3, 1);   -- 15:54 quote

INSERT INTO tax_register VALUES
  ('HR-1', 'confirmed', 2500),
  ('HR-2', 'confirmed', 2500),
  ('HR-3', 'confirmed', 2500),
  ('HR-4', 'confirmed', 2500),
  ('HR-5', 'confirmed', 2500);

INSERT INTO hedge_link VALUES
  ('HR-4', 'SW-4', 'active_priced', 1600);
"""


def fetch_lots(seed_sql: str, extra_sql: str = "") -> list[dict]:
    ddl, q = (BASE / "quality15.sql").read_text().split("-- query")
    db = sqlite3.connect(":memory:")
    try:
        db.row_factory = sqlite3.Row
        db.execute("PRAGMA foreign_keys=ON")
        db.executescript(ddl + seed_sql + extra_sql)
        return [dict(r) for r in db.execute(q)]
    finally:
        db.close()


def classify_lot(row: dict, cut_min: int, max_age_min: int = 30, max_bid_ask_bp: int = 150) -> dict:
    """Classify a single lot into assessed or one or more distinct data-quality hold categories.

    Categories kept strictly separate:
      - 'stale_quote' (missing quote or age > max_age_min or future timestamp > cut_min)
      - 'illiquid_instrument' (L3_illiquid or bid_ask_bp > max_bid_ask_bp without VCC approval)
      - 'missing_tax' (tax_status == 'missing' or tax_rate_bp is None)
      - 'broken_hedge' (requires_hedge == 1 and link_status != 'active_priced' or hedge_offset_k is None)
    """
    holds = []
    owners = []

    # 1. Quote freshness / presence
    qmin = row["quote_min"]
    if qmin is None or row["gross_loss_k"] is None:
        holds.append("stale_quote")
        owners.append("Market Data Steward")
        age_min = None
    else:
        age_min = cut_min - qmin
        if age_min < 0 or age_min > max_age_min:
            holds.append("stale_quote")
            owners.append("Market Data Steward")

    # 2. Liquidity / valuation control
    if row["liquidity_tier"] == "L3_illiquid" or (
        row["bid_ask_bp"] is not None and row["bid_ask_bp"] > max_bid_ask_bp and not row["vcc_approved"]
    ):
        if not row["vcc_approved"]:
            holds.append("illiquid_instrument")
            owners.append("Valuation Control")

    # 3. Tax recognition
    if row["tax_status"] == "missing" or row["tax_rate_bp"] is None:
        holds.append("missing_tax")
        owners.append("Tax Controller")

    # 4. Hedge link integrity
    if row["requires_hedge"] == 1:
        if row["link_status"] != "active_priced" or row["hedge_offset_k"] is None:
            holds.append("broken_hedge")
            owners.append("Hedge Accountant")

    if holds:
        return {
            "lot_id": row["lot_id"],
            "par_k": row["par_usd_k"],
            "carrying_k": row["carrying_usd_k"],
            "status": "unassessed",
            "holds": holds,
            "primary_hold": holds[0],
            "owners": owners,
            "age_min": age_min,
            "net_after_tax_k": None,
            "gross_known_k": row["gross_loss_k"] if "stale_quote" not in holds and "illiquid_instrument" not in holds else None,
        }

    # All four gates passed -> deterministic exact rational after-tax net loss
    pretax_net = F(row["gross_loss_k"]) - (F(row["hedge_offset_k"]) if row["requires_hedge"] == 1 else F(0))
    tax_frac = F(row["tax_rate_bp"], 10000)
    # Apply tax relief only to positive net loss; tax charge symmetrically if negative (here all positive losses)
    after_tax = pretax_net * (F(1) - tax_frac)
    return {
        "lot_id": row["lot_id"],
        "par_k": row["par_usd_k"],
        "carrying_k": row["carrying_usd_k"],
        "status": "assessed",
        "holds": [],
        "primary_hold": None,
        "owners": [],
        "age_min": age_min,
        "net_after_tax_k": after_tax,
        "gross_known_k": row["gross_loss_k"],
    }


def evaluate_panel(seed_sql: str, cut_min: int, limit_k: int = 12000, max_age_min: int = 30, extra_sql: str = "") -> dict:
    """Evaluate portfolio feed quality panel, separating assessed, stale, unassessed, and breach states."""
    rows = fetch_lots(seed_sql, extra_sql=extra_sql)
    lots = [classify_lot(r, cut_min=cut_min, max_age_min=max_age_min) for r in rows]

    total_par = sum(x["par_k"] for x in lots)
    total_carrying = sum(x["carrying_k"] for x in lots)
    assessed = [x for x in lots if x["status"] == "assessed"]
    unassessed = [x for x in lots if x["status"] == "unassessed"]

    assessed_par = sum(x["par_k"] for x in assessed)
    unassessed_par = sum(x["par_k"] for x in unassessed)
    assessed_carrying = sum(x["carrying_k"] for x in assessed)
    unassessed_carrying = sum(x["carrying_k"] for x in unassessed)
    assert assessed_par + unassessed_par == total_par
    assert assessed_carrying + unassessed_carrying == total_carrying

    assessed_loss = sum((x["net_after_tax_k"] for x in assessed), F(0))
    has_stale = any("stale_quote" in x["holds"] for x in unassessed)
    breach_on_assessed = assessed_loss >= limit_k

    # Distinct top-level portfolio state (never reports GREEN when any lot is unassessed or stale!)
    if breach_on_assessed and unassessed:
        portfolio_state = "BREACH_WITH_UNASSESSED_HOLDS"
    elif breach_on_assessed:
        portfolio_state = "BREACH_COMPLETE"
    elif unassessed and has_stale:
        portfolio_state = "STALE_UNASSESSED"
    elif unassessed:
        portfolio_state = "UNASSESSED_HOLD"
    else:
        portfolio_state = "GREEN_COMPLETE"

    by_category = {}
    for cat in ("stale_quote", "illiquid_instrument", "missing_tax", "broken_hedge"):
        matched = [x for x in unassessed if cat in x["holds"]]
        by_category[cat] = {
            "count": len(matched),
            "par_k": sum(x["par_k"] for x in matched),
            "carrying_k": sum(x["carrying_k"] for x in matched),
            "lots": [x["lot_id"] for x in matched],
        }

    return {
        "cut_min": cut_min,
        "portfolio_state": portfolio_state,
        "assessed_loss_k": assessed_loss,
        "limit_k": limit_k,
        "utilisation_assessed_pct": F(100) * assessed_loss / F(limit_k) if limit_k > 0 else None,
        "total_par_k": total_par,
        "assessed_par_k": assessed_par,
        "unassessed_par_k": unassessed_par,
        "par_coverage_pct": F(100) * F(assessed_par, total_par),
        "total_carrying_k": total_carrying,
        "assessed_carrying_k": assessed_carrying,
        "unassessed_carrying_k": unassessed_carrying,
        "by_category": by_category,
        "lots": lots,
    }


def tamar_holiday_check(quote_day: int, report_day: int, market_holidays: set[int], max_business_day_age: int = 0) -> dict:
    """Blind transfer (19.9): Tamar Savings distinguishes official market holiday carry from stale feed."""
    if quote_day > report_day:
        return {"status": "invalid_future_quote", "business_days_old": None}
    business_days_elapsed = sum(1 for d in range(quote_day + 1, report_day + 1) if d not in market_holidays)
    is_holiday_carry = (report_day in market_holidays) and (business_days_elapsed == 0)
    if business_days_elapsed <= max_business_day_age:
        return {
            "status": "holiday_carry_valid" if is_holiday_carry else "fresh_eod",
            "business_days_old": business_days_elapsed,
        }
    return {
        "status": "stale_eod_hold",
        "business_days_old": business_days_elapsed,
    }


if __name__ == "__main__":
    print("=== Harbour Reach Four-Class Panel (cut 16:00 = 240) ===")
    p_full = evaluate_panel(HARBOUR_SEED, cut_min=240)
    print("State:", p_full["portfolio_state"], "Assessed loss:", float(p_full["assessed_loss_k"]),
          "Assessed par:", p_full["assessed_par_k"], "Unassessed par:", p_full["unassessed_par_k"],
          "Coverage %:", float(p_full["par_coverage_pct"]))
    print("By category:", p_full["by_category"])

    print("\n=== Investigation 4: Previously Green Aging Past Cutoff ===")
    g1555 = evaluate_panel(INV4_GREEN_SEED, cut_min=235)
    g1600 = evaluate_panel(INV4_GREEN_SEED, cut_min=240)
    # Variant where HR-5 jumps to 16,500 gross (12,375 after tax) while HR-1 is stale at 16:00
    g1600_breach = evaluate_panel(INV4_GREEN_SEED, cut_min=240, extra_sql="UPDATE quote_feed SET gross_loss_k=16500 WHERE lot_id='HR-5';")
    print("15:55 cut:", g1555["portfolio_state"], "loss:", float(g1555["assessed_loss_k"]), "util%:", float(g1555["utilisation_assessed_pct"]), "cov%:", float(g1555["par_coverage_pct"]))
    print("16:00 cut:", g1600["portfolio_state"], "assessed loss:", float(g1600["assessed_loss_k"]), "unassessed par:", g1600["unassessed_par_k"], "cov%:", float(g1600["par_coverage_pct"]))
    print("16:00 stale+breach:", g1600_breach["portfolio_state"], "assessed loss:", float(g1600_breach["assessed_loss_k"]), "unassessed par:", g1600_breach["unassessed_par_k"])

    print("\n=== Tamar Savings Holiday vs Stale Transfer ===")
    holidays = {26}  # e.g., Day 26 US Thanksgiving holiday
    print("Day 25 quote on Day 26 holiday:", tamar_holiday_check(25, 26, holidays))
    print("Day 25 quote on Day 27 open day:", tamar_holiday_check(25, 27, holidays))
    print("Day 24 quote on Day 26 holiday:", tamar_holiday_check(24, 26, holidays))
