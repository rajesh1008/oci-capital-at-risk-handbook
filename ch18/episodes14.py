"""Chapter 18 executable lab: I2 hysteresis, Pennant display boundary (Investigation 3),
Breakwater acknowledgements, exceptions/reminders, late-arrival bi-temporal replay,
SQLite conflict/transaction atomicity, and North Quay blind transfer.

Preserves Breakwater I1 in lab/joint.py untouched. Pure Python stdlib + SQLite.
"""
from dataclasses import dataclass
from decimal import Decimal, ROUND_HALF_UP, ROUND_HALF_EVEN
from fractions import Fraction as F
from pathlib import Path
import sqlite3

BASE = Path(__file__).resolve().parent


# ---------------------------------------------------------------------------
# 18.2 Breakwater I2: watch (270), breach (>=300), recovery (2 consecutive <280)
# ---------------------------------------------------------------------------

BREAKWATER_AFTERNOON = [
    ("15:50", 270, True),
    ("16:00", 300, False),  # Flood 300 (Slack incomplete at 16:07 -> opens E1)
    ("16:10", 300, True),
    ("16:20", 299, True),
    ("16:30", 300, True),
    ("16:40", 299, True),
    ("16:50", 279, True),
    ("17:00", 280, True),
    ("17:10", 275, True),
    ("17:20", 278, True),
    ("17:30", 300, True),
]


def band_i2(loss_k: int | None, complete: bool, watch: int = 270, breach: int = 300) -> str:
    """Classify a single observation's exposure band without mutating episode history."""
    if loss_k is None:
        return "gap"
    if loss_k >= breach:
        return "breach"
    if not complete:
        return "unresolved"
    if loss_k >= watch:
        return "watch"
    return "normal"


def run_i2(
    series: list[tuple[str, int | None, bool]],
    breach: int = 300,
    recovery: int = 280,
    recovery_inclusive: bool = False,
    required_lows: int = 2,
    watch: int = 270,
) -> dict:
    """Run Breakwater I2 (or an alternate charter) over scheduled observations.

    Each element is (timestamp, loss_k_or_None, is_complete).
    A gap (loss_k is None or not complete while below breach) resets the qualifying low tally.
    """
    active_episode = None
    episode_count = 0
    low_streak = 0
    events = []
    openings = []
    clearings = []

    for ts, loss_k, complete in series:
        band = band_i2(loss_k, complete, watch=watch, breach=breach)
        action = "none"

        if loss_k is None:
            low_streak = 0
            action = "coverage_gap"
        elif loss_k >= breach:
            low_streak = 0
            if active_episode is None:
                episode_count += 1
                active_episode = f"E{episode_count}"
                openings.append((ts, active_episode, loss_k))
                action = f"open:{active_episode}"
            else:
                action = f"persist:{active_episode}"
        else:
            if not complete:
                low_streak = 0
                action = "coverage_incomplete"
            elif active_episode is not None:
                qualifies = (loss_k <= recovery) if recovery_inclusive else (loss_k < recovery)
                if qualifies:
                    low_streak += 1
                    if low_streak >= required_lows:
                        clearings.append((ts, active_episode, loss_k))
                        action = f"clear:{active_episode}"
                        active_episode = None
                        low_streak = 0
                    else:
                        action = f"qualify:{low_streak}/{required_lows}"
                else:
                    low_streak = 0
                    action = "inside_hold"
            else:
                low_streak = 0
                action = "quiet"

        events.append({
            "time": ts,
            "loss_k": loss_k,
            "complete": complete,
            "band": band,
            "episode": active_episode,
            "low_streak": low_streak,
            "action": action,
        })

    return {
        "events": events,
        "openings": openings,
        "clearings": clearings,
        "final_episode": active_episode,
        "episode_count": episode_count,
    }


def run_immediate_reset(series: list[tuple[str, int | None, bool]], breach: int = 300) -> dict:
    """First proposal from 18.2: any complete reading strictly below 300 ends the episode."""
    return run_i2(series, breach=breach, recovery=breach, recovery_inclusive=False, required_lows=1)


