#!/usr/bin/env python3
"""Blocking checks for a data pull or analysis result. Python 3 standard library only.

    python3 checks.py requests/<request>/checks.json

The spec (JSON) names the result CSV and the checks to run. Every check that runs is written to
CHECKS.md next to the spec, with pass, FAIL or not-run. The exit code is 1 if any check fails, so a
git hook, CI job or agent hook can refuse to ship the result. A failed check is never a caveat to
attach to a number: fix the pull, or tell the requester what is wrong with the data.

Checks (include only the ones that apply; `python3 checks.py --example` prints a full spec):
  reconcile      a total in the result matches a trusted figure from another source, within a tolerance
  grain          rows are unique at the stated grain (catches join fan-out and double counting)
  row_count      the row count falls in an expected range
  completeness   every expected period (and, optionally, every entity in every period) is present
  ranges         values fall in sensible bounds; blanks are counted, never silently skipped
  quality        source quality grades (such as Statistics Canada's A to F) no worse than a limit
  no_future      no row is dated after the as-of date (leakage and stray future rows)
  benchmark      each value is compared with the same period one season earlier (seasonal naive)
  second_pass    an independent recomputation of the headline agrees within a tolerance
"""
import csv, hashlib, json, sys
from datetime import date
from pathlib import Path

EXAMPLE = {
    "request": "Fall (Oct+Nov) tire-store sales by province, 2025 vs 2024",
    "result": "result.csv",
    "headline": {"label": "Oct+Nov 2025 sales, all provinces ($ thousands)", "column": "sales", "filter": {"year": "2025"}},
    "reconcile": [{"column": "sales", "filter": {"year": "2025"}, "trusted_total": 1234567, "tolerance_pct": 0.5,
                   "source": "Statistics Canada table 20-10-0056, Canada row, Oct+Nov 2025"}],
    "grain": ["province", "year"],
    "row_count": {"min": 20, "max": 20},
    "completeness": {"column": "year", "expected": ["2024", "2025"], "per": "province"},
    "ranges": {"sales": {"min": 0}},
    "no_future": {"column": "year", "as_of": "2025"},
    "quality": {"column": "worst_grade", "worst_allowed": "D", "label": ["province", "year"], "approved_exceptions": {}},
    "benchmark": {"value": "sales", "period": "year", "entity": "province", "lag": 1, "max_change_pct": 40,
                  "approved_exceptions": {"<entity> <period>": "<what was investigated and why the change is real>"}},
    "second_pass": {"file": "second_pass.json", "key": "headline", "tolerance_pct": 0.5},
}


def num(v):
    try:
        return float(str(v).replace(",", "").replace("$", "").strip())
    except ValueError:
        return None


def blank(v):
    return str(v).strip() in ("", "NA", "N/A", "nan", "NaN", "null", "None", ".")


def match(row, flt):
    return all(str(row.get(k, "")).strip() == str(v) for k, v in (flt or {}).items())


def total(rows, column, flt=None):
    vals = [num(r[column]) for r in rows if match(r, flt)]
    return sum(v for v in vals if v is not None), sum(v is None for v in vals), len(vals)


def period_key(p):
    """'2025' -> 2025*12, '2025-10' -> 2025*12+9; anything else sorts as text."""
    s = str(p).strip()
    parts = s.split("-")
    if parts[0].isdigit() and len(parts[0]) == 4:
        return int(parts[0]) * 12 + (int(parts[1]) - 1 if len(parts) > 1 and parts[1].isdigit() else 0)
    return s


