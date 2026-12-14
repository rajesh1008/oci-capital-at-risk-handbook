"""Unit tests for Chapter 20 restatements, immutable V1 replay, and Part 4 Exam."""
import unittest
from fractions import Fraction as F
import restate16 as r16
import check_restate16 as chk20


class TestChapter20(unittest.TestCase):
    def test_v1_reproducibility_and_variance_bridge(self):
        out = r16.run_alderwood_lifecycle()
        self.assertTrue(out["v1_replayed_matches"])
        self.assertEqual(out["v1"]["headroom_k"], 550)
        self.assertEqual(out["v2"]["headroom_k"], -350)
        self.assertEqual(out["v3"]["headroom_k"], -1350)
        self.assertEqual(out["bridge"]["data_effect_k"], -900)
        self.assertEqual(out["bridge"]["policy_effect_k"], -1000)

    def test_prospective_policy_cannot_rewrite_past(self):
        db = r16.build_db()
        try:
            with self.assertRaises(PermissionError):
                r16.compute_quadrant(db, "2026-12-10", "D1", "P2_PROSPECTIVE", "original_issued")
            with self.assertRaises(PermissionError):
                r16.compute_quadrant(db, "2026-12-10", "D1", "P2_PROSPECTIVE", "price_restatement")
            with self.assertRaises(PermissionError):
                r16.compute_quadrant(db, "2026-12-10", "D1", "P2_PROSPECTIVE", "pro_forma_retrospective")
            with self.assertRaises(PermissionError):
                r16.compute_quadrant(db, "2026-12-10", "D2", "P2_RETRO", "price_restatement")
        finally:
            db.close()

    def test_duplicate_report_id_rolls_back(self):
        db = r16.build_db()
        try:
            r16.issue_report(db, "RPT-1", None, "2026-12-10", "D1", "P1", "original_issued", "E. Vance", "2026-12-10T17:00Z")
            import sqlite3
            with self.assertRaises(sqlite3.IntegrityError):
                r16.issue_report(db, "RPT-1", None, "2026-12-10", "D2", "P1", "price_restatement", "M. Patel", "2026-12-11T09:30Z")
            row = db.execute("SELECT data_ver, after_tax_k FROM issued_report WHERE report_id='RPT-1'").fetchone()
            self.assertEqual((row["data_ver"], row["after_tax_k"]), ("D1", 6450))
        finally:
            db.close()

    def test_part4_exam_interacting_drivers(self):
        # At 16:45 (1005), grant [16:00, 16:45) expired -> limit reverts 4500 -> 4000; Bond B fresh -> 4200 BREACH!
        r_exp = r16.part4_exam_oracle(bond_b_stale=False, decision_min=1005)
        self.assertFalse(r_exp["grant_active"])
        self.assertEqual(r_exp["active_limit_k"], 4000)
        self.assertEqual(r_exp["assessed_loss_k"], F(4200))
        self.assertEqual(r_exp["disposition"], "BREACH_COMPLETE")
        # At 16:44 (1004), grant still active -> limit 4500; 4200 < 4500 GREEN_COMPLETE!
        r_act = r16.part4_exam_oracle(bond_b_stale=False, decision_min=1004)
        self.assertTrue(r_act["grant_active"])
        self.assertEqual(r_act["active_limit_k"], 4500)
        self.assertEqual(r_act["disposition"], "GREEN_COMPLETE")

    def test_oracle(self):
        chk20.verify_chapter20()


if __name__ == "__main__":
    unittest.main()
