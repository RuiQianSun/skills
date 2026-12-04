---
name: analysis-controls
description: Answer a data pull or analysis request the way a finance team closes the month: an approved plan, metrics from a definitions file, every number from a saved script, blocking checks (reconciliation, grain, completeness, quality, leakage, benchmark), an independent second pass, and a record of what was checked. Use when someone asks for data, a pull, a report, numbers, or an analysis that others will act on.
argument-hint: "The request (paste the email), plus where the data lives"
---

Trust in an answer comes from **controls that are known to work**, not from re-doing the sums. Nobody re-adds month-end numbers; the controls are tested once, then only failures get looked at. This skill is those controls for data requests. The checks do the blocking: `scripts/checks.py` exits non-zero and `scripts/gate.py` refuses to let a result ship, so the steps hold even when nobody is watching.

Most errors come from **what the data means** (a "launch" that is really missing data, a dip that is really two closed stores), not from the query. So the plan and the definitions come before any code.

Work in `requests/<date>-<slug>/` inside the user's analysis folder. Templates are in `templates/`.

## The steps

1. **Definitions.** Read `DEFINITIONS.md` (start from `templates/DEFINITIONS.md` if the folder has none). Use only metrics defined there; for a metric that is missing, propose a definition and get it approved before pulling. Apply every **known trap** that touches the request.
2. **Plan (checkpoint).** Fill `templates/PLAN.md` from the request: question, metric, grain, filters, date range, trusted figure to reconcile to, rough expected answer, open questions. Stop and wait for the user to approve it. Ask the requester about anything the request leaves open rather than guessing.
3. **Pull with code.** Write `pull.sql` or `pull.py` that writes `result.csv`. Carry source quality flags and row counts through to the result where the source has them. Every number in any reply comes from this script or from `checks.py`; never type one.
4. **Checks.** Write `checks.json` (`python3 scripts/checks.py --example` prints the format) and run `python3 scripts/checks.py requests/<...>/checks.json`. Always configure a reconciliation to a trusted total, the grain, and completeness for every period used; add quality, ranges, no-future and the seasonal benchmark wherever they apply, and say in the record why any check is not configured.
5. **On a failed check, investigate; never caveat.** A failure means a data problem until shown otherwise. Find the cause. If it is a real effect, record it as an **approved exception** in `checks.json` with what was investigated (the user approves it); if it is an error, fix the pull. Either way, add a line to `CORRECTIONS.md`, and turn the lesson into a check or a trap entry in `DEFINITIONS.md`.
6. **Second pass.** Dispatch a subagent with a **fresh context window**, never a fork of this conversation, using `templates/SECOND_PASS_PROMPT.md` filled in with the plan and definitions only. It writes `second_pass.json`; `checks.py` fails if the two headlines differ beyond the tolerance.
7. **Record.** Run `python3 scripts/record.py requests/<...>` to start `RECORD.md` with the headline, result table and checks copied from the files. Fill in the claims, tagging each [Confirmed], [Inferred] or [Could not verify], and every assumption. Put any number a claim needs into the pull's output first, then cite it.
8. **Gate.** Run `python3 scripts/gate.py requests`. It refuses while any check fails, the checks are stale, or the record has unfilled placeholders. Hand the user `RECORD.md`; it is what the requester reads.

## Earning trust over time

- **Test set.** `templates/TESTSET.md`: run the process on 15 to 20 past requests with known answers. A wrong answer whose checks all passed means a check is missing.
- **Corrections log.** Every error anyone finds goes in `CORRECTIONS.md` and becomes a check, a definition or a trap.
- **Enforcement.** Install `templates/pre-commit` as a git hook, or merge `templates/claude-code-settings.json` into `.claude/settings.json`, so the gate runs whether or not anyone remembers to.

For a question that is a hypothesis (does X drive Y, will this policy work) rather than a pull, the `elephant-goldfish-analyst` skill adds sealed holdouts, blind replication and refereeing on top of these controls.
