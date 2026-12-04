# Checks: Fall (Oct+Nov) tire-store sales by province, 2025 vs 2024

Result file `result.csv` (sha256 `d2c07776ac270e8f`, 20 rows). Run 2026-12-04.

Headline: **Oct+Nov 2025 sales, 10 provinces ($ thousands) = 3,209,861.00** (computed from `result.csv` by this script).

**All checks that ran passed.**

| check | result | detail |
|---|---|---|
| reconcile sales to Statistics Canada Canada row, Oct+Nov 2025 | pass | result 3,209,861.00 vs trusted 3,218,291.00: off by 0.262% (tolerance 0.5%); 10 rows summed, 0 blank |
| unique at grain ['province', 'year'] | pass | 0 duplicate keys |
| row count in expected range | pass | 20 rows (expected 20 to 20) |
| complete for every year | pass | all 2 periods present; 0 entity-period gaps across 10 province values |
| sales within {'min': 0} | pass | 0 out of range, 0 not numeric, 0 blank (blanks not allowed) |
| months within {'min': 2, 'max': 2} | pass | 0 out of range, 0 not numeric, 0 blank (blanks not allowed) |
| source quality grade no worse than D | pass | 1 values graded worse than D; approved: [('Newfoundland and Labrador 2024', 'October 2024 is graded E (use with caution) by Statistics Canada; reported with that grade stated')] |
| nothing dated after 2025 | pass | 0 rows after the as-of date |
| within 15% of the same period one season earlier | pass | 10 comparisons, 0 beyond the limit; approved exceptions: ['Newfoundland and Labrador 2025: +32.4% (approved: investigated 2026-12-04: NL sales ran about 20% above 2024 through most of 2025, and the 2024 base month is graded E; reported with both facts stated)']. A big change is a data problem until shown otherwise. |
| independent second pass agrees | pass | first pass 3,209,861.00 vs second pass 3,209,861.00: 0.000% apart (tolerance 0.5%) |