def run(spec_path):
    spec_path = Path(spec_path)
    spec = json.loads(spec_path.read_text())
    base = spec_path.parent
    result = base / spec["result"]
    with open(result, newline="", encoding="utf-8-sig") as f:
        rows = list(csv.DictReader(f))
    cols = rows[0].keys() if rows else []
    out = []  # (check, status, detail)

    def add(name, ok, detail):
        out.append((name, "pass" if ok else "FAIL", detail))

    def need(c):
        if c not in cols:
            add(f"column {c!r} exists", False, f"the result has no column {c!r}; columns are {list(cols)}")
            return False
        return True

    for rc in spec.get("reconcile", []):
        if not need(rc["column"]):
            continue
        t, blanks, n = total(rows, rc["column"], rc.get("filter"))
        trusted = float(rc["trusted_total"])
        dev = abs(t - trusted) / abs(trusted) * 100 if trusted else float("inf")
        tol = float(rc.get("tolerance_pct", 0.5))
        add(f"reconcile {rc['column']} to {rc.get('source', 'trusted figure')}", dev <= tol and blanks == 0,
            f"result {t:,.2f} vs trusted {trusted:,.2f}: off by {dev:.3f}% (tolerance {tol}%); {n} rows summed, {blanks} blank")

    if "grain" in spec and all(need(c) for c in spec["grain"]):
        seen, dups = set(), []
        for r in rows:
            k = tuple(r[c] for c in spec["grain"])
            if k in seen:
                dups.append(k)
            seen.add(k)
        add(f"unique at grain {spec['grain']}", not dups, f"{len(dups)} duplicate keys" + (f", e.g. {dups[:3]}" if dups else ""))

    if "row_count" in spec:
        lo, hi = spec["row_count"].get("min", 0), spec["row_count"].get("max", float("inf"))
        add("row count in expected range", lo <= len(rows) <= hi, f"{len(rows)} rows (expected {lo} to {hi})")

    cp = spec.get("completeness")
    if cp and need(cp["column"]):
        present = {str(r[cp["column"]]).strip() for r in rows}
        missing = [p for p in cp["expected"] if p not in present]
        detail = f"missing periods: {missing}" if missing else f"all {len(cp['expected'])} periods present"
        ok = not missing
        if cp.get("per") and need(cp["per"]):
            entities = sorted({r[cp["per"]] for r in rows})
            have = {(r[cp["per"]], str(r[cp["column"]]).strip()) for r in rows}
            gaps = [(e, p) for e in entities for p in cp["expected"] if (e, p) not in have]
            ok = ok and not gaps
            detail += f"; {len(gaps)} entity-period gaps" + (f", e.g. {gaps[:3]}" if gaps else f" across {len(entities)} {cp['per']} values")
        add(f"complete for every {cp['column']}", ok, detail)

    for c, b in spec.get("ranges", {}).items():
        if not need(c):
            continue
        vals = [num(r[c]) for r in rows]
        blanks = sum(blank(r[c]) for r in rows)
        bad = [v for v in vals if v is not None and (("min" in b and v < b["min"]) or ("max" in b and v > b["max"]))]
        nonnum = sum(1 for r, v in zip(rows, vals) if v is None and not blank(r[c]))
        allow_blank = b.get("allow_blank", False)
        add(f"{c} within {b}", not bad and not nonnum and (allow_blank or not blanks),
            f"{len(bad)} out of range, {nonnum} not numeric, {blanks} blank" + ("" if allow_blank else " (blanks not allowed)"))

    q = spec.get("quality")
    if q and need(q["column"]):
        worst = q.get("worst_allowed", "D")
        bad = [r for r in rows if str(r[q["column"]]).strip() and str(r[q["column"]]).strip()[-1:] > worst]
        allowed = q.get("approved_exceptions", {})
        unexcused = [r for r in bad if " ".join(str(r[c]) for c in q.get("label", [])) not in allowed]
        add(f"source quality grade no worse than {worst}", not unexcused,
            f"{len(bad)} values graded worse than {worst}" + (f"; unexplained: {[' '.join(str(r[c]) for c in q.get('label', [])) for r in unexcused][:5]}" if unexcused else "")
            + (f"; approved: {list(allowed.items())}" if allowed and bad else ""))

    nf = spec.get("no_future")
    if nf and need(nf["column"]):
        late = [r[nf["column"]] for r in rows if period_key(r[nf["column"]]) > period_key(nf["as_of"])]
        add(f"nothing dated after {nf['as_of']}", not late, f"{len(late)} rows after the as-of date" + (f", e.g. {late[:3]}" if late else ""))

    bm = spec.get("benchmark")
    if bm and all(need(c) for c in (bm["value"], bm["period"], bm.get("entity") or bm["period"])):
        ent = bm.get("entity")
        idx = {}
        for r in rows:
            idx[(r[ent] if ent else "", period_key(r[bm["period"]]))] = num(r[bm["value"]])
        yearly = all(len(str(r[bm["period"]]).split("-")) == 1 for r in rows)  # "2025" vs "2025-03"
        step = int(bm.get("lag", 1)) * (12 if yearly else 1)
        flags, compared, excused = [], 0, []
        allowed = bm.get("approved_exceptions", {})
        for (e, p), v in idx.items():
            prev = idx.get((e, p - step)) if isinstance(p, int) else None
            if prev and v is not None:
                compared += 1
                change = (v - prev) / abs(prev) * 100
                if abs(change) > bm.get("max_change_pct", 30):
                    label = f"{e or 'all'} {p // 12}{'' if yearly else '-%02d' % (p % 12 + 1)}"
                    if label in allowed:  # investigated, explained and approved by a person; stays visible in the record
                        excused.append(f"{label}: {change:+.1f}% (approved: {allowed[label]})")
                    else:
                        flags.append(f"{label}: {change:+.1f}%")
        add(f"within {bm.get('max_change_pct', 30)}% of the same period one season earlier", not flags,
            f"{compared} comparisons, {len(flags)} beyond the limit" + (f": {flags[:5]}" if flags else "") +
            (f"; approved exceptions: {excused}" if excused else "") + ". A big change is a data problem until shown otherwise.")

    sp = spec.get("second_pass")
    hl = spec.get("headline")
    if sp:
        f = base / sp["file"]
        if not f.exists():
            out.append(("independent second pass agrees", "not run", f"{sp['file']} not found: run the second pass from the plan alone"))
        elif hl and need(hl["column"]):
            mine, _, _ = total(rows, hl["column"], hl.get("filter"))
            theirs = float(json.loads(f.read_text())[sp["key"]])
            dev = abs(mine - theirs) / abs(theirs) * 100 if theirs else float("inf")
            add("independent second pass agrees", dev <= sp.get("tolerance_pct", 0.5),
                f"first pass {mine:,.2f} vs second pass {theirs:,.2f}: {dev:.3f}% apart (tolerance {sp.get('tolerance_pct', 0.5)}%)")

    fails = [o for o in out if o[1] == "FAIL"]
    head = ""
    if hl and hl["column"] in cols:
        h, _, _ = total(rows, hl["column"], hl.get("filter"))
        head = f"Headline: **{hl['label']} = {h:,.2f}** (computed from `{spec['result']}` by this script)."
    sha = hashlib.sha256(result.read_bytes()).hexdigest()[:16]
    lines = [f"# Checks: {spec.get('request', spec_path.parent.name)}", "",
             f"Result file `{spec['result']}` (sha256 `{sha}`, {len(rows)} rows). Run {date.today().isoformat()}.", ""]
    if head:
        lines += [head, ""]
    lines += [f"**{'BLOCKED: ' + str(len(fails)) + ' check(s) failed. Do not send this result.' if fails else 'All checks that ran passed.'}**", "",
              "| check | result | detail |", "|---|---|---|"]
    lines += [f"| {c} | {'**FAIL**' if s == 'FAIL' else s} | {d} |" for c, s, d in out]
    skipped = [k for k in ("reconcile", "grain", "row_count", "completeness", "ranges", "quality", "no_future", "benchmark", "second_pass") if k not in spec]
    if skipped:
        lines += ["", f"Not configured for this request: {', '.join(skipped)}. Say why in RECORD.md."]
    (base / "CHECKS.md").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))
    return 1 if fails else 0


if __name__ == "__main__":
    if len(sys.argv) == 2 and sys.argv[1] == "--example":
        print(json.dumps(EXAMPLE, indent=2))
        sys.exit(0)
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    sys.exit(run(sys.argv[1]))
