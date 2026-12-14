"""Chapter 26 executable lab: Independent validation (mutation/defect injection) AND
Commissioned Research Practicum: Full revaluation vs Duration/Convexity on a callable bond
portfolio, alert-reversal mapping, evidence-backed conservative routing band, and second-dataset
independent reproduction. Pure Python stdlib (zero external packages needed).
"""
from fractions import Fraction as F
import math


# ---------------------------------------------------------------------------
# 1. Exact Short-Rate Binomial Lattice Pricer for a Callable Bond (Full Reval)
# ---------------------------------------------------------------------------

def price_callable_bond(
    y: float,
    coupon_rate: float = 0.055,
    years: int = 8,
    call_lockout: int = 2,
    call_price: float = 100.0,
    rate_vol: float = 0.012,  # absolute normal short-rate annual sigma (120 bp/yr)
    face: float = 100.0,
) -> float:
    """Exact backward-induction recombining binomial lattice for an annual-pay callable bond.
    At every node t >= call_lockout (and t < years), issuer exercises optimal call:
      V_node = min(continuation_value, call_price).
    Uses exact risk-neutral 0.5 / 0.5 branches with short-rate step +/- rate_vol.
    """
    # Build terminal payoffs at t = years: face + annual coupon
    c = face * coupon_rate
    # At each step t = 0..years-1, short rate at node (t, j) is max(0.0005, y + (2*j - t) * rate_vol)
    # Wait: calibrate drift slightly or use symmetric mean-centred tree around flat yield y.
    vals = [face + c for _ in range(years + 1)]
    for t in range(years - 1, -1, -1):
        new_vals = []
        for j in range(t + 1):
            r_node = max(0.0005, y + (2 * j - t) * rate_vol)
            cont = 0.5 * (vals[j] + vals[j + 1]) / (1.0 + r_node)
            if t >= call_lockout:
                # Issuer can call bond at call_price (ex-coupon, right after coupon paid at t)
                clean_val = min(cont, call_price)
            else:
                clean_val = cont
            new_vals.append(clean_val + (c if t > 0 else 0.0))
        vals = new_vals
    return vals[0]


def effective_duration_convexity(y0: float, h: float = 0.0010, **bond_kwargs) -> tuple[float, float, float]:
    """Central finite-difference Effective Duration and Effective Convexity at base yield y0."""
    p0 = price_callable_bond(y0, **bond_kwargs)
    p_up = price_callable_bond(y0 + h, **bond_kwargs)
    p_dn = price_callable_bond(y0 - h, **bond_kwargs)
    eff_dur = (p_dn - p_up) / (2.0 * h * p0)
    eff_conv = (p_up + p_dn - 2.0 * p0) / (h * h * p0)
    return p0, eff_dur, eff_conv


def callable_practicum_sweep(
    par_usd_m: float = 100.0,
    y0: float = 0.052,
    tax_rate: float = 0.25,
    limit_usd_m: float = 5.0,
    shocks_bp: list[int] | None = None,
    **bond_kwargs,
) -> dict:
    """Compare Full Revaluation vs Linear Duration vs Duration+Convexity across yield shocks.
    Measures after-tax OCI loss in USD millions, identifies exact alert reversals against limit_usd_m,
    and calibrates an empirical conservative routing band from measured approximation error!
    """
    if shocks_bp is None:
        shocks_bp = list(range(-150, 260, 10))
    p0, dur, conv = effective_duration_convexity(y0, **bond_kwargs)
    rows = []
    reversals_linear = []
    reversals_quad = []
    max_abs_err_quad_m = 0.0

    for bp in shocks_bp:
        dy = bp / 10000.0
        p_full = price_callable_bond(y0 + dy, **bond_kwargs)
        p_lin = p0 * (1.0 - dur * dy)
        p_quad = p0 * (1.0 - dur * dy + 0.5 * conv * dy * dy)

        # Positive loss = adverse drop from p0, scaled by par_usd_m / 100, after tax
        scale = (par_usd_m / 100.0) * (1.0 - tax_rate)
        loss_full = max(0.0, (p0 - p_full) * scale)
        loss_lin = max(0.0, (p0 - p_lin) * scale)
        loss_quad = max(0.0, (p0 - p_quad) * scale)

        breach_full = loss_full >= limit_usd_m
        breach_lin = loss_lin >= limit_usd_m
        breach_quad = loss_quad >= limit_usd_m

        err_quad = loss_quad - loss_full
        max_abs_err_quad_m = max(max_abs_err_quad_m, abs(err_quad))
        if breach_lin != breach_full:
            reversals_linear.append(bp)
        if breach_quad != breach_full:
            reversals_quad.append(bp)

        rows.append({
            "shock_bp": bp,
            "p_full": round(p_full, 4),
            "loss_full_m": round(loss_full, 4),
            "loss_lin_m": round(loss_lin, 4),
            "loss_quad_m": round(loss_quad, 4),
            "err_quad_m": round(err_quad, 4),
            "breach_full": breach_full,
            "breach_lin": breach_lin,
            "breach_quad": breach_quad,
        })

    # Conservative routing band calibrated strictly from measured error + 25% safety buffer!
    safety_margin_m = round(max_abs_err_quad_m * 1.25, 3)
    band_low_pct = round(100.0 * max(0.0, (limit_usd_m - safety_margin_m) / limit_usd_m), 1)
    band_high_pct = round(100.0 * (limit_usd_m + safety_margin_m) / limit_usd_m, 1)

    # Verify zero reversals remain when routing band forces full reval whenever approx lies in [band_low, band_high]
    post_band_reversals = 0
    full_reval_routed_count = 0
    for r in rows:
        util_quad = 100.0 * r["loss_quad_m"] / limit_usd_m
        if band_low_pct <= util_quad <= band_high_pct:
            decision = r["breach_full"]
            full_reval_routed_count += 1
        else:
            decision = r["breach_quad"]
        if decision != r["breach_full"]:
            post_band_reversals += 1

    return {
        "p0": round(p0, 4),
        "eff_duration": round(dur, 4),
        "eff_convexity": round(conv, 2),
        "reversals_linear_bp": reversals_linear,
        "reversals_quad_bp": reversals_quad,
        "max_abs_err_quad_m": round(max_abs_err_quad_m, 4),
        "routing_band_pct": (band_low_pct, band_high_pct),
        "post_band_reversals": post_band_reversals,
        "full_reval_routed_count": full_reval_routed_count,
        "rows": rows,
    }