# ---------------------------------------------------------------------------
# 18.3 Investigation 3: Pennant three readings printed as five
# ---------------------------------------------------------------------------

PENNANT_DAYS = [
    ("2026-12-07", 4_990_000),
    ("2026-12-08", 5_000_000),
    ("2026-12-09", 5_010_000),
]


def display_millions(euros: int, rounding=ROUND_HALF_UP) -> Decimal:
    """Format whole-euro gross loss to one decimal place in millions."""
    return (Decimal(euros) / Decimal(1_000_000)).quantize(Decimal("0.1"), rounding=rounding)


def evaluate_pennant(
    readings: list[tuple[str, int]] = PENNANT_DAYS,
    level_eur: int = 5_000_000,
    strict: bool = False,
    use_display: bool = False,
    rounding=ROUND_HALF_UP,
) -> dict:
    """Evaluate Pennant inclusive (P5) or strict (P6) limit on raw euros vs displayed millions."""
    active = False
    open_day = None
    rows = []
    for day, loss in readings:
        disp = display_millions(loss, rounding=rounding)
        if use_display:
            lvl_d = (Decimal(level_eur) / Decimal(1_000_000)).quantize(Decimal("0.1"), rounding=rounding)
            crossed = (disp > lvl_d) if strict else (disp >= lvl_d)
        else:
            crossed = (loss > level_eur) if strict else (loss >= level_eur)

        if crossed and not active:
            active = True
            open_day = day
            event = "open"
        elif crossed and active:
            event = "persist"
        else:
            event = "quiet"

        # Exact 97.5% watch check: loss / level >= 97.5% <=> 40 * loss >= 39 * level
        watch_975 = (40 * loss >= 39 * level_eur) if level_eur > 0 else False
        rows.append({
            "day": day,
            "loss_eur": loss,
            "display_m": str(disp),
            "crossed": crossed,
            "event": event,
            "watch_975": watch_975,
        })
    return {"open_day": open_day, "crossed_count": sum(r["crossed"] for r in rows), "rows": rows}


def pennant_preimage_audit(rounding=ROUND_HALF_UP) -> dict:
    """Exhaustively enumerate all 100,000 whole-euro values displaying as 5.0m under round-half-up."""
    lo, hi = 4_950_000, 5_049_999
    if rounding == ROUND_HALF_EVEN:
        # Under round-half-to-even, 4,950,000 rounds to 5.0 (even digit 0) and 5,050,000 also rounds to 5.0!
        hi = 5_050_000
    preimage = [x for x in range(lo, hi + 1) if display_millions(x, rounding=rounding) == Decimal("5.0")]
    inc_false_pos = sum(1 for x in preimage if x < 5_000_000)
    strict_false_neg = sum(1 for x in preimage if x > 5_000_000)
    exact_ties = sum(1 for x in preimage if x == 5_000_000)
    return {
        "rounding": rounding,
        "min_eur": min(preimage),
        "max_eur": max(preimage),
        "total_values": len(preimage),
        "inclusive_false_positives": inc_false_pos,
        "strict_false_negatives": strict_false_neg,
        "exact_ties": exact_ties,
    }


# ---------------------------------------------------------------------------
# 18.4 & 18.5 Breakwater replies, appointments, exceptions, and reminder diary
# ---------------------------------------------------------------------------

@dataclass(frozen=True)
class Notice:
    notice_id: str
    obs_id: int
    version_no: int
    state_name: str
    loss_k: int
    released_min: int  # minutes after 16:00 UTC
    received_min: int


@dataclass(frozen=True)
class Reply:
    reply_id: str
    notice_id: str
    cited_obs: int | None
    cited_ver: int | None
    person: str
    replied_min: int
    due_min: int | None
    explicit_duty: bool


N1 = Notice("N1", 1, 2, "Flood", 300, released_min=8, received_min=9)
N2 = Notice("N2", 1, 3, "Slack", 340, released_min=12, received_min=13)
APPOINTMENTS = {"Mira": (0, 20), "Leo": (20, 120)}  # [start, end) minutes after 16:00 UTC


