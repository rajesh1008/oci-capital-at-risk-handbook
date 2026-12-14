"""Unit tests for Chapter 21 (Alert investigation) and Chapter 22 (Action simulation / Investigation 5)."""
import unittest
from fractions import Fraction as F
import investigate17 as inv
import simulate18 as sim


class TestCh21Ch22(unittest.TestCase):
    def test_ch21_drilldown_and_ranking_reversal(self):
        d = inv.drill_down()
        self.assertEqual(d["winning_scenario"], "Parallel_Up")
        self.assertEqual(d["winning_loss_k"], 7000)
        self.assertEqual(sum(d["winning_contrib"].values()), 7000)
        # LOT-1 is top in winning scenario (2400) and standalone (3600);
        # check LOO incremental: removing LOT-1 drops Parallel_Up to 4600, so Credit_Wide (5700) wins!
        # Thus incremental_contrib(LOT-1) = 7000 - 5700 = 1300, whereas removing LOT-3 drops Parallel_Up to 5100,
        # Credit_Wide to 4800, Steepener to 4000 -> incremental_contrib(LOT-3) = 7000 - 5100 = 1900!!
        # Removing LOT-1 -> Credit_Wide takes over at 5,700 -> LOO = 1,300
        # Removing LOT-2 -> Steepener rises to 5,600 (loses -400 hedge!) -> LOO = 1,400
        # Removing LOT-3 -> Parallel_Up drops to 5,100 (stays worst!) -> LOO = 1,900 (#1 true driver!)
        self.assertEqual(d["incremental_contrib"]["LOT-1"], 1300)
        self.assertEqual(d["incremental_contrib"]["LOT-2"], 1400)
        self.assertEqual(d["incremental_contrib"]["LOT-3"], 1900)
        self.assertEqual(d["ranked_by_win"][0], "LOT-1")
        self.assertEqual(d["ranked_by_inc"][0], "LOT-3")  # #3 standalone is #1 true LOO incremental driver!

    def test_ch21_merged_alert_preserves_owners_and_earliest_deadline(self):
        m = inv.merge_variant_alerts(inv.SAMPLE_ALERTS)
        self.assertEqual(m["variant_count"], 3)
        self.assertEqual(m["earliest_deadline_min"], 1000)  # 16:40 UTC CET1 deadline preserved!
        self.assertEqual(m["governing_deadline_variants"], ["V-CET1"])
        self.assertEqual(set(m["preserved_owners"]), {"Treasury Risk Lead", "Financial Controller", "Capital Reporting Lead"})

    def test_ch22_investigation_5_largest_cut_infeasible(self):
        res = sim.simulate_actions()
        by_id = {r["id"]: r for r in res}
        # Largest OCI cut (ACT-1, -1,800k) fails both Realised P&L and HQLA limits!
        self.assertEqual(by_id["ACT-1_LARGE_SALE"]["oci_reduction_k"], F(1800))
        self.assertFalse(by_id["ACT-1_LARGE_SALE"]["feasible"])
        self.assertEqual(len(by_id["ACT-1_LARGE_SALE"]["violations"]), 2)
        # Duration swap & hybrid are feasible and never auto-executed
        self.assertTrue(by_id["ACT-2_DURATION_SWAP"]["feasible"])
        self.assertTrue(by_id["ACT-3_HYBRID_TRIM_SWAP"]["feasible"])
        # Recommending infeasible candidate raises ValueError
        with self.assertRaises(ValueError):
            sim.draft_mitigation_packet(res, "ACT-1_LARGE_SALE")
        pkt = sim.draft_mitigation_packet(res, "ACT-2_DURATION_SWAP")
        self.assertFalse(pkt["auto_executed"])
        self.assertEqual(pkt["residual_oci_k"], F(6200))  # Credit_Wide becomes binding residual!


if __name__ == "__main__":
    unittest.main()
