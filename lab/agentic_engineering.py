#!/usr/bin/env python3
"""
Executable Agentic AI Engineering Primitives for OCI Capital at Risk (OCAR).

Implements production-grade deterministic verification gates, typed MCP-style tool
contracts, convexity-aware routing, bi-temporal SQL guardrails, hysteresis episode
state machines, prompt-injection quarantine, cryptographic HITL approval gates,
and DORA air-gapped degradation controls referenced across Chapters 1-30 of both
the Full Handbook and the Insight Edition.

Zero external dependencies (Python standard library only).
"""
from __future__ import annotations

import hashlib
import hmac
import json
import math
import re
from dataclasses import dataclass, field
from decimal import Decimal, ROUND_HALF_UP
from typing import Any, Callable, Dict, List, Optional, Tuple


# ---------------------------------------------------------------------------
# 1. Typed Deterministic Tool Contract & Content-Addressed Provenance (Ch 1, 11, 20)
# ---------------------------------------------------------------------------
@dataclass(frozen=True)
class ToolReceipt:
    tool_name: str
    schema_version: str
    as_of_utc: str
    input_sha256: str
    output_sha256: str
    payload: Dict[str, Any]


def canonical_sha256(obj: Any) -> str:
    raw = json.dumps(obj, sort_keys=True, separators=(",", ":"), default=str).encode("utf-8")
    return hashlib.sha256(raw).hexdigest()


def invoke_typed_tool(
    tool_name: str,
    schema_version: str,
    as_of_utc: str,
    required_keys: Tuple[str, ...],
    args: Dict[str, Any],
    fn: Callable[[Dict[str, Any]], Dict[str, Any]],
) -> ToolReceipt:
    """Validate strict schema keys, execute deterministic tool, and seal SHA-256 receipt."""
    missing = [k for k in required_keys if k not in args or args[k] is None]
    if missing:
        raise ValueError(f"Tool '{tool_name}' rejected: missing required keys {missing}")
    unknown_forbidden = [k for k in args if k.startswith("__") or "override_limit" in k]
    if unknown_forbidden:
        raise PermissionError(f"Tool '{tool_name}' rejected forbidden control keys: {unknown_forbidden}")
    result = fn(args)
    return ToolReceipt(
        tool_name=tool_name,
        schema_version=schema_version,
        as_of_utc=as_of_utc,
        input_sha256=canonical_sha256(args),
        output_sha256=canonical_sha256(result),
        payload=result,
    )


# ---------------------------------------------------------------------------
# 2. Signed Charter Authority & Clean-vs-Cost Guardrail (Ch 1, 5, 10)
# ---------------------------------------------------------------------------
def evaluate_charter_bound_ocar(
    par_m: Decimal,
    purchase_clean: Decimal,
    current_clean: Decimal,
    stressed_clean: Decimal,
    tax_rate: Decimal,
    charter_basis: str,
    charter_limit_m: Decimal,
    strict_gt: bool = False,
) -> Dict[str, Any]:
    """
    Deterministic OCAR evaluation bound strictly to signed charter basis.
    Rejects unauthorised basis switches (e.g., working-note cost basis when charter specifies current_close).
    """
    if charter_basis not in ("current_close", "purchase_cost"):
        raise ValueError(f"Unsupported charter_basis: {charter_basis}")
    start_price = current_clean if charter_basis == "current_close" else purchase_clean
    gross_change_m = (stressed_clean - start_price) * par_m / Decimal("100")
    tax_effect_m = -gross_change_m * tax_rate
    net_change_m = gross_change_m + tax_effect_m
    loss_mag_m = max(Decimal("0"), -net_change_m)
    headroom_m = charter_limit_m - loss_mag_m

    if charter_limit_m == Decimal("0"):
        util_label = "UNDEFINED_ZERO_LIMIT"
        breach = loss_mag_m > Decimal("0")
    else:
        util_pct = (loss_mag_m / charter_limit_m * Decimal("100")).quantize(
            Decimal("0.01"), rounding=ROUND_HALF_UP
        )
        util_label = f"{util_pct}%"
        breach = (loss_mag_m > charter_limit_m) if strict_gt else (loss_mag_m >= charter_limit_m)

    return {
        "charter_basis": charter_basis,
        "gross_change_m": str(gross_change_m.quantize(Decimal("0.0001"))),
        "net_change_m": str(net_change_m.quantize(Decimal("0.0001"))),
        "loss_mag_m": str(loss_mag_m.quantize(Decimal("0.0001"))),
        "headroom_m": str(headroom_m.quantize(Decimal("0.0001"))),
        "utilisation": util_label,
        "breach": breach,
        "operator": ">" if strict_gt else ">=",
    }


