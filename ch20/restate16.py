"""Chapter 20 executable lab: Revisions and reruns, immutable issued-report reproduction,
2x2 data-vs-policy restatement variance bridge, authorised retrospective pro-forma checks,
and Part 4 Examination verifier. Pure Python stdlib + SQLite.
"""
from fractions import Fraction as F
from pathlib import Path
import hashlib
import json
import sqlite3

BASE = Path(__file__).resolve().parent

ALDERWOOD_SEED = """
INSERT INTO price_revision VALUES
  ('D1', 'AW-1', 2800, '2026-12-10T16:10Z', 'original 16:00 close'),
  ('D1', 'AW-2', 2600, '2026-12-10T16:10Z', 'original 16:00 close'),
  ('D1', 'AW-3', 3200, '2026-12-10T16:10Z', 'original 16:00 close'),
  ('D2', 'AW-1', 2800, '2026-12-11T09:15Z', 'unchanged carry'),
  ('D2', 'AW-2', 3800, '2026-12-11T09:15Z', 'vendor price correction +1200 gross'),
  ('D2', 'AW-3', 3200, '2026-12-11T09:15Z', 'unchanged carry');

INSERT INTO policy_version VALUES
  ('P1', 7000, 2500, '2026-10-01', '2026-09-25T12:00Z', NULL),
  ('P2_PROSPECTIVE', 6000, 2500, '2026-12-14', '2026-12-11T10:00Z', NULL),
  ('P2_RETRO', 6000, 2500, '2026-12-10', '2026-12-11T10:30Z', 'RC-RETRO-09');
"""


def canonical_digest(payload: dict) -> str:
    raw = json.dumps(payload, sort_keys=True, separators=(",", ":")).encode("utf-8")
    return hashlib.sha256(raw).hexdigest()


def build_db(seed_sql: str = ALDERWOOD_SEED) -> sqlite3.Connection:
    ddl = (BASE / "restate16.sql").read_text().split("-- query")[0]
    db = sqlite3.connect(":memory:", isolation_level=None)
    db.row_factory = sqlite3.Row
    db.execute("PRAGMA foreign_keys=ON")
    db.executescript(ddl + seed_sql)
    return db


def compute_quadrant(db: sqlite3.Connection, report_date: str, data_ver: str, policy_ver: str, run_kind: str) -> dict:
    """Deterministically evaluate (data_ver x policy_ver) with explicit retrospective authority enforcement."""
    pol = db.execute("SELECT * FROM policy_version WHERE policy_ver = ?", (policy_ver,)).fetchone()
    if pol is None:
        raise ValueError(f"Unknown policy_ver: {policy_ver}")
    prices = db.execute(
        "SELECT lot_id, gross_k, accepted_at FROM price_revision WHERE data_ver = ? ORDER BY lot_id",
        (data_ver,),
    ).fetchall()
    if not prices:
        raise ValueError(f"No prices for data_ver: {data_ver}")

    # Guard: prospective policy with effective_from > report_date cannot run as original/price restatement,
    # and retrospective pro-forma requires explicit retro_auth_id!
    if run_kind in ("original_issued", "price_restatement"):
        if pol["effective_from"] > report_date:
            raise PermissionError(f"Prospective policy {policy_ver} cannot govern {report_date} under {run_kind}")
        if pol["retro_auth_id"] is not None:
            raise PermissionError(f"Retrospective policy {policy_ver} must use run_kind='pro_forma_retrospective'")
    elif run_kind == "pro_forma_retrospective":
        if pol["retro_auth_id"] is None:
            raise PermissionError(f"Retrospective run requires explicit retro_auth_id on {policy_ver}")

    gross_total = sum(r["gross_k"] for r in prices)
    tax_frac = F(pol["tax_rate_bp"], 10000)
    after_tax_exact = F(gross_total) * (F(1) - tax_frac)
    if after_tax_exact.denominator != 1:
        raise ValueError("Non-integer USD thousand after-tax value requires finer grain")
    after_tax_k = int(after_tax_exact)
    limit_k = pol["limit_k"]
    headroom_k = limit_k - after_tax_k
    breach = int(after_tax_k >= limit_k)
    util_pct = F(100 * after_tax_k, limit_k)

    canonical = {
        "report_date": report_date,
        "run_kind": run_kind,
        "data_ver": data_ver,
        "policy_ver": policy_ver,
        "lots": [{"lot_id": r["lot_id"], "gross_k": r["gross_k"]} for r in prices],
        "gross_total_k": gross_total,
        "tax_rate_bp": pol["tax_rate_bp"],
        "after_tax_k": after_tax_k,
        "limit_k": limit_k,
        "headroom_k": headroom_k,
        "breach": breach,
    }
    return {
        **canonical,
        "util_pct": util_pct,
        "retro_auth_id": pol["retro_auth_id"],
        "payload_sha256": canonical_digest(canonical),
    }


def issue_report(
    db: sqlite3.Connection,
    report_id: str,
    parent_id: str | None,
    report_date: str,
    data_ver: str,
    policy_ver: str,
    run_kind: str,
    signed_by: str,
    signed_at: str,
) -> dict:
    res = compute_quadrant(db, report_date, data_ver, policy_ver, run_kind)
    db.execute("BEGIN IMMEDIATE")
    try:
        db.execute(
            """INSERT INTO issued_report VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?)""",
            (
                report_id,
                parent_id,
                report_date,
                run_kind,
                data_ver,
                policy_ver,
                res["after_tax_k"],
                res["limit_k"],
                res["headroom_k"],
                res["breach"],
                signed_by,
                signed_at,
                res["payload_sha256"],
            ),
        )
        db.execute("COMMIT")
    except Exception:
        db.execute("ROLLBACK")
        raise
    return res


