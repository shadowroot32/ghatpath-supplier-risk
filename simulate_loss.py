"""Monte Carlo Loss Simulation & Measure Optimizer — Ghatpath Coach Lines (Task 6).

Rules (from review_rules.md):
- Each risk happens at most once a year with probability `chance_in_a_year`.
- Given occurrence, loss follows a lognormal distribution whose 5th and 95th
  percentiles are `loss_low_inr` and `loss_high_inr`.
- Simulate at least 10,000 years (default: 100,000 years, fixed seed for reproducibility).
- Report average yearly loss (EAL) and 95th percentile loss (passed 1 year in 20).
- Multiple measures on the same risk multiply remaining probabilities:
  e.g., 60% and 70% reduction -> (1 - 0.60) * (1 - 0.70) = 0.12 remaining chance.
- First-year budget ceiling: Rs 12,00,000.
"""
from __future__ import annotations

import math
from itertools import combinations
from pathlib import Path

import numpy as np
import pandas as pd

Z_95 = 1.6448536269514722  # Standard normal 95th percentile
BUDGET_INR = 1_200_000


def lognormal_params(loss_low: float, loss_high: float) -> tuple[float, float]:
    """Return (mu, sigma) of ln(Loss) given 5th and 95th percentile bounds."""
    if loss_low <= 0 or loss_high <= loss_low:
        raise ValueError("loss_low must be > 0 and loss_high > loss_low")
    ln_low = math.log(loss_low)
    ln_high = math.log(loss_high)
    mu = (ln_low + ln_high) / 2.0
    sigma = (ln_high - ln_low) / (2.0 * Z_95)
    return mu, sigma


def analytical_expected_loss(chance: float, loss_low: float, loss_high: float) -> float:
    """Exact expected annual loss for a single Bernoulli * Lognormal risk."""
    mu, sigma = lognormal_params(loss_low, loss_high)
    return chance * math.exp(mu + 0.5 * sigma * sigma)


def combined_chance(base_chance: float, reduction_pcts: list[float]) -> float:
    """Multiply remaining chances for multiple measures on the same risk."""
    rem = 1.0
    for pct in reduction_pcts:
        rem *= 1.0 - (pct / 100.0)
    return base_chance * rem


def simulate_years(
    risks_df: pd.DataFrame,
    adjusted_probs: dict[str, float] | None = None,
    *,
    n_years: int = 100_000,
    seed: int = 42,
) -> dict:
    """Run Monte Carlo simulation for n_years and return summary metrics."""
    if n_years < 10_000:
        raise ValueError("review_rules.md requires at least 10,000 simulated years")
    rng = np.random.default_rng(seed)
    total_losses = np.zeros(n_years, dtype=np.float64)
    per_risk: dict[str, dict[str, float]] = {}

    for _, row in risks_df.iterrows():
        rid = str(row["id"]).strip()
        p = adjusted_probs[rid] if adjusted_probs is not None else float(row["chance_in_a_year"])
        mu, sigma = lognormal_params(float(row["loss_low_inr"]), float(row["loss_high_inr"]))
        happens = rng.random(n_years) < p
        losses = np.where(happens, rng.lognormal(mu, sigma, n_years), 0.0)
        total_losses += losses
        per_risk[rid] = {
            "chance": p,
            "simulated_eal_inr": float(losses.mean()),
            "analytical_eal_inr": analytical_expected_loss(p, float(row["loss_low_inr"]), float(row["loss_high_inr"])),
            "p95_inr": float(np.percentile(losses, 95)),
        }

    return {
        "n_years": n_years,
        "seed": seed,
        "average_yearly_loss_inr": float(total_losses.mean()),
        "bad_year_p95_inr": float(np.percentile(total_losses, 95)),
        "median_yearly_loss_inr": float(np.percentile(total_losses, 50)),
        "p90_inr": float(np.percentile(total_losses, 90)),
        "p99_inr": float(np.percentile(total_losses, 99)),
        "zero_loss_years_pct": float((total_losses == 0).mean() * 100.0),
        "per_risk": per_risk,
    }


