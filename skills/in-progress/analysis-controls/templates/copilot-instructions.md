# Data request rules (GitHub Copilot reads this file on every request)

Copy this file to `.github/copilot-instructions.md` in the repository you use for analysis requests.

When asked for a data pull or an analysis:

1. **Plan first, data second.** Fill in `templates/PLAN.md` from the request and stop. Do not write or run any query until a person has approved the plan. If the request is ambiguous, list the questions for the requester instead of guessing.
2. **Use only defined metrics.** Every metric, table grain and filter must come from `DEFINITIONS.md`. If a metric is not defined there, say so and propose a definition; do not invent one.
3. **Every number comes from code.** Write the pull as a saved script in the request folder (`requests/<date>-<slug>/pull.sql` or `pull.py`) that writes `result.csv`. Never type a number into a reply or document that the script did not produce.
4. **Configure and run the checks.** Write `checks.json` for the request (run `python3 checks.py --example` for the format) with at least a reconciliation to a trusted total, the grain, and completeness for every period used. Run `python3 checks.py requests/<...>/checks.json`.
5. **A failed check blocks the answer.** If any check fails, report which check failed and why, and stop. Do not offer a number with a caveat.
6. **Read DEFINITIONS.md traps before pulling.** Closures, coverage gaps, one-off events and restatements listed there must be handled as the entry says.
7. **Write the record.** Fill in `templates/RECORD.md`: copy the headline and the check table from `CHECKS.md`, tag every claim [Confirmed], [Inferred] or [Could not verify], and list every assumption.
8. **Associations are not causes.** Do not write "caused", "drove" or "because of" unless the plan called for a causal design and the record says how it was tested.
