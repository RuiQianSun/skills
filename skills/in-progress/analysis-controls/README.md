# Analysis Controls

Data pulls and analyses you can trust without redoing them, the way a finance team trusts its month-end numbers: nobody re-adds the sums, but the controls are known to work, and only results that fail a check get looked at.

It works with **GitHub Copilot** or **Claude Code**. The scripts are Python 3 standard library only.

## What is in this folder

| Path | What it is |
|---|---|
| `SKILL.md` | The steps, as a Claude Code skill. |
| `templates/copilot-instructions.md` | The same steps for GitHub Copilot: copy to `.github/copilot-instructions.md`. |
| `templates/PLAN.md` | The plan you approve before any data is pulled. |
| `templates/DEFINITIONS.md` | What your data means: metrics, table grains, known traps. The AI may only use metrics defined here. |
| `templates/SECOND_PASS_PROMPT.md` | The prompt for an independent recomputation in a fresh chat. |
| `templates/RECORD.md` | What goes with every answer: checks, claims tagged [Confirmed] / [Inferred] / [Could not verify], assumptions. |
| `templates/CORRECTIONS.md`, `templates/TESTSET.md` | The correction log and the known-answer test set that earn the trust over time. |
| `templates/pre-commit`, `templates/claude-code-settings.json` | Enforcement: a git hook and a Claude Code hook that run the gate. |
| `scripts/checks.py` | The blocking checks. Exits 1 on any failure. |
| `scripts/record.py` | Starts RECORD.md with every number copied from the files. |
| `scripts/gate.py` | Refuses while any request has missing, stale or failed checks, or an unfinished record. |
| `scripts/test_controls.py` | Tests for the scripts (`python3 scripts/test_controls.py`). |
| `example/` | A complete worked request on public Statistics Canada data, including a check that caught something. |
| `READING.md` | The literature behind each step. |

## Set up once (about 30 minutes)

1. Make a private folder or repository for analysis requests, and copy `scripts/` and `templates/` into it.
2. For Copilot: copy `templates/copilot-instructions.md` to `.github/copilot-instructions.md`. For Claude Code: copy this folder to `~/.claude/skills/analysis-controls/`.
3. Copy `templates/DEFINITIONS.md` to the root and fill in the metrics and tables for **one** domain you know well. This is the most valuable 30 minutes in the kit: most errors come from what the data means, not from the query.
4. Install the gate as a git hook:

```bash
cp templates/pre-commit .git/hooks/pre-commit
```

```bash
chmod +x .git/hooks/pre-commit
```

## For each request

1. Paste the email and ask for a plan (`templates/PLAN.md`). Read it and approve or correct it. This takes about 30 seconds and catches the most errors.
2. Let the AI write the pull as a script in `requests/<date>-<slug>/`, and write `checks.json`.
3. Run the checks:

```bash
python3 scripts/checks.py requests/<date>-<slug>/checks.json
```

4. If a check fails, the answer is blocked. Find out why. If the change turns out to be real, approve it as an exception in `checks.json`, with the reason. Either way, log it in `CORRECTIONS.md`.
5. Run the second pass in a **new** chat with `templates/SECOND_PASS_PROMPT.md`, then re-run the checks.
6. Start the record, fill in the claims and assumptions, and run the gate:

```bash
python3 scripts/record.py requests/<date>-<slug>
```

```bash
python3 scripts/gate.py requests
```

7. Send the requester the answer with `RECORD.md`.

## How the trust is earned

- **Test set.** Run the process on 15 to 20 past requests whose answers you know (`templates/TESTSET.md`). Spot-check every result until it passes them reliably; after that, look only at results whose checks fail, plus a few at random each month.
- **Corrections log.** Every error anyone finds becomes a new check, definition or trap entry.
- **Enforcement.** The hooks run the gate whether or not anyone remembers to.

## The worked example

`example/requests/2026-12-fall-sales-by-province/` answers "fall tire-store sales by province, 2025 vs 2024" from Statistics Canada table 20-10-0056.

- **The reconciliation passed:** the provinces sum to within 0.3% of Statistics Canada's national total; the gap is the territories.
- **The seasonal benchmark blocked the result:** Newfoundland and Labrador was up 32% year over year.
- **The investigation found the jump was real:** Newfoundland's sales rose through most of 2025.
- **It also exposed a missing check:** the 2024 base month carries Statistics Canada's quality grade E ("use with caution"), and the pull had been dropping those grades.

The fix added a quality check to the kit, a trap entry to `DEFINITIONS.md` and a line to `CORRECTIONS.md`. The exception was approved with its reason, and an independent second pass matched the headline exactly. That loop (check fails, investigate, fix the process, log it) is the whole method.

## Limits

- The checks catch what they are configured to catch. A result that passes every check can still be wrong if a check is missing; the test set and the corrections log are how missing checks get found.
- Copilot has no hook that can stop a chat, so for Copilot the enforcement is the git pre-commit hook (or a CI job running `gate.py`).
- Check your data policy before pasting request emails or data into any AI tool.
- For questions that are hypotheses (does X drive Y, will this policy work), use the `elephant-goldfish-analyst` skill, which adds sealed holdouts, blind replication and refereeing.