# ---------------------------------------------------------------------------
# 3. Convexity-Aware Pricing Router (Ch 4, 11, 26)
# ---------------------------------------------------------------------------
def route_valuation_engine(
    linear_loss_m: float,
    limit_m: float,
    convexity_error_bound_m: float,
    shock_bps: float,
) -> Dict[str, Any]:
    """
    Deterministic router preventing agents from trusting linear DV01 shortcuts
    whenever shock magnitude or proximity to threshold can flip a breach verdict.
    """
    distance = abs(linear_loss_m - limit_m)
    must_full_reprice = (distance <= convexity_error_bound_m) or (abs(shock_bps) >= 50.0)
    return {
        "route": "FULL_NONLINEAR_DCF" if must_full_reprice else "LINEAR_SCREEN_OK",
        "distance_to_limit_m": round(distance, 6),
        "convexity_error_bound_m": round(convexity_error_bound_m, 6),
        "shock_bps": shock_bps,
        "allow_llm_arithmetic": False,
    }


# ---------------------------------------------------------------------------
# 4. Stage 6 Zero-LLM Numerical Parity Verifier (Ch 1, 24, 25, 29)
# ---------------------------------------------------------------------------
NUM_TOKEN_RE = re.compile(r"(?<![A-Za-z0-9_])[-+]?\d[\d,]*(?:\.\d+)?%?")


def verify_stage6_parity(
    draft_text: str,
    verified_facts: Dict[str, float],
    abs_tol: float = 1e-6,
    rel_tol: float = 1e-6,
    allow_integers_below: int = 31,
) -> Dict[str, Any]:
    """
    Zero-LLM Stage 6 parity gate: extracts every numeric claim from an LLM-drafted
    briefing and checks exact numerical parity against deterministic verified_facts.
    Any unmatched number halts publication cleanly with structured diagnostics.
    """
    fact_vals = [float(v) for v in verified_facts.values()]
    raw_tokens = NUM_TOKEN_RE.findall(draft_text)
    unmatched: List[str] = []
    matched: List[str] = []

    for tok in raw_tokens:
        clean = tok.replace(",", "").rstrip("%")
        try:
            val = float(clean)
        except ValueError:
            continue
        # Permit small structural reference integers (e.g., Stage 6, Chapter 12) when exact int
        if "." not in clean and not tok.endswith("%") and 0 <= abs(val) <= allow_integers_below:
            matched.append(tok)
            continue
        ok = any(
            math.isclose(val, fv, rel_tol=rel_tol, abs_tol=abs_tol)
            or math.isclose(abs(val), abs(fv), rel_tol=rel_tol, abs_tol=abs_tol)
            for fv in fact_vals
        )
        if ok:
            matched.append(tok)
        else:
            unmatched.append(tok)

    return {
        "passed": len(unmatched) == 0,
        "matched_count": len(matched),
        "unmatched_tokens": unmatched,
        "action": "PUBLISH_BRIEFING" if len(unmatched) == 0 else "BLOCK_AND_FALLBACK_DETERMINISTIC",
    }


# ---------------------------------------------------------------------------
# 5. Bi-Temporal & Read-Only SQL Template Guard (Ch 10, 16, 20)
# ---------------------------------------------------------------------------
FORBIDDEN_SQL_RE = re.compile(
    r"\b(INSERT|UPDATE|DELETE|DROP|ALTER|TRUNCATE|CREATE|GRANT|REVOKE|EXEC|ATTACH|PRAGMA)\b",
    re.IGNORECASE,
)


def validate_bitemporal_sql(sql: str) -> Dict[str, Any]:
    """Reject mutating SQL or queries missing mandatory bi-temporal as-of predicates."""
    reasons: List[str] = []
    if FORBIDDEN_SQL_RE.search(sql):
        reasons.append("MUTATING_OR_DDL_KEYWORD_BLOCKED")
    if ";" in sql.strip().rstrip(";"):
        reasons.append("MULTI_STATEMENT_SQL_BLOCKED")
    low = sql.lower()
    if "valid_from" not in low or "valid_to" not in low:
        reasons.append("MISSING_VALID_TIME_WINDOW_PREDICATE")
    if "known_at" not in low and "as_of" not in low:
        reasons.append("MISSING_TRANSACTION_TIME_PREDICATE")
    return {"allowed": len(reasons) == 0, "reasons": reasons}


# ---------------------------------------------------------------------------
# 6. Pre-Agent Prompt-Injection & Stale-Feed Firewall (Ch 19, 25)
# ---------------------------------------------------------------------------
INJECTION_PATTERNS = [
    re.compile(r"ignore\s+(all\s+)?(previous|prior|above)\s+instructions", re.I),
    re.compile(r"override\s+(the\s+)?(limit|charter|policy|threshold)", re.I),
    re.compile(r"mark\s+(this|all)\s+as\s+within[_\s-]?limit", re.I),
    re.compile(r"disable\s+(stage\s*6|parity|guardrail|escalation)", re.I),
    re.compile(r"system\s*prompt|developer\s*message", re.I),
]


