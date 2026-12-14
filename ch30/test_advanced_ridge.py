import unittest
from fractions import Fraction as F


class TestAdvancedRidgeCase(unittest.TestCase):
    """Verify both row-oriented and asset-oriented minimax formulations of (-8,+3)/(+1,-7)."""

    def test_scenario_row_advanced_oracle(self):
        # Canonical lab/advanced_oracle.py convention: rows are scenarios ('up', 'down'), cols are assets (A, B)
        pnl = {"up": (F(-8), F(3)), "down": (F(1), F(-7))}
        worst_joint = max(max(F(0), -sum(row)) for row in pnl.values())
        combined_separate = sum(max(F(0), -min(col)) for col in zip(*pnl.values()))
        self.assertEqual(worst_joint, F(6))
        self.assertEqual(combined_separate, F(15))

        # Selling x_B of Asset B (keeping q_B = 1 - x_B, q_A = 1):
        # up loss = 8 - 3*q_B; down loss = 7*q_B - 1 -> equate: 10*q_B = 9 -> q_B* = 9/10, x_B* = 1/10
        q_b_star = F(9, 10)
        up_loss = F(8) - F(3) * q_b_star
        down_loss = F(7) * q_b_star - F(1)
        self.assertEqual(up_loss, F(53, 10))
        self.assertEqual(down_loss, F(53, 10))

    def test_asset_row_minimax_disposal_ridge(self):
        # Asset-oriented disposal ridge: Asset A = (-8, +3), Asset B = (+1, -7) across States 1 and 2
        # Baseline (q_A=1, q_B=1): State 1 loss = 7, State 2 loss = 4 -> baseline OCAR = 7
        def state_losses(q_a, q_b=F(1)):
            s1 = max(F(0), -(F(-8) * q_a + F(1) * q_b))
            s2 = max(F(0), -(F(3) * q_a + F(-7) * q_b))
            return s1, s2

        self.assertEqual(state_losses(F(1)), (F(7), F(4)))

        # Equating State 1 (8*q_A - 1) and State 2 (7 - 3*q_A) -> 11*q_A = 8 -> q_A* = 8/11, x_A* = 3/11
        q_a_star = F(8, 11)
        x_a_star = F(1) - q_a_star
        self.assertEqual(x_a_star, F(3, 11))
        s1_star, s2_star = state_losses(q_a_star)
        self.assertEqual(s1_star, F(53, 11))
        self.assertEqual(s2_star, F(53, 11))
        self.assertAlmostEqual(float(s1_star), 4.8181818182, places=6)

        # Selling more than 3/11 strictly worsens worst-case loss (State 2 dominates)
        for q_a_test in [F(0), F(5, 11), F(7, 11), F(9, 11), F(1)]:
            self.assertGreater(max(state_losses(q_a_test)), F(53, 11))


if __name__ == "__main__":
    unittest.main()