def evaluate_reply(
    notice: Notice,
    reply: Reply,
    appointments: dict[str, tuple[int, int]] = APPOINTMENTS,
    ack_window: int = 8,
    clock_basis: str = "receipt",
) -> dict:
    """Validate an incoming reply against content, version, appointment interval, and 8-minute SLA.

    clock_basis='receipt' measures ack_window from notice.received_min (inclusive);
    clock_basis='release' measures ack_window from notice.released_min (inclusive).
    """
    if clock_basis not in ("receipt", "release"):
        raise ValueError("clock_basis must be 'receipt' or 'release'")
    if not reply.explicit_duty or reply.due_min is None:
        return {"status": "rejected_content", "reason": "vague or missing duty/due time", "valid": False}
    if reply.cited_obs != notice.obs_id or reply.cited_ver != notice.version_no:
        return {"status": "rejected_version", "reason": "cited observation/version mismatch", "valid": False}
    window = appointments.get(reply.person)
    if window is None or not (window[0] <= reply.replied_min < window[1]):
        return {"status": "rejected_authority", "reason": "outside appointment interval", "valid": False}
    origin = notice.received_min if clock_basis == "receipt" else notice.released_min
    deadline = origin + ack_window
    late_by = max(0, reply.replied_min - deadline)
    return {
        "status": "accepted_on_time" if late_by == 0 else "accepted_late",
        "valid": True,
        "clock_basis": clock_basis,
        "deadline_min": deadline,
        "late_by_min": late_by,
        "due_min": reply.due_min,
    }


def evaluate_reminder_diary(
    due_min: int,
    scan_min: int,
    completed_min: int | None = None,
    exception_eff: tuple[int, int] | None = None,
    exception_accepted_min: int | None = None,
    grace_min: int = 5,
) -> dict:
    """Compute historical reminder obligation vs current outward dispatch at scan_min.

    - Without an active accepted exception, first reminder is due at due_min + grace_min.
    - With an exception accepted BEFORE or AT the obligation time and covering due_min,
      the reminder moves to exception_eff[1] (the expiry instant).
    - A completion accepted at or before the obligation instant (inclusive tie) retires it.
    - A late exception accepted AFTER the obligation instant cannot erase the historical miss.
    """
    base_reminder = due_min + grace_min
    effective_reminder = base_reminder
    exception_applied = False
    late_exception_rejected = False

    if exception_eff is not None and exception_accepted_min is not None:
        eff_start, eff_end = exception_eff
        if eff_start <= due_min < eff_end:
            if exception_accepted_min <= base_reminder:
                effective_reminder = eff_end
                exception_applied = True
            else:
                late_exception_rejected = True

    # Did the obligation trigger before completion?
    retired_in_time = (completed_min is not None) and (completed_min <= effective_reminder)
    historical_miss = (scan_min >= effective_reminder) and (not retired_in_time)
    # Should a new chase still be dispatched RIGHT NOW at scan_min?
    completed_by_scan = (completed_min is not None) and (completed_min <= scan_min)
    send_now = historical_miss and (not completed_by_scan)

    return {
        "base_reminder_min": base_reminder,
        "effective_reminder_min": effective_reminder,
        "exception_applied": exception_applied,
        "late_exception_rejected": late_exception_rejected,
        "retired_in_time": retired_in_time,
        "historical_miss": historical_miss,
        "send_now": send_now,
    }


# ---------------------------------------------------------------------------
# 18.6 & 18.7 Bi-temporal late arrival + SQLite conflict & transaction tests
# ---------------------------------------------------------------------------

def replay_bitemporal_late_low() -> dict:
    """Compare real-time (17:10 omitted at decision time) vs post-17:35 event-time view."""
    realtime_series = [row if row[0] != "17:10" else ("17:10", None, False) for row in BREAKWATER_AFTERNOON]
    realtime = run_i2(realtime_series)
    event_time = run_i2(BREAKWATER_AFTERNOON)
    return {
        "realtime_at_1730": realtime["events"][-1],
        "event_time_after_1735": event_time["events"][-1],
        "realtime_openings": realtime["openings"],
        "event_time_openings": event_time["openings"],
        "preserved_original_notice_count": len(realtime["openings"]),
        "analytical_divergence_note": (
            "17:30 remained inside E1 in real time because 17:10 was absent; "
            "admitting 17:10=275 at 17:35 shows event-time clearing at 17:20 "
            "without erasing the original 17:30 operational record."
        ),
    }