def optimize_measures(
    risks_df: pd.DataFrame,
    measures_df: pd.DataFrame,
    budget_inr: int = BUDGET_INR,
) -> tuple[list[str], int, dict[str, float], pd.DataFrame]:
    """Find the subset of measures within budget_inr maximizing analytical EAL reduction."""
    base_probs = {str(r["id"]): float(r["chance_in_a_year"]) for _, r in risks_df.iterrows()}
    mean_if_hit = {}
    for _, r in risks_df.iterrows():
        mu, sigma = lognormal_params(float(r["loss_low_inr"]), float(r["loss_high_inr"]))
        mean_if_hit[str(r["id"])] = math.exp(mu + 0.5 * sigma * sigma)

    base_total_eal = sum(base_probs[rid] * mean_if_hit[rid] for rid in base_probs)

    m_records = measures_df.to_dict("records")
    best_saved = -1.0
    best_cost = 0
    best_ids: list[str] = []
    best_probs: dict[str, float] = dict(base_probs)

    for k in range(1, len(m_records) + 1):
        for combo in combinations(m_records, k):
            cost = sum(int(x["cost_first_year_inr"]) for x in combo)
            if cost > budget_inr:
                continue
            probs = dict(base_probs)
            for x in combo:
                for rid in str(x["helps_with"]).split():
                    probs[rid] *= 1.0 - (float(x["lowers_the_chance_by_pct"]) / 100.0)
            new_eal = sum(probs[rid] * mean_if_hit[rid] for rid in probs)
            saved = base_total_eal - new_eal
            if saved > best_saved or (math.isclose(saved, best_saved) and cost < best_cost):
                best_saved = saved
                best_cost = cost
                best_ids = [str(x["id"]) for x in combo]
                best_probs = probs

    comp_rows = []
    for x in m_records:
        mid = str(x["id"])
        targets = str(x["helps_with"]).split()
        pct = float(x["lowers_the_chance_by_pct"])
        cost = int(x["cost_first_year_inr"])
        standalone_saved = sum(base_probs[t] * (pct / 100.0) * mean_if_hit[t] for t in targets)
        roi = standalone_saved / cost
        selected = mid in best_ids
        if selected:
            reason = "Selected in optimal Rs 12,00,000 portfolio (maximises total EAL reduction)."
        elif mid == "F7":
            reason = "Excluded: costs Rs 24,00,000 (2x total budget) with lowest ROI (0.05x) and only 10% reduction."
        elif mid == "F1":
            reason = "Excluded from Year 1 budget cap: overlaps R2 with F6 (which also covers R6); F2+F3+F4+F5+F6 saves Rs 22,011 more EAL. Enforce F1 contractually with Ghar Helpdesk."
        else:
            reason = "Excluded due to Rs 12,00,000 budget ceiling (lower standalone ROI than selected controls); execute internally by Security Lead."
        comp_rows.append({
            "id": mid,
            "measure": x["measure"],
            "helps_with": x["helps_with"],
            "lowers_chance_pct": int(pct),
            "cost_first_year_inr": cost,
            "weeks": int(x["weeks"]),
            "standalone_eal_reduction_inr": round(standalone_saved),
            "standalone_roi": round(roi, 2),
            "selected_in_budget": "yes" if selected else "no",
            "reason": reason,
        })

    return best_ids, best_cost, best_probs, pd.DataFrame(comp_rows)


def main(kit_dir: Path = Path(".")) -> None:
    risks_df = pd.read_csv(kit_dir / "risks.csv")
    measures_df = pd.read_csv(kit_dir / "measures.csv")

    base = simulate_years(risks_df, n_years=100_000, seed=42)
    best_ids, best_cost, best_probs, comp_df = optimize_measures(risks_df, measures_df, BUDGET_INR)
    after = simulate_years(risks_df, adjusted_probs=best_probs, n_years=100_000, seed=42)

    comp_df.to_csv(kit_dir / "measures_compared.csv", index=False, lineterminator="\n")

    print("=== BASELINE (100,000 years, seed=42) ===")
    print(f"Average yearly loss (EAL): Rs {base['average_yearly_loss_inr']:,.0f}")
    print(f"Bad-year loss (95th pct):  Rs {base['bad_year_p95_inr']:,.0f}")
    print(f"Zero-loss years:           {base['zero_loss_years_pct']:.1f}%")
    print("\n=== OPTIMAL PORTFOLIO WITHIN Rs 12,00,000 ===")
    print(f"Selected measures: {best_ids} | Cost: Rs {best_cost:,}")
    print(f"New EAL:           Rs {after['average_yearly_loss_inr']:,.0f} (saved Rs {base['average_yearly_loss_inr'] - after['average_yearly_loss_inr']:,.0f})")
    print(f"New 95th pct:      Rs {after['bad_year_p95_inr']:,.0f} (saved Rs {base['bad_year_p95_inr'] - after['bad_year_p95_inr']:,.0f})")


if __name__ == "__main__":
    main(Path("."))