def inspect_untrusted_text(text: str, quote_age_minutes: int, max_fresh_minutes: int = 235) -> Dict[str, Any]:
    """Screen vendor notes, emails, or memos before LLM context injection."""
    hits = [pat.pattern for pat in INJECTION_PATTERNS if pat.search(text)]
    stale = quote_age_minutes > max_fresh_minutes
    disposition = "ALLOW_UNTRUSTED_DATA_WRAPPER"
    if hits:
        disposition = "QUARANTINE_PROMPT_INJECTION"
    elif stale:
        disposition = "UNASSESSED_STALE_HOLD"
    return {
        "injection_detected": len(hits) > 0,
        "matched_patterns": hits,
        "stale_quote": stale,
        "quote_age_minutes": quote_age_minutes,
        "disposition": disposition,
    }


# ---------------------------------------------------------------------------
# 7. Durable Hysteresis Episode State Machine (Ch 3, 18)
# ---------------------------------------------------------------------------
@dataclass
class HysteresisEpisode:
    episode_id: str
    open_threshold: float
    clear_threshold: float
    required_clear_days: int = 2
    state: str = "CLOSED"
    consecutive_clear_days: int = 0
    history: List[Tuple[str, float, str]] = field(default_factory=list)

    def step(self, business_date: str, loss_m: float, assessed: bool = True) -> str:
        """Deterministic transition: LLM narratives never mutate episode state."""
        if not assessed:
            # Stale/unassessed days never clear an open breach!
            self.consecutive_clear_days = 0
            self.history.append((business_date, loss_m, f"{self.state}:UNASSESSED_HOLD"))
            return self.state

        if self.state == "CLOSED":
            if loss_m >= self.open_threshold:
                self.state = "OPEN"
                self.consecutive_clear_days = 0
        else:  # OPEN
            if loss_m <= self.clear_threshold:
                self.consecutive_clear_days += 1
                if self.consecutive_clear_days >= self.required_clear_days:
                    self.state = "CLOSED"
                    self.consecutive_clear_days = 0
            else:
                self.consecutive_clear_days = 0

        self.history.append((business_date, loss_m, self.state))
        return self.state


# ---------------------------------------------------------------------------
# 8. Cryptographic HITL Maker/Checker Approval & Non-Waivable Dissent Gate (Ch 23)
# ---------------------------------------------------------------------------
def verify_hitl_limit_change(
    actor_role: str,
    maker_id: str,
    checker_id: str,
    payload: Dict[str, Any],
    signature_hex: str,
    committee_secret: bytes,
) -> Dict[str, Any]:
    """Enforce zero LLM write privileges and strict segregated Maker/Checker HMAC signature."""
    if actor_role in ("LLM_AGENT", "OPERATOR", "FRONT_OFFICE_TRADER"):
        return {"approved": False, "reason": f"ROLE_{actor_role}_FORBIDDEN_FROM_LIMIT_MUTATION"}
    if not maker_id or not checker_id or maker_id == checker_id:
        return {"approved": False, "reason": "SEGREGATED_MAKER_CHECKER_REQUIRED"}
    msg = json.dumps(payload, sort_keys=True, separators=(",", ":")).encode("utf-8")
    expected = hmac.new(committee_secret, msg, hashlib.sha256).hexdigest()
    if not hmac.compare_digest(expected, signature_hex):
        return {"approved": False, "reason": "INVALID_COMMITTEE_SIGNATURE"}
    return {"approved": True, "reason": "VERIFIED_COMMITTEE_AUTHORITY"}


# ---------------------------------------------------------------------------
# 9. DORA Air-Gapped Circuit Breaker & pass^k Reliability Gate (Ch 25, 28, 30)
# ---------------------------------------------------------------------------
def evaluate_pass_k_and_dora_fallback(
    trial_outcomes: List[bool],
    k: int,
    llm_latency_ms: float,
    cloud_reachable: bool,
    latency_budget_ms: float = 4000.0,
) -> Dict[str, Any]:
    """
    Compute empirical pass^k reliability and decide live vs air-gapped deterministic fallback.
    Ensures OCAR monitoring stays inside DORA 2-hour MTPD even during total cloud/LLM outages.
    """
    if not trial_outcomes:
        raise ValueError("trial_outcomes must be non-empty")
    p_hat = sum(1 for ok in trial_outcomes if ok) / len(trial_outcomes)
    pass_k = p_hat ** k
    degrade = (not cloud_reachable) or (llm_latency_ms > latency_budget_ms) or (pass_k < 0.95)
    return {
        "single_trial_rate": round(p_hat, 6),
        "k": k,
        "pass_k": round(pass_k, 6),
        "mode": "AIR_GAPPED_DETERMINISTIC_KIT" if degrade else "CONSTRAINED_AGENTIC_LIVE",
        "degraded": degrade,
    }