def run_alderwood_lifecycle() -> dict:
    """Execute full V1 -> V2 (price restatement) -> V3 (authorised retro pro-forma) and prove V1 immutability."""
    db = build_db()
    try:
        v1 = issue_report(
            db, "RPT-20261210-V1", None, "2026-12-10", "D1", "P1", "original_issued",
            "E. Vance (Risk Officer)", "2026-12-10T17:00Z"
        )
        v2 = issue_report(
            db, "RPT-20261210-V2", "RPT-20261210-V1", "2026-12-10", "D2", "P1", "price_restatement",
            "M. Patel (Report Controller)", "2026-12-11T09:30Z"
        )
        v3 = issue_report(
            db, "RPT-20261210-V3", "RPT-20261210-V2", "2026-12-10", "D2", "P2_RETRO", "pro_forma_retrospective",
            "M. Patel (Report Controller)", "2026-12-11T10:45Z"
        )
        # Re-derive V1 after V2 and V3 exist and confirm bit-for-bit identical digest & stored row
        v1_replayed = compute_quadrant(db, "2026-12-10", "D1", "P1", "original_issued")
        stored_v1 = dict(db.execute("SELECT * FROM issued_report WHERE report_id='RPT-20261210-V1'").fetchone())
        assert v1_replayed["payload_sha256"] == v1["payload_sha256"] == stored_v1["payload_sha256"]

        # Exact variance bridge from V1 headroom (+550) to V3 headroom (-1,350):
        # Data effect: V2.headroom - V1.headroom = -350 - 550 = -900
        # Policy effect: V3.headroom - V2.headroom = -1350 - (-350) = -1000
        # Total swing: -1,900
        bridge = {
            "v1_headroom_k": v1["headroom_k"],
            "data_effect_k": v2["headroom_k"] - v1["headroom_k"],
            "policy_effect_k": v3["headroom_k"] - v2["headroom_k"],
            "v3_headroom_k": v3["headroom_k"],
            "total_swing_k": v3["headroom_k"] - v1["headroom_k"],
        }
        assert bridge["v1_headroom_k"] + bridge["data_effect_k"] + bridge["policy_effect_k"] == bridge["v3_headroom_k"]
        return {"v1": v1, "v2": v2, "v3": v3, "v1_replayed_matches": True, "bridge": bridge}
    finally:
        db.close()


# ---------------------------------------------------------------------------
# Part 4 Examination (Chapters 16-20): Disputed outcome with two interacting drivers
# ---------------------------------------------------------------------------

def part4_exam_oracle(
    bond_a_gross_k: int = 3400,
    bond_b_gross_k: int = 2200,
    bond_b_stale: bool = False,
    tax_rate_bp: int = 2500,
    base_limit_k: int = 4000,
    grant_limit_k: int = 4500,
    grant_eff_end_min: int = 1005,  # 16:45 UTC (minutes from midnight)
    decision_min: int = 1005,       # 16:45 UTC exact expiry of half-open [16:00, 16:45)
) -> dict:
    """Oracle for Part 4 Exam: two interacting drivers (stale/revised valuation + expiring grant)."""
    active_limit = grant_limit_k if decision_min < grant_eff_end_min else base_limit_k
    grant_active = decision_min < grant_eff_end_min
    tax_mult = F(10000 - tax_rate_bp, 10000)
    a_net = F(bond_a_gross_k) * tax_mult
    if bond_b_stale:
        return {
            "grant_active": grant_active,
            "active_limit_k": active_limit,
            "assessed_loss_k": a_net,
            "breach_on_assessed": a_net >= active_limit,
            "disposition": "BREACH_WITH_UNASSESSED_HOLDS" if a_net >= active_limit else "STALE_UNASSESSED",
        }
    total_net = F(bond_a_gross_k + bond_b_gross_k) * tax_mult
    return {
        "grant_active": grant_active,
        "active_limit_k": active_limit,
        "assessed_loss_k": total_net,
        "headroom_k": F(active_limit) - total_net,
        "breach": total_net >= active_limit,
        "disposition": "BREACH_COMPLETE" if total_net >= active_limit else "GREEN_COMPLETE",
    }


if __name__ == "__main__":
    out = run_alderwood_lifecycle()
    for k in ("v1", "v2", "v3"):
        r = out[k]
        print(f"{k.upper()}: data={r['data_ver']} pol={r['policy_ver']} after_tax={r['after_tax_k']} "
              f"limit={r['limit_k']} headroom={r['headroom_k']} breach={r['breach']} sha={r['payload_sha256'][:12]}")
    print("Bridge:", out["bridge"])
    print("Part 4 Exam Baseline (16:45 expiry + Bond B stale):", part4_exam_oracle(bond_b_stale=True))
    print("Part 4 Exam Restated (16:45 expiry + Bond B fresh):", part4_exam_oracle(bond_b_stale=False))
    print("Part 4 Exam Retest (16:44 grant active + Bond B fresh 2400):",
          part4_exam_oracle(bond_b_gross_k=2400, bond_b_stale=False, decision_min=1004))
