# Quantitative Risk & Loss Simulation Report

## 1. Methodology & Hand-Worked Verification
Following `review_rules.md`, each of the 6 risks in `risks.csv` occurs at most once per year (`chance_in_a_year`), with conditional loss following a lognormal distribution whose 5th and 95th percentiles equal `loss_low_inr` and `loss_high_inr` ($z_{0.95} = 1.64485$). We simulated **100,000 years** (`simulate_loss.py`, fixed `seed=42`).

**Hand-Worked Test Case (`test_simulation.py`):**  
For a single risk with $p = 0.50$, $\text{low} = ₹1,00,000$, $\text{high} = ₹10,00,000$:
- $\mu = (\ln 10^5 + \ln 10^6)/2 = 12.6642$, $\sigma = (\ln 10^6 - \ln 10^5)/(2 \times 1.64485) = 0.6999$
- Exact analytical EAL $= 0.50 \times \exp(\mu + 0.5\sigma^2) = ₹2,02,001$
- 100,000-year Monte Carlo simulation matched within **< 2%** (`3/3 unit tests OK`).

## 2. Baseline Loss Results (No New Controls)
- **Average Yearly Loss (EAL):** **₹13,19,674** (~₹13.2 lakh/year)
- **Bad-Year Loss (95th Percentile — 1 in 20 years):** **₹64,09,232** (~₹64.1 lakh)
- **Zero-Loss Years:** **32.7%** of simulated years had ₹0 loss, showing high skewness (quiet years punctuated by severe loss years).

### Top Risks Driving Loss
1. **R3 — CloudKuteer outage / untested backup:** ₹5,43,000/yr EAL (41% of total risk)
2. **R1 — Sandesh SMS passenger phone leak:** ₹2,27,000/yr EAL (17% of total risk)
3. **R5 — CamVaani CCTV remote access abuse:** ₹2,17,000/yr EAL (16% of total risk)

## 3. Optimal Portfolio Within ₹12,00,000 Budget
Using multiplicative risk reduction ($P_{\text{new}} = P_{\text{base}} \prod (1 - r_i)$), the optimal set within ₹12,00,000 is **`F2 + F3 + F4 + F5 + F6`**:
- **Total First-Year Cost:** **₹11,60,000** (₹40,000 under budget)
- **New Average Yearly Loss:** **₹5,02,291** (**-61.9%**, saving **₹8,17,382/year**)
- **New Bad-Year Loss (P95):** **₹26,81,727** (**-58.2%**, saving **₹37,27,505**)

**Why the Most Expensive Product (`F7`) Is Excluded:**  
`F7` costs **₹24,00,000** (double our entire ₹12,00,000 budget) while lowering risk chances by only 10% (standalone ROI of **0.05×**). By contrast, our 5-measure portfolio costs less than half of `F7` and cuts expected annual loss by **61.9%**.

## 4. Uncertainty Note
Because input ranges (`loss_low_inr` to `loss_high_inr`) represent 90% expert confidence intervals, actual single-year losses can still exceed the 95th percentile (the 99th percentile tail remains above ₹1 crore without controls). Re-running the simulation annually with updated incident data will narrow these ranges.
