"""Unit tests for Chapter 18 state transitions, Pennant Investigation 3, replies, exceptions, SQLite, and North Quay."""
import unittest
from decimal import ROUND_HALF_UP, ROUND_HALF_EVEN
import episodes14 as ep
import check_episodes14 as chk


class TestChapter18(unittest.TestCase):
    def test_i2_baseline_and_immediate_reset(self):
        i2 = ep.run_i2(ep.BREAKWATER_AFTERNOON)
        self.assertEqual([x[0] for x in i2["openings"]], ["16:00", "17:30"])
        self.assertEqual([x[0] for x in i2["clearings"]], ["17:20"])
        imm = ep.run_immediate_reset(ep.BREAKWATER_AFTERNOON)
        self.assertEqual([x[0] for x in imm["openings"]], ["16:00", "16:30", "17:30"])
        self.assertEqual([x[0] for x in imm["clearings"]], ["16:20", "16:40"])

    def test_i2_distance_vs_wait_distinction(self):
        # 250 then 310: distance satisfied, wait not satisfied -> stays in E1
        s1 = [("16:00", 300, True), ("16:10", 250, True), ("16:20", 310, True)]
        self.assertEqual(len(ep.run_i2(s1)["openings"]), 1)
        # 295 then 294 then 310: wait satisfied (<300), distance not satisfied (<280) -> stays in E1
        s2 = [("16:00", 300, True), ("16:10", 295, True), ("16:20", 294, True), ("16:30", 310, True)]
        self.assertEqual(len(ep.run_i2(s2)["openings"]), 1)
        # Flat qualifying pair 279, 279 clears
        s3 = [("16:00", 300, True), ("16:10", 279, True), ("16:20", 279, True), ("16:30", 300, True)]
        r3 = ep.run_i2(s3)
        self.assertEqual([x[0] for x in r3["clearings"]], ["16:20"])
        self.assertEqual([x[0] for x in r3["openings"]], ["16:00", "16:30"])

    def test_i2_gap_and_inclusive_recovery(self):
        gap = [r if r[0] != "17:10" else ("17:10", None, False) for r in ep.BREAKWATER_AFTERNOON]
        rg = ep.run_i2(gap)
        self.assertEqual(rg["clearings"], [])
        self.assertEqual([x[0] for x in rg["openings"]], ["16:00"])
        # Inclusive <= 280 clears earlier at 17:00 (279 at 16:50, 280 at 17:00)
        ri = ep.run_i2(ep.BREAKWATER_AFTERNOON, recovery_inclusive=True)
        self.assertEqual([x[0] for x in ri["clearings"]], ["17:00"])
        self.assertEqual([x[0] for x in ri["openings"]], ["16:00", "17:30"])

    def test_pennant_investigation_3(self):
        p5 = ep.evaluate_pennant(strict=False, use_display=False)
        p6 = ep.evaluate_pennant(strict=True, use_display=False)
        disp_inc = ep.evaluate_pennant(strict=False, use_display=True)
        disp_str = ep.evaluate_pennant(strict=True, use_display=True)
        self.assertEqual(p5["open_day"], "2026-12-08")
        self.assertEqual(p5["crossed_count"], 2)
        self.assertEqual(p6["open_day"], "2026-12-09")
        self.assertEqual(p6["crossed_count"], 1)
        self.assertEqual(disp_inc["open_day"], "2026-12-07")
        self.assertEqual(disp_inc["crossed_count"], 3)
        self.assertIsNone(disp_str["open_day"])
        self.assertEqual(disp_str["crossed_count"], 0)
        # Preimage counts
        hu = ep.pennant_preimage_audit(ROUND_HALF_UP)
        self.assertEqual((hu["total_values"], hu["inclusive_false_positives"], hu["strict_false_negatives"]), (100_000, 50_000, 49_999))
        he = ep.pennant_preimage_audit(ROUND_HALF_EVEN)
        self.assertEqual(he["total_values"], 100_001)  # 4,950,000 and 5,050,000 both round to even 5.0
        self.assertEqual(he["strict_false_negatives"], 50_000)

    def test_breakwater_replies_and_appointments(self):
        r1 = ep.evaluate_reply(ep.N1, ep.Reply("R1", "N1", 1, 2, "Mira", 14, 40, True))
        self.assertEqual(r1["status"], "accepted_on_time")
        r2 = ep.evaluate_reply(ep.N2, ep.Reply("R2", "N2", 1, 3, "Mira", 18, None, False))
        self.assertEqual(r2["status"], "rejected_content")
        r3 = ep.evaluate_reply(ep.N2, ep.Reply("R3", "N2", 1, 3, "Mira", 20, 45, True))
        self.assertEqual(r3["status"], "rejected_authority")
        r4_receipt = ep.evaluate_reply(ep.N2, ep.Reply("R4", "N2", 1, 3, "Leo", 21, 45, True), clock_basis="receipt")
        self.assertEqual(r4_receipt["status"], "accepted_on_time")  # 16:13 + 8 = 16:21 exact inclusive tie
        self.assertEqual(r4_receipt["late_by_min"], 0)
        r4_release = ep.evaluate_reply(ep.N2, ep.Reply("R4", "N2", 1, 3, "Leo", 21, 45, True), clock_basis="release")
        self.assertEqual(r4_release["status"], "accepted_late")     # 16:12 + 8 = 16:20 -> 1 min late
        self.assertEqual(r4_release["late_by_min"], 1)
        r4_late_receipt = ep.evaluate_reply(ep.N2, ep.Reply("R4b", "N2", 1, 3, "Leo", 22, 45, True), clock_basis="receipt")
        self.assertEqual(r4_late_receipt["status"], "accepted_late")  # 16:22 vs 16:21 -> 1 min late
        self.assertEqual(r4_late_receipt["late_by_min"], 1)
        # Wrong version in combined reply
        r5 = ep.evaluate_reply(ep.N2, ep.Reply("R5", "N2", 1, 2, "Leo", 21, 45, True))
        self.assertEqual(r5["status"], "rejected_version")

    def test_breakwater_exceptions_and_reminders(self):
        # X4 moves N1 reminder from 45 to 55
        d1 = ep.evaluate_reminder_diary(40, 54, exception_eff=(40, 55), exception_accepted_min=35)
        self.assertEqual(d1["effective_reminder_min"], 55)
        self.assertFalse(d1["historical_miss"])
        # Exact tie completion at 55 retires reminder
        d2 = ep.evaluate_reminder_diary(40, 58, completed_min=55, exception_eff=(40, 55), exception_accepted_min=35)
        self.assertTrue(d2["retired_in_time"])
        self.assertFalse(d2["historical_miss"])
        # N2 untouched by X4 -> reminder at 50
        d3 = ep.evaluate_reminder_diary(45, 50)
        self.assertEqual(d3["effective_reminder_min"], 50)
        self.assertTrue(d3["historical_miss"])
        self.assertTrue(d3["send_now"])
        # Late extension accepted at 57 cannot erase 55 miss; scan at 58 after completion at 56 shows miss but no send_now
        d4 = ep.evaluate_reminder_diary(40, 58, completed_min=56, exception_eff=(40, 55), exception_accepted_min=35)
        self.assertTrue(d4["historical_miss"])
        self.assertFalse(d4["send_now"])
        # Extension accepted at 57 when base reminder was 45 is rejected
        d5 = ep.evaluate_reminder_diary(40, 58, exception_eff=(40, 65), exception_accepted_min=57)
        self.assertTrue(d5["late_exception_rejected"])
        self.assertEqual(d5["effective_reminder_min"], 45)

    def test_bitemporal_and_sqlite_atomicity(self):
        bt = ep.replay_bitemporal_late_low()
        self.assertEqual(bt["realtime_at_1730"]["action"], "persist:E1")
        self.assertEqual(bt["event_time_after_1735"]["action"], "open:E2")
        sq = ep.sqlite_conflict_and_atomicity_demo()
        self.assertEqual(sq["ignore_swallowed_conflict_rowcount"], 0)
        self.assertEqual(sq["ignore_stored_rows"], [(1, 2, 300)])
        self.assertTrue(sq["rollback_triggered"])
        self.assertEqual(sq["obs_after_rollback"], [(1, 2, 300)])
        self.assertEqual(sq["notices_after_rollback"], [("N1",)])

    def test_north_quay_blind_transfer(self):
        nq = ep.run_north_quay()
        self.assertEqual([x[0] for x in nq["openings"]], ["2026-12-02", "2026-12-11"])
        self.assertEqual([x[0] for x in nq["clearings"]], ["2026-12-10"])

    def test_independent_oracle(self):
        chk.verify_all()


if __name__ == "__main__":
    unittest.main()
