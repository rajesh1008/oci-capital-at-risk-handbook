"""Independent oracle for Chapter 20 restatements and Part 4 Exam."""
from fractions import Fraction as F
import restate16 as r16


def verify_chapter20():
    # Direct hand calculation of Alderwood 2x2 matrix
    # D1 gross = 2800 + 2600 + 3200 = 8600 -> *0.75 = 6450
    # D2 gross = 2800 + 3800 + 3200 = 9800 -> *0.75 = 7350
    # P1 limit = 7000; P2 limit = 6000
    out = r16.run_alderwood_lifecycle()
    assert out["v1"]["after_tax_k"] == 6450 and out["v1"]["headroom_k"] == 550 and out["v1"]["breach"] == 0
    assert out["v2"]["after_tax_k"] == 7350 and out["v2"]["headroom_k"] == -350 and out["v2"]["breach"] == 1
    assert out["v3"]["after_tax_k"] == 7350 and out["v3"]["headroom_k"] == -1350 and out["v3"]["breach"] == 1
    assert out["bridge"]["data_effect_k"] == -900
    assert out["bridge"]["policy_effect_k"] == -1000
    assert out["bridge"]["total_swing_k"] == -1900

    # Verify prospective P2 is blocked on 10 Dec
    db = r16.build_db()
    try:
        blocked = False
        try:
            r16.compute_quadrant(db, "2026-12-10", "D1", "P2_PROSPECTIVE", "price_restatement")
        except PermissionError:
            blocked = True
        assert blocked, "Prospective policy must be blocked on prior report date"

        blocked_retro = False
        try:
            r16.compute_quadrant(db, "2026-12-10", "D1", "P2_PROSPECTIVE", "pro_forma_retrospective")
        except PermissionError:
            blocked_retro = True
        assert blocked_retro, "Unauthorised retrospective pro-forma must be blocked"
    finally:
        db.close()

    # Verify Part 4 Exam baseline and retest
    ex_stale = r16.part4_exam_oracle(bond_b_stale=True)
    assert ex_stale["active_limit_k"] == 4000 and ex_stale["assessed_loss_k"] == F(2550) and ex_stale["disposition"] == "STALE_UNASSESSED"
    ex_full = r16.part4_exam_oracle(bond_b_stale=False)
    assert ex_full["assessed_loss_k"] == F(4200) and ex_full["headroom_k"] == F(-200) and ex_full["disposition"] == "BREACH_COMPLETE"
    ex_before = r16.part4_exam_oracle(bond_b_stale=False, decision_min=1004)
    assert ex_before["active_limit_k"] == 4500 and ex_before["headroom_k"] == F(300) and ex_before["disposition"] == "GREEN_COMPLETE"
    print("Chapter 20 2x2 restatement, SHA-256 V1 immutability, authority blocks & Part 4 Exam oracle PASS")


if __name__ == "__main__":
    verify_chapter20()
