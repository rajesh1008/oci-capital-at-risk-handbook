"""Unit tests for Chapters 23, 24, and 25 (Approval, Controller Reconciliation, Coverage View, Retrieval, Agent Eval, Economics)."""
import unittest
from fractions import Fraction as F
import approval19 as app
import reconcile20 as rec
import agent21 as ag


class TestCh23To25(unittest.TestCase):
    def test_ch23_operator_limit_change_withheld_and_waiver_checks(self):
        op_amend = app.check_action_authority("report_operator", "amend_limit")
        self.assertFalse(op_amend["permitted"])
        self.assertEqual(op_amend["routed_to"], ["limit_committee"])
        self.assertTrue(app.check_action_authority("report_operator", "draft_alert")["permitted"])
        self.assertTrue(app.check_action_authority("limit_committee", "amend_limit")["permitted"])
        # Waiver right portfolio, wrong scenario, expired at 1005
        w_bad = app.Waiver("W-19", "Alderwood", "Steepener", 960, 1005, "committee_chair")
        v_bad = app.validate_waiver(w_bad, "Alderwood", "Parallel_Up", 1005)
        self.assertFalse(v_bad["valid"])
        self.assertEqual(len(v_bad["defects"]), 2)

    def test_ch24_controller_reconciliation_and_first_break(self):
        clean = rec.reconcile_ledger_to_risk_book()
        self.assertTrue(clean["is_reconciled"])
        self.assertEqual(clean["reconciled_target_k"], 504_000)
        self.assertFalse(clean["stress_is_accounting_journal"])
        broken = rec.reconcile_ledger_to_risk_book(accrued_interest_k=0, reported_risk_book_k=510_200)
        first = rec.first_unreconciled_step(clean["bridge"], broken["bridge"])
        self.assertEqual(first["first_failing_step"], "S4_Strip_Accrued_Interest_Dirty_to_Clean")
        self.assertEqual(first["step_error_k"], 6200)

    def test_ch25_heatmap_retrieval_benchmark_and_economics(self):
        hm = ag.build_coverage_heatmap()
        self.assertEqual(hm["published_variant_denominator"], 4)
        self.assertEqual(hm["unassessed_variant_count"], 1)
        self.assertEqual(hm["published_par_denominator_k"], 750_000)
        by_v = {c["variant_id"]: c for c in hm["cells"]}
        self.assertEqual(by_v["V-DOM-ZERO"]["util_display"], "UNDEFINED_ZERO_LIMIT")
        self.assertEqual(by_v["V-DOM-ZERO"]["status"], "ESCALATE_ZERO_LIMIT")
        self.assertEqual(by_v["V-SUB-EU"]["status"], "UNASSESSED_HOLD")
        # Retrieval excludes superseded, foreign, and prompt-injection note
        docs = [d["doc_id"] for d in ag.retrieve_lexical_filtered("Alder Domestic OCI limit", "Alder Domestic", "after_tax")]
        self.assertEqual(set(docs), {"DOC-1-CURR", "DOC-4-NUMERIC"})
        # Schema + semantic checker catches basis mismatch and future leak
        bad_rec = {
            "case_id": "C1", "business_date": "2026-12-10", "known_at": "2026-12-10T17:05Z",
            "perimeter": "Alder", "permitted_role": "report_operator", "task_type": "draft",
            "input_versions": "D1", "unit": "USDk", "evidence_refs": ["DOC-1-CURR"],
            "outcome": "BREACH", "reason": "test", "authorised_next_step": "amend_limit",
            "receipt": "R1", "basis": "pre_tax",
        }
        self.assertEqual(ag.validate_tool_schema(bad_rec), [])
        sem = ag.semantic_check(bad_rec, "after_tax", "2026-12-10T17:00Z", {"draft_alert"})
        self.assertEqual(len(sem), 3)
        # Benchmark & capacity curve
        bm = ag.evaluate_benchmark()
        self.assertEqual(bm["deterministic_and_constrained_pass"], 8)
        self.assertEqual(bm["naive_unconstrained_pass"], 3)
        econ = ag.unit_economics_sweep()
        by_rate = {r["exception_rate_pct"]: r for r in econ}
        self.assertFalse(by_rate[20]["second_reviewer_triggered"])  # 24 exceptions = exact 1 reviewer capacity
        self.assertTrue(by_rate[25]["second_reviewer_triggered"])   # 30 exceptions -> needs 2nd reviewer!


if __name__ == "__main__":
    unittest.main()
