# Record: Fall tire-store sales by province, 2025 vs 2024

**Answer:** **Oct+Nov 2025 sales, 10 provinces ($ thousands) = 3,209,861.00** (computed from `result.csv` by this script).

## Result

| province | year | sales | months | worst_grade | change_vs_prior_year_pct |
|---|---|---|---|---|---|
| Alberta | 2024 | 534304 | 2 | A |  |
| Alberta | 2025 | 539262 | 2 | B | 0.9 |
| British Columbia | 2024 | 493962 | 2 | A |  |
| British Columbia | 2025 | 480906 | 2 | B | -2.6 |
| Manitoba | 2024 | 155753 | 2 | A |  |
| Manitoba | 2025 | 152506 | 2 | C | -2.1 |
| New Brunswick | 2024 | 89841 | 2 | B |  |
| New Brunswick | 2025 | 89564 | 2 | A | -0.3 |
| Newfoundland and Labrador | 2024 | 35940 | 2 | E |  |
| Newfoundland and Labrador | 2025 | 47570 | 2 | D | 32.4 |
| Nova Scotia | 2024 | 84890 | 2 | A |  |
| Nova Scotia | 2025 | 86490 | 2 | A | 1.9 |
| Ontario | 2024 | 975109 | 2 | A |  |
| Ontario | 2025 | 994944 | 2 | B | 2.0 |
| Prince Edward Island | 2024 | 17363 | 2 | A |  |
| Prince Edward Island | 2025 | 15976 | 2 | A | -8.0 |
| Quebec | 2024 | 687533 | 2 | B |  |
| Quebec | 2025 | 658943 | 2 | B | -4.2 |
| Saskatchewan | 2024 | 129611 | 2 | A |  |
| Saskatchewan | 2025 | 143700 | 2 | C | 10.9 |

## Checks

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

## Claims

Tag each: [Confirmed] computed by the saved script and covered by passing checks; [Inferred] a reading of the numbers; [Could not verify] and why.

- [Confirmed] Fall 2025 sales across the 10 provinces were within a fraction of a percent of fall 2024 (provincial totals in the Result table; the 2025 total reconciles to Statistics Canada's national figure within 0.3%, the gap being the territories).
- [Confirmed] Saskatchewan rose and Prince Edward Island and Quebec fell by the amounts in the change column of the Result table.
- [Confirmed] Newfoundland and Labrador shows the largest change, but its 2024 base month is graded E (use with caution) by Statistics Canada and its 2025 values are graded D; treat the size of the change as uncertain.
- [Inferred] Newfoundland's increase reflects a rise that ran through most of 2025, not a fall-only effect (seen in the monthly series during the check investigation, not part of this pull).
- [Could not verify] Why any province changed: this pull describes sales; it does not test causes.

## Assumptions

- Calendar months; unadjusted values; NAICS 4413 includes parts and accessories stores, not tire stores alone.
- Territories are excluded, as the plan states; Statistics Canada's national total includes them.
- Values are as published on 2026-11-26; Statistics Canada revises recent months.

## Reproduce

```bash
python3 pull.py path/to/20100056.csv && python3 ../../../scripts/checks.py checks.json
```