def sqlite_conflict_and_atomicity_demo() -> dict:
    """Demonstrate live SQLite behaviour:
    1. INSERT OR IGNORE silently hides a conflicting payload for (obs_id=1, version_no=2).
    2. Strict PRIMARY KEY + explicit BEGIN IMMEDIATE / ROLLBACK preserves multi-table atomicity.
    """
    ddl = (BASE / "episodes14.sql").read_text().split("-- query")[0]

    # Case A: Defective INSERT OR IGNORE swallows conflicting amount 301 on (1, 2)
    db_bad = sqlite3.connect(":memory:")
    db_bad.executescript(ddl)
    db_bad.execute(
        "INSERT INTO observation_version VALUES (1, 2, '16:00', 300, 'Flood', 0, '16:07')"
    )
    # Conflicting payload (301 instead of 300) using OR IGNORE -> zero exception, row silently dropped!
    cur = db_bad.execute(
        "INSERT OR IGNORE INTO observation_version VALUES (1, 2, '16:00', 301, 'Flood', 0, '16:09')"
    )
    ignored_rowcount = cur.rowcount
    bad_rows = db_bad.execute("SELECT obs_id, version_no, loss_k FROM observation_version").fetchall()
    db_bad.close()

    # Case B: Controlled BEGIN IMMEDIATE + rollback on mid-transaction failure
    db_good = sqlite3.connect(":memory:", isolation_level=None)
    db_good.execute("PRAGMA foreign_keys=ON")
    db_good.executescript(ddl)

    # First commit succeeds atomically: observation + episode + opening notice
    db_good.execute("BEGIN IMMEDIATE")
    db_good.execute("INSERT INTO observation_version VALUES (1, 2, '16:00', 300, 'Flood', 0, '16:07')")
    db_good.execute("INSERT INTO delivery_log VALUES ('D1', 1, 2, 300, 'Flood', 0, '16:07', 'accepted')")
    db_good.execute("INSERT INTO episode VALUES ('E1', 'I2', 1, 2, '16:07', 'open', NULL)")
    db_good.execute("INSERT INTO outward_notice VALUES ('N1', 'E1', 'open', 1, 2, '16:08', 'E1:open:1:2')")
    db_good.execute("COMMIT")

    # Second transaction tries to insert observation (1,3) AND a duplicate idempotency_key notice -> fails & rolls back BOTH
    rollback_triggered = False
    try:
        db_good.execute("BEGIN IMMEDIATE")
        db_good.execute("INSERT INTO observation_version VALUES (1, 3, '16:00', 340, 'Slack', 1, '16:11')")
        # Simulate duplicate/corrupted outward notice key mid-transaction
        db_good.execute("INSERT INTO outward_notice VALUES ('N2_BAD', 'E1', 'amend', 1, 3, '16:12', 'E1:open:1:2')")
        db_good.execute("COMMIT")
    except sqlite3.IntegrityError:
        db_good.execute("ROLLBACK")
        rollback_triggered = True

    good_obs_after_rollback = db_good.execute("SELECT obs_id, version_no, loss_k FROM observation_version").fetchall()
    good_notices_after_rollback = db_good.execute("SELECT notice_id FROM outward_notice").fetchall()
    db_good.close()

    return {
        "ignore_swallowed_conflict_rowcount": ignored_rowcount,
        "ignore_stored_rows": bad_rows,
        "rollback_triggered": rollback_triggered,
        "obs_after_rollback": good_obs_after_rollback,
        "notices_after_rollback": good_notices_after_rollback,
    }


# ---------------------------------------------------------------------------
# 18.9 Blind transfer: North Quay (daily close, EUR thousands, 3-day <90% recovery)
# ---------------------------------------------------------------------------

