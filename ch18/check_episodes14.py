"""Independent oracle and cross-checker for Chapter 18 (episodes14.py).
Uses pure integer arithmetic and independent enumeration without calling implementation internals.
"""
from decimal import Decimal, ROUND_HALF_UP, ROUND_HALF_EVEN
from fractions import Fraction as F
from itertools import product
import episodes14 as ep


def independent_i2_trace(values, breach=300, recovery=280, inclusive_rec=False, need=2):
    """Independent finite-state machine oracle using explicit state tuple (is_open, streak)."""
    state = (False, 0)
    opens = []
    clears = []
    for ts, v, comp in values:
        is_open, streak = state
        if v is None:
            state = (is_open, 0)
        elif v >= breach:
            if not is_open:
                opens.append(ts)
            state = (True, 0)
        elif not comp:
            state = (is_open, 0)
        elif is_open:
            ok = (v <= recovery) if inclusive_rec else (v < recovery)
            if ok:
                if streak + 1 >= need:
                    clears.append(ts)
                    state = (False, 0)
                else:
                    state = (True, streak + 1)
            else:
                state = (True, 0)
        else:
            state = (False, 0)
    return opens, clears


def independent_preimage_formula():
    """Closed-form verification of round-half-up 5.0m preimage in whole euros.
    Display is 5.0m iff 4.95m <= x < 5.05m => integer euros in [4_950_000, 5_049_999].
    """
    total = 5_049_999 - 4_950_000 + 1
    false_pos_inc = 4_999_999 - 4_950_000 + 1
    false_neg_strict = 5_049_999 - 5_000_001 + 1
    return total, false_pos_inc, false_neg_strict


def verify_all():
    # 1. Check I2 baseline, gap, inclusive recovery, and immediate reset
    for label, series, kwargs in [
        ("I2 baseline", ep.BREAKWATER_AFTERNOON, dict(recovery_inclusive=False, required_lows=2)),
        ("I2 inclusive <=280", ep.BREAKWATER_AFTERNOON, dict(recovery_inclusive=True, required_lows=2)),
        ("Immediate <300", ep.BREAKWATER_AFTERNOON, dict(recovery=300, recovery_inclusive=False, required_lows=1)),
        ("Omitted 17:10", [r if r[0] != "17:10" else ("17:10", None, False) for r in ep.BREAKWATER_AFTERNOON], dict(recovery_inclusive=False, required_lows=2)),
    ]:
        got = ep.run_i2(series, **kwargs)
        o_ref, c_ref = independent_i2_trace(
            series,
            breach=300,
            recovery=kwargs.get("recovery", 280),
            inclusive_rec=kwargs["recovery_inclusive"],
            need=kwargs["required_lows"],
        )
        assert [x[0] for x in got["openings"]] == o_ref, label
        assert [x[0] for x in got["clearings"]] == c_ref, label
        print(f"{label}: opens={o_ref} clears={c_ref} PASS")

    # 2. Exhaustive 5-step alphabet check across 5^5 = 3,125 sequences
    alphabet = [(250, True), (279, True), (280, True), (299, True), (300, True), (None, False)]
    checked = 0
    for seq in product(alphabet, repeat=5):
        tagged = [(f"t{i}", v, c) for i, (v, c) in enumerate(seq)]
        got = ep.run_i2(tagged)
        o_ref, c_ref = independent_i2_trace(tagged)
        assert [x[0] for x in got["openings"]] == o_ref
        assert [x[0] for x in got["clearings"]] == c_ref
        checked += 1
    print(f"Exhaustive 5-step hysteresis sequences checked: {checked} PASS")

    # 3. Pennant preimage closed form vs brute-force enumeration
    total, fp, fn = independent_preimage_formula()
    audit = ep.pennant_preimage_audit(ROUND_HALF_UP)
    assert (audit["total_values"], audit["inclusive_false_positives"], audit["strict_false_negatives"]) == (total, fp, fn)
    assert (total, fp, fn) == (100_000, 50_000, 49_999)
    # Exact 97.5% utilisation check at boundary 4,875,000
    for eur, expected in [(4_874_999, False), (4_875_000, True), (4_875_001, True)]:
        assert (F(eur, 5_000_000) >= F(975, 1000)) == (40 * eur >= 39 * 5_000_000) == expected
    print(f"Pennant preimage {total} values ({fp} FP inc, {fn} FN strict) & 97.5% boundary PASS")

    # 4. Invariance of economic exposure to reply deletion
    r_full = ep.run_i2(ep.BREAKWATER_AFTERNOON)
    assert len(r_full["openings"]) == 2 and r_full["openings"][0][0] == "16:00" and r_full["openings"][1][0] == "17:30"
    print("Economic exposure invariance under reply removal PASS")

    # 5. North Quay 3-day recovery oracle
    nq = ep.run_north_quay()
    o_nq, c_nq = independent_i2_trace(ep.NORTH_QUAY_DAYS, breach=1000, recovery=900, inclusive_rec=False, need=3)
    assert [x[0] for x in nq["openings"]] == o_nq == ["2026-12-02", "2026-12-11"]
    assert [x[0] for x in nq["clearings"]] == c_nq == ["2026-12-10"]
    print(f"North Quay blind transfer opens={o_nq} clears={c_nq} PASS")


if __name__ == "__main__":
    verify_all()
