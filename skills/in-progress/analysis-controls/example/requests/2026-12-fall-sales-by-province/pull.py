"""Pull: October + November NAICS 4413 sales by province, 2024 and 2025. Writes result.csv. Usage: python3 pull.py <20100056.csv>"""
import csv, sys
PROVINCES = ["Newfoundland and Labrador", "Prince Edward Island", "Nova Scotia", "New Brunswick", "Quebec",
             "Ontario", "Manitoba", "Saskatchewan", "Alberta", "British Columbia"]
NAICS = "North American Industry Classification System (NAICS)"
totals = {}
with open(sys.argv[1], newline="", encoding="utf-8-sig") as f:
    for r in csv.DictReader(f):
        if "4413" not in r[NAICS] or r["Adjustments"] != "Unadjusted" or r["GEO"] not in PROVINCES:
            continue
        y, m = r["REF_DATE"].split("-")
        if y in ("2024", "2025") and m in ("10", "11"):
            v = r["VALUE"].strip()
            key = (r["GEO"], y)
            totals.setdefault(key, [])
            totals[key].append((float(v) if v else None, r["STATUS"].strip()))
with open("result.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["province", "year", "sales", "months", "worst_grade", "change_vs_prior_year_pct"])
    sums = {k: (None if None in [v for v, _ in vals] else sum(v for v, _ in vals)) for k, vals in totals.items()}
    for (p, y), vals in sorted(totals.items()):
        grades = [g for _, g in vals if g]
        prev = sums.get((p, str(int(y) - 1)))
        chg = round((sums[(p, y)] / prev - 1) * 100, 1) if prev and sums[(p, y)] is not None else ""
        w.writerow([p, y, "" if sums[(p, y)] is None else round(sums[(p, y)]), len(vals), max(grades) if grades else "", chg])
