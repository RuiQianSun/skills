# Plan: Fall tire-store sales by province, 2025 vs 2024

- **Requested by / date:** example request, 2026-12-04
- **The request, verbatim:** "Can you pull fall tire-store sales by province for this year vs last year?"
- **The decision it informs:** where to put next fall's regional marketing budget
- **Question, restated:** for each province, what were October plus November NAICS 4413 sales in 2025 and in 2024?
- **Metric:** fall_sales (DEFINITIONS.md)
- **Grain of the result:** province x year (10 provinces x 2 years = 20 rows)
- **Filters:** the 10 provinces only (no territories, no cities); unadjusted; NAICS 4413
- **Date range:** October and November of 2024 and 2025, calendar
- **Source tables:** statcan_20_10_0056
- **Trusted figure to reconcile to:** the Canada row for October plus November 2025
- **Expected answer, roughly:** each province within about 15% of the year before
- **Known traps that apply:** cities in GEO; territories in the Canada total; suppressed values
- **Open questions for the requester:** none

Approved by: the analyst on 2026-12-04
