from fractions import Fraction as F

pnl = {"up": (-8, 3), "down": (1, -7)}
worst_joint = max(max(0, -sum(row)) for row in pnl.values())
combined_separate = sum(max(0, -min(col)) for col in zip(*pnl.values()))
assert (worst_joint, combined_separate) == (6, 15)
for tax, expected_breach in [(F(1, 4), False), (F(0), True)]:
    loss = worst_joint * (1 - tax)
    breach = loss >= 5
    assert breach == expected_breach
    ratio_change_bp = 10000 * ((120 - loss) / 1000 - F(120, 1000))
    print(f"Loss {float(loss):.2f}m, breach {breach}, assumed capital impact {float(ratio_change_bp):.0f} bp")