NORTH_QUAY_DAYS = [
    ("2026-12-01", 880, True),
    ("2026-12-02", 1000, True),   # inclusive breach at 1,000 -> opens NQ-E1
    ("2026-12-03", 899, True),    # day 1 < 900
    ("2026-12-04", 850, True),    # day 2 < 900
    ("2026-12-05", 900, True),    # equality at 900 breaks strict <900 streak!
    ("2026-12-06", 895, True),    # day 1 < 900
    ("2026-12-07", None, False),  # missing close breaks streak!
    ("2026-12-08", 870, True),    # day 1 < 900
    ("2026-12-09", 885, True),    # day 2 < 900
    ("2026-12-10", 890, True),    # day 3 < 900 -> clears NQ-E1
    ("2026-12-11", 1000, True),   # opens NQ-E2
]


def run_north_quay(series=NORTH_QUAY_DAYS) -> dict:
    return run_i2(series, breach=1000, recovery=900, recovery_inclusive=False, required_lows=3, watch=900)


if __name__ == "__main__":
    print("=== 18.2 Breakwater I2 ===")
    i2 = run_i2(BREAKWATER_AFTERNOON)
    imm = run_immediate_reset(BREAKWATER_AFTERNOON)
    gap = run_i2([r if r[0] != "17:10" else ("17:10", None, False) for r in BREAKWATER_AFTERNOON])
    inc = run_i2(BREAKWATER_AFTERNOON, recovery_inclusive=True)
    print("I2 openings:", i2["openings"], "clearings:", i2["clearings"])
    print("Immediate openings:", imm["openings"], "clearings:", imm["clearings"])
    print("Gap 17:10 openings:", gap["openings"], "clearings:", gap["clearings"])
    print("Inclusive <=280 openings:", inc["openings"], "clearings:", inc["clearings"])

    print("\n=== 18.3 Pennant Investigation 3 ===")
    for label, kwargs in [
        ("P5 raw inclusive", dict(strict=False, use_display=False)),
        ("P6 raw strict", dict(strict=True, use_display=False)),
        ("Defective display inclusive", dict(strict=False, use_display=True)),
        ("Defective display strict", dict(strict=True, use_display=True)),
    ]:
        res = evaluate_pennant(**kwargs)
        print(label, "open:", res["open_day"], "crossed:", res["crossed_count"])
    print("Preimage HALF_UP:", pennant_preimage_audit(ROUND_HALF_UP))
    print("Preimage HALF_EVEN:", pennant_preimage_audit(ROUND_HALF_EVEN))

    print("\n=== 18.4 & 18.5 Breakwater Replies & Exceptions ===")
    replies = [
        ("Mira N1 16:14", N1, Reply("R1", "N1", 1, 2, "Mira", 14, 40, True)),
        ("Vague 16:18", N2, Reply("R2", "N2", 1, 3, "Mira", 18, None, False)),
        ("Mira 16:20 expired appt", N2, Reply("R3", "N2", 1, 3, "Mira", 20, 45, True)),
        ("Leo N2 16:21 late", N2, Reply("R4", "N2", 1, 3, "Leo", 21, 45, True)),
    ]
    for name, n, rep in replies:
        print(name, evaluate_reply(n, rep))
    print("N1 with X4 [40,55) at 16:54:", evaluate_reminder_diary(40, 54, exception_eff=(40, 55), exception_accepted_min=35))
    print("N1 with X4 [40,55) completed at 16:55 tie:", evaluate_reminder_diary(40, 58, completed_min=55, exception_eff=(40, 55), exception_accepted_min=35))
    print("N1 late ext accepted 16:57, completed 16:56, scan 16:58:", evaluate_reminder_diary(40, 58, completed_min=56, exception_eff=(40, 65), exception_accepted_min=57))
    print("N2 no exception at 16:50:", evaluate_reminder_diary(45, 50))

    print("\n=== 18.6 & 18.7 Bi-temporal & SQLite ===")
    print(replay_bitemporal_late_low())
    print(sqlite_conflict_and_atomicity_demo())

    print("\n=== 18.9 North Quay Transfer ===")
    nq = run_north_quay()
    print("North Quay openings:", nq["openings"], "clearings:", nq["clearings"])
