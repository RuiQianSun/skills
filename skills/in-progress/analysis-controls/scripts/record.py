#!/usr/bin/env python3
"""Start RECORD.md for a request, with every number copied from files, never typed.

    python3 record.py requests/<request>

Copies the headline and the check table from CHECKS.md and the result table from result.csv, then
leaves <placeholders> for the claims and assumptions. gate.py refuses the request until those
placeholders are filled, so a person (or the agent, then a person) must write them.
"""
import csv, sys
from pathlib import Path

req = Path(sys.argv[1])
checks = (req / "CHECKS.md").read_text().splitlines()
headline = next((l for l in checks if l.startswith("Headline:")), "Headline: <none configured>")
table = [l for l in checks if l.startswith("|")]
blocked = any("BLOCKED" in l for l in checks)
with open(req / "result.csv", newline="", encoding="utf-8-sig") as f:
    rows = list(csv.reader(f))
plan = (req / "PLAN.md").read_text().splitlines() if (req / "PLAN.md").exists() else []
title = plan[0].removeprefix("# Plan: ") if plan else req.name
lines = [f"# Record: {title}", "",
         ("**BLOCKED: checks failed; this result must not be sent.**" if blocked else f"**Answer:** {headline.removeprefix('Headline: ')}"), "",
         "## Result", "", "| " + " | ".join(rows[0]) + " |", "|" + "---|" * len(rows[0])]
lines += ["| " + " | ".join(r) + " |" for r in rows[1:]]
lines += ["", "## Checks", ""] + table + ["", "## Claims", "",
          "Tag each: [Confirmed] computed by the saved script and covered by passing checks; [Inferred] a reading of the numbers; [Could not verify] and why.", "",
          "- <claim>", "", "## Assumptions", "", "- <assumption>", "", "## Reproduce", "", "```bash", "<command that re-runs the pull and the checks>", "```"]
(req / "RECORD.md").write_text("\n".join(lines) + "\n")
print(f"wrote {req / 'RECORD.md'}; fill in the claims, assumptions and reproduce command")