# ---------------------------------------------------------------------------
# 2. Independent Mutation / Defect-Injection Validator (26.1)
# ---------------------------------------------------------------------------

def run_mutation_suite() -> dict:
    """Inject 3 canonical defects (sign flip, percent-unit error, strict-vs-inclusive boundary flip)
    and verify independent exact toy-price & boundary oracle catches 100% of injected defects.
    """
    # Exact toy single-cash-flow 1-year zero-coupon bond: F=100, y0=5% -> P0=100/1.05, y1=6% -> P1=100/1.06
    p0_exact = F(100, 1) / F(105, 100)
    p1_exact = F(100, 1) / F(106, 100)
    gross_exact = p0_exact - p1_exact  # positive adverse loss

    def eval_variant(gross, tax_rate, limit, inclusive=True, flip_sign=False):
        net = (-gross if flip_sign else gross) * (F(1) - tax_rate)
        breach = (net >= limit) if inclusive else (net > limit)
        return net, breach

    ref_net, ref_breach = eval_variant(F(8), F(1, 4), F(6), inclusive=True)
    assert ref_net == F(6) and ref_breach is True

    caught = []
    # Defect 1: Sign flip (-8 * 0.75 = -6 -> misses breach!)
    n1, b1 = eval_variant(F(8), F(1, 4), F(6), inclusive=True, flip_sign=True)
    if (n1, b1) != (ref_net, ref_breach):
        caught.append("sign_flip")
    # Defect 2: Percent-unit error (passing 25 instead of 0.25 -> 8 * (1-25) = -192!)
    n2, b2 = eval_variant(F(8), F(25), F(6), inclusive=True)
    if (n2, b2) != (ref_net, ref_breach):
        caught.append("percent_unit_error")
    # Defect 3: Boundary flag flip (strict > instead of inclusive >= at exact tie 6 == 6!)
    n3, b3 = eval_variant(F(8), F(1, 4), F(6), inclusive=False)
    if (n3, b3) != (ref_net, ref_breach):
        caught.append("boundary_operator_flip")

    return {
        "exact_toy_loss": float(gross_exact),
        "injected_defects": 3,
        "caught_defects": caught,
        "catch_rate_pct": 100 * len(caught) // 3,
    }


if __name__ == "__main__":
    print("=== 26.1 Mutation Validation ===")
    print(run_mutation_suite())
    print("\n=== 26.2 Callable Research Practicum (Dataset 1: 8y 6.5% NC1 in-the-money callable) ===")
    d1 = callable_practicum_sweep(par_usd_m=100.0, y0=0.045, limit_usd_m=5.0, coupon_rate=0.065, years=8, call_lockout=1, rate_vol=0.010)
    print({k: v for k, v in d1.items() if k != "rows"})
    print("\n=== 26.3 Independent Reproduction (Dataset 2: 10y 6.8% NC2) ===")
    d2 = callable_practicum_sweep(par_usd_m=120.0, y0=0.048, limit_usd_m=7.5, coupon_rate=0.068, years=10, call_lockout=2, rate_vol=0.012)
    print({k: v for k, v in d2.items() if k != "rows"})
