"""Unit tests for Chapter 19: Data quality holds, Investigation 4, and Tamar Savings."""
import unittest
from fractions import Fraction as F
import quality15 as q15
import check_quality15 as chk19


class TestChapter19(unittest.TestCase):
    def test_four_distinct_hold_categories(self):
        p = q15.evaluate_panel(q15.HARBOUR_SEED, cut_min=240)
        self.assertEqual(p["portfolio_state"], "STALE_UNASSESSED")
        self.assertEqual(p["assessed_par_k"], 110_000)
        self.assertEqual(p["unassessed_par_k"], 390_000)
        self.assertEqual(p["assessed_loss_k"], F(3300))
        self.assertEqual(p["by_category"]["stale_quote"]["lots"], ["HR-1"])
        self.assertEqual(p["by_category"]["illiquid_instrument"]["lots"], ["HR-2"])
        self.assertEqual(p["by_category"]["missing_tax"]["lots"], ["HR-3"])
        self.assertEqual(p["by_category"]["broken_hedge"]["lots"], ["HR-4"])

    def test_investigation_4_previously_green_ages_stale(self):
        # At 15:55 (cut=235), HR-1 quote from 15:25 (205) is exactly 30 min old (inclusive fresh)
        g1555 = q15.evaluate_panel(q15.INV4_GREEN_SEED, cut_min=235)
        self.assertEqual(g1555["portfolio_state"], "GREEN_COMPLETE")
        self.assertEqual(g1555["assessed_loss_k"], F(9300))
        self.assertEqual(g1555["par_coverage_pct"], F(100))
        # One minute later at 15:56 (cut=236), HR-1 is 31 min old -> STALE_UNASSESSED!
        g1556 = q15.evaluate_panel(q15.INV4_GREEN_SEED, cut_min=236)
        self.assertEqual(g1556["portfolio_state"], "STALE_UNASSESSED")
        self.assertEqual(g1556["assessed_loss_k"], F(6900))
        self.assertEqual(g1556["unassessed_par_k"], 120_000)
        self.assertEqual(g1556["par_coverage_pct"], F(76))

    def test_missing_tax_never_silently_becomes_zero_or_25(self):
        # Even if HR-3 has a fresh 4,000 gross loss, missing tax keeps HR-3 unassessed
        p = q15.evaluate_panel(q15.HARBOUR_SEED, cut_min=240)
        hr3 = [x for x in p["lots"] if x["lot_id"] == "HR-3"][0]
        self.assertEqual(hr3["status"], "unassessed")
        self.assertIsNone(hr3["net_after_tax_k"])
        self.assertEqual(hr3["gross_known_k"], 4000)
        # Explicitly confirming 0% tax allows assessment at full 4,000 loss
        p_zero = q15.evaluate_panel(
            q15.HARBOUR_SEED, cut_min=240,
            extra_sql="UPDATE tax_register SET tax_status='zero_confirmed', tax_rate_bp=0 WHERE lot_id='HR-3';"
        )
        hr3_z = [x for x in p_zero["lots"] if x["lot_id"] == "HR-3"][0]
        self.assertEqual(hr3_z["status"], "assessed")
        self.assertEqual(hr3_z["net_after_tax_k"], F(4000))

    def test_multi_defect_lot_preserves_all_owners(self):
        # Make HR-4 simultaneously stale AND broken hedge -> both categories and both owners recorded!
        p = q15.evaluate_panel(
            q15.HARBOUR_SEED, cut_min=240,
            extra_sql="UPDATE quote_feed SET quote_min=180 WHERE lot_id='HR-4';"
        )
        hr4 = [x for x in p["lots"] if x["lot_id"] == "HR-4"][0]
        self.assertIn("stale_quote", hr4["holds"])
        self.assertIn("broken_hedge", hr4["holds"])
        self.assertIn("Market Data Steward", hr4["owners"])
        self.assertIn("Hedge Accountant", hr4["owners"])
        # Conservation invariant still holds without double-counting par in total unassessed!
        self.assertEqual(p["assessed_par_k"] + p["unassessed_par_k"], p["total_par_k"])

    def test_breach_not_masked_by_stale_sibling(self):
        br = q15.evaluate_panel(
            q15.INV4_GREEN_SEED, cut_min=240,
            extra_sql="UPDATE quote_feed SET gross_loss_k=16500 WHERE lot_id='HR-5';"
        )
        self.assertEqual(br["portfolio_state"], "BREACH_WITH_UNASSESSED_HOLDS")
        self.assertEqual(br["assessed_loss_k"], F(16275))

    def test_tamar_holiday_transfer_and_oracle(self):
        chk19.verify_chapter19()


if __name__ == "__main__":
    unittest.main()
