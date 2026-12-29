"""Unit tests for simulate_loss.py, including a hand-worked verification case."""
from __future__ import annotations

import math
import unittest

import pandas as pd

from simulate_loss import (
    BUDGET_INR,
    Z_95,
    analytical_expected_loss,
    combined_chance,
    lognormal_params,
    optimize_measures,
    simulate_years,
)


class SimulationTests(unittest.TestCase):
    def test_hand_worked_single_risk_case(self):
        """Hand-worked test case:
        Single risk with p = 0.50, low = 100,000, high = 1,000,000.
        By hand:
          ln(100,000)   = 11.512925465
          ln(1,000,000) = 13.815510558
          mu            = (11.512925465 + 13.815510558) / 2 = 12.6642180115
          sigma         = (13.815510558 - 11.512925465) / (2 * 1.644853627) = 0.69993617
          E[Loss | hit] = exp(mu + 0.5 * sigma^2) = exp(12.909173) = Rs 404,001.36
          E[Annual]     = 0.50 * 404,001.36 = Rs 202,000.68
        Monte Carlo over 100,000 years must match within 2%.
        """
        mu, sigma = lognormal_params(100_000, 1_000_000)
        self.assertAlmostEqual(mu, 12.664218, places=4)
        self.assertAlmostEqual(sigma, 0.699936, places=4)

        hand_eal = analytical_expected_loss(0.50, 100_000, 1_000_000)
        self.assertAlmostEqual(hand_eal, 202_000.68, delta=5.0)

        df = pd.DataFrame([{
            "id": "T1",
            "what_could_happen": "Hand-worked test risk",
            "chance_in_a_year": 0.50,
            "loss_low_inr": 100_000,
            "loss_high_inr": 1_000_000,
        }])
        sim = simulate_years(df, n_years=100_000, seed=123)
        rel_err = abs(sim["average_yearly_loss_inr"] - hand_eal) / hand_eal
        self.assertLess(rel_err, 0.02, f"Simulated EAL {sim['average_yearly_loss_inr']} too far from {hand_eal}")

    def test_multiplicative_measure_effects(self):
        """review_rules.md example: 60% and 70% together leave 0.4 * 0.3 = 12% of chance."""
        rem = combined_chance(1.0, [60, 70])
        self.assertAlmostEqual(rem, 0.12, places=6)

        # Applying to R2 (base 0.35): 0.35 * 0.4 * 0.3 = 0.042
        rem_r2 = combined_chance(0.35, [60, 70])
        self.assertAlmostEqual(rem_r2, 0.042, places=6)

    def test_budget_constraint_and_f7_excluded(self):
        risks_df = pd.read_csv("risks.csv")
        measures_df = pd.read_csv("measures.csv")
        best_ids, best_cost, _, _ = optimize_measures(risks_df, measures_df, BUDGET_INR)
        self.assertLessEqual(best_cost, BUDGET_INR)
        self.assertNotIn("F7", best_ids)
        self.assertEqual(sorted(best_ids), ["F2", "F3", "F4", "F5", "F6"])


if __name__ == "__main__":
    unittest.main()
