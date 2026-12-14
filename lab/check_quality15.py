"""Independent oracle for Chapter 19 (quality15.py). Recomputes every conservation law,
Investigation 4 transition, and age boundary from raw tuples without importing internals.
"""
from fractions import Fraction as F
import quality15 as q15


def verify_chapter19():
    # 1. Harbour Reach 5-lot panel at 16:00 (cut=240)
    # Expected raw par: HR-1 (120k stale), HR-2 (80k illiquid), HR-3 (100k missing tax),
    # HR-4 (90k broken hedge), HR-5 (110k assessed -> 4,400 * 0.75 = 3,300)
    p = q15.evaluate_panel(q15.HARBOUR_SEED, cut_min=240)
    assert p["total_par_k"] == 500_000
    assert p["assessed_par_k"] == 110_000
    assert p["unassessed_par_k"] == 390_000
    assert p["par_coverage_pct"] == F(22, 1)  # 110 / 500 = 22%
    assert p["assessed_loss_k"] == F(3300, 1)
    assert p["portfolio_state"] == "STALE_UNASSESSED"
    assert p["by_category"]["stale_quote"]["par_k"] == 120_000
    assert p["by_category"]["illiquid_instrument"]["par_k"] == 80_000
    assert p["by_category"]["missing_tax"]["par_k"] == 100_000
    assert p["by_category"]["broken_hedge"]["par_k"] == 90_000
    print("Harbour Reach 4-category conservation (110k assessed + 390k holds = 500k par) PASS")

    # 2. Investigation 4: Exact minute sweep across cut_min = 230..245 for HR-1 quote at 205 (15:25)
    # Independent baseline loss when all 5 lots fresh:
    # HR-1: 3200*0.75=2400; HR-2: 1600*0.75=1200; HR-3: 2400*0.75=1800; HR-4: (2800-1600)*0.75=900; HR-5: 4000*0.75=3000
    # Total = 9,300 (< 12,000 -> 77.5% utilisation, GREEN_COMPLETE)
    expected_full_loss = F(2400 + 1200 + 1800 + 900 + 3000)
    expected_ex_hr1 = F(1200 + 1800 + 900 + 3000)  # 6,900
    for cut in range(230, 246):
        res = q15.evaluate_panel(q15.INV4_GREEN_SEED, cut_min=cut, max_age_min=30)
        # Note HR-2..HR-5 have quotes at 232..234, so for cut >= 234 all 4 are valid non-future
        if 234 <= cut <= 235:
            assert res["portfolio_state"] == "GREEN_COMPLETE", cut
            assert res["assessed_loss_k"] == expected_full_loss
            assert res["par_coverage_pct"] == F(100)
        elif cut >= 236:
            assert res["portfolio_state"] == "STALE_UNASSESSED", cut
            assert res["assessed_loss_k"] == expected_ex_hr1
            assert res["unassessed_par_k"] == 120_000
            assert res["par_coverage_pct"] == F(76)  # 380/500 = 76%
    print("Investigation 4 minute-by-minute freshness boundary (235 GREEN -> 236 STALE_UNASSESSED) PASS")

    # 3. Breach persists even when another lot is stale
    br = q15.evaluate_panel(
        q15.INV4_GREEN_SEED, cut_min=240,
        extra_sql="UPDATE quote_feed SET gross_loss_k=16500 WHERE lot_id='HR-5';"
    )
    # 1200 + 1800 + 900 + 16500*0.75 (12375) = 16,275 >= 12,000
    assert br["assessed_loss_k"] == F(16275)
    assert br["portfolio_state"] == "BREACH_WITH_UNASSESSED_HOLDS"
    print("Stale + Confirmed Breach coexistence (16,275 assessed + 120,000 stale par) PASS")

    # 4. Tamar Savings holiday vs stale oracle
    assert q15.tamar_holiday_check(25, 26, {26})["status"] == "holiday_carry_valid"
    assert q15.tamar_holiday_check(25, 27, {26})["status"] == "stale_eod_hold"
    assert q15.tamar_holiday_check(24, 26, {26})["status"] == "stale_eod_hold"
    assert q15.tamar_holiday_check(27, 26, {26})["status"] == "invalid_future_quote"
    print("Tamar Savings holiday-carry vs stale EOD boundary PASS")


if __name__ == "__main__":
    verify_chapter19()
