"""Unit tests for Part 6 (Chapters 26-30): Mutation validator, Callable Practicum, Birch Regional,
Stress-Day Triage, Committee Capital Comparison, and Capstone Variant Pack."""
import unittest
from fractions import Fraction as F
import callable26 as c26
import capstone30 as c30


class TestPart6(unittest.TestCase):
    def test_ch26_mutation_and_callable_practicum(self):
        m = c26.run_mutation_suite()
        self.assertEqual(m["catch_rate_pct"], 100)
        self.assertEqual(set(m["caught_defects"]), {"sign_flip", "percent_unit_error", "boundary_operator_flip"})
        # Dataset 1 (near-kink NC1): extreme negative convexity (-630.83) causes 12 quadratic reversals -> forces 100% full reval!
        d1 = c26.callable_practicum_sweep(par_usd_m=100.0, y0=0.045, limit_usd_m=5.0, coupon_rate=0.065, years=8, call_lockout=1, rate_vol=0.010)
        self.assertLess(d1["eff_convexity"], -100.0)
        self.assertGreaterEqual(len(d1["reversals_quad_bp"]), 10)
        self.assertEqual(d1["post_band_reversals"], 0)
        # Dataset 2 (smoother NC2): bounded routing band [59.8%, 140.2%] routes only 7/41 shocks with 0 reversals!
        d2 = c26.callable_practicum_sweep(par_usd_m=120.0, y0=0.048, limit_usd_m=7.5, coupon_rate=0.068, years=10, call_lockout=2, rate_vol=0.012)
        self.assertGreater(len(d2["reversals_quad_bp"]), 0)
        self.assertEqual(d2["post_band_reversals"], 0)
        self.assertLess(d2["full_reval_routed_count"], 15)

    def test_ch27_birch_four_eyes_and_missing_lot(self):
        with self.assertRaises(PermissionError):
            c30.birch_two_role_close([("B-1", 100_000)], {"B-1": (10000, 9750)}, preparer="Same", reviewer="Same")
        ok = c30.birch_two_role_close([("B-1", 100_000), ("B-2", 80_000)], {"B-1": (10000, 9750), "B-2": (10000, 9800)})
        # B-1 gross 2500 + B-2 gross 1600 = 4100 * 0.8 = 3280 < 4800 -> PRIOR_CLOSE_GREEN
        self.assertEqual(ok["assessed_loss_gbp_k"], F(3280))
        self.assertEqual(ok["state"], "PRIOR_CLOSE_GREEN")
        missing = c30.birch_two_role_close([("B-1", 100_000), ("B-2", 80_000)], {"B-1": (10000, 9750)})
        self.assertEqual(missing["state"], "UNASSESSED_HOLD")

    def test_ch28_stress_day_triage_retains_unpriced(self):
        incs = [
            {"id": "INC-SPREAD", "kind": "confirmed_breach", "deadline_min": 1020, "materiality_k": 5400},
            {"id": "INC-EXP", "kind": "expiring_exception", "deadline_min": 1015, "materiality_k": 340},
            {"id": "INC-FX-STALE", "kind": "unpriced_hold", "deadline_min": 1020, "materiality_k": 125000},
        ]
        ranked = c30.stress_day_triage(incs)
        self.assertEqual(ranked[0]["id"], "INC-EXP")      # Earliest deadline (16:55) #1!
        self.assertEqual(ranked[1]["id"], "INC-SPREAD")   # Confirmed breach at 17:00 #2!
        self.assertEqual(ranked[2]["id"], "INC-FX-STALE") # Unpriced hold retained visibly #3!
        self.assertTrue(all(r["retained_in_pack"] for r in ranked))

    def test_ch29_committee_capital_denominator_effect(self):
        c = c30.committee_capital_comparison()
        # Policy A Opt-Out: dC=0, dR=+200 -> 1200/10200 - 1200/10000 = -23.53 bp even with zero OCI capital hit!
        self.assertEqual(c["policy_a_opt_out"]["capital_dollars_delta_m"], 0.0)
        self.assertAlmostEqual(c["policy_a_opt_out"]["exact_with_rwa_bp"], -23.53, places=2)
        # Policy B Full Inclusion: dC=-12, dR=+200 -> 1188/10200 - 1200/10000 = -35.29 bp (vs -12.00 bp num-only!)
        self.assertAlmostEqual(c["policy_b_full_inclusion"]["numerator_only_bp"], -12.00, places=2)
        self.assertAlmostEqual(c["policy_b_full_inclusion"]["exact_with_rwa_bp"], -35.29, places=2)

    def test_ch30_capstone_new_entity_and_zero_replay_duplicates(self):
        examiner_entity = [{"id": "CAP-SOLENT-NEW", "entity": "Solent Subsidiary", "state": "implemented",
                            "par_k": 75_000, "loss_k": 1800, "limit_k": None, "priced": True, "conflict": False}]
        cap = c30.run_capstone_registry(examiner_entity)
        self.assertEqual(cap["replay_duplicate_alerts"], 0)
        by_id = {r["id"]: r for r in cap["rows"]}
        self.assertEqual(by_id["CAP-SOLENT-NEW"]["disposition"], "EXCEPTION_NO_APPROVED_LIMIT")
        self.assertFalse(by_id["CAP-SOLENT-NEW"]["capital_claim_allowed"])
        self.assertFalse(by_id["CAP-SOUND-CONF"]["capital_claim_allowed"])
        self.assertTrue(by_id["CAP-ALDER-AFT"]["capital_claim_allowed"])


if __name__ == "__main__":
    unittest.main()
