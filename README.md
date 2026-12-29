# Ghatpath Coach Lines — Supplier Risk Review & Tabletop Exercise (Task 6)

Public repository containing the supplier risk review, Monte Carlo loss simulation, measure optimizer, contract redlines, tabletop exercise records, incident response plan, and updated internship report for **Task 6**.

## How to Run the Simulation & Tests

Requires Python 3.10+, `pandas`, and `numpy`:

```bash
python -m unittest test_simulation.py -v
python simulate_loss.py
```

## Key Results
- **Supplier Levels:** 3 Level A (`CloudKuteer`, `Payrekha`, `Sandesh SMS`), 5 Level B, 2 Level C (`supplier_levels.csv`).
- **Evidence Check:** 7 contradicted "yes" answers identified across 80 questionnaire responses (`answers_checked.csv`).
- **Loss Simulation (100,000 years):** Baseline EAL **₹13,19,674** | Bad-Year (P95) **₹64,09,232**.
- **Optimal ₹12,00,000 Portfolio (`F2+F3+F4+F5+F6`):** Cost **₹11,60,000** | Reduces EAL by **61.9%** (to ₹5,02,291) and P95 by **58.2%** (to ₹26,81,727).

## Deliverables
- `simulate_loss.py`, `test_simulation.py`, `loss_report.md`
- `supplier_levels.csv`, `data_map.png`, `answers_checked.csv`, `measures_compared.csv`, `plan_12_months.csv`
- `reviews/` (8 Level A & B reviews + 2 remediation emails)
- `contract_changes.md`
- `tabletop/` (`story.md`, `record.md`, `changes.md`)
- `incident_plan.pdf` (2 pages), `owner_slides.pdf` (5 slides)
- `internship_report.md` & `slides.pdf` (updated with Task 6)