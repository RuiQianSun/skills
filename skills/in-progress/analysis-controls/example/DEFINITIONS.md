# Data definitions (example domain: Statistics Canada retail trade)

## Metrics

### fall_sales
- **Definition:** retail sales of automotive parts, accessories and tire stores (NAICS 4413) in October plus November, unadjusted, in thousands of dollars.
- **Formula:** sum of VALUE for REF_DATE in {YYYY-10, YYYY-11}, Adjustments = "Unadjusted", NAICS 4413.
- **Grain it is valid at:** province x month; summing provinces gives the provincial total, which excludes the territories.
- **Trusted source to reconcile to:** the "Canada" row of the same table (Statistics Canada's own national total).
- **Owner:** Statistics Canada (table 20-10-0056).

## Tables

### statcan_20_10_0056 (`20100056.csv`)
- **Grain:** one row per REF_DATE (month) x GEO x NAICS x Sales x Adjustments.
- **Coverage:** January 2017 onward; provinces, territories, Canada, and three census metropolitan areas.
- **Refresh:** monthly, about 7 weeks after the month ends; recent months are revised the following month.

## Known traps

| Trap | Where | How to handle it | Found |
|---|---|---|---|
| GEO includes cities (Montreal, Toronto, Vancouver) as well as provinces | GEO column | filter to the 10 provinces by name, never "everything but Canada" | 2026-12, this example |
| The Canada total includes the three territories | Canada row | provinces alone fall short of Canada; reconcile with a tolerance, or add the territories | 2026-12, this example |
| Suppressed values ("x", "F") have no VALUE | STATUS column | treat as missing, never as zero; the ranges check counts blanks | 2026-12, this example |
| Small-province estimates carry low quality grades (D, E) and swing year to year | STATUS column, especially NL and PE | pull the grade with every value; state the grade when a change rests on a D or E value | 2026-12, this example |
