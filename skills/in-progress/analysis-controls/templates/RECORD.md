# Record: <request title>

Attach this to every answer. The requester reads this, not the detail.

**Answer:** <the headline, copied from CHECKS.md, never retyped from memory>

**What it covers:** <metric, grain, filters, date range, in one line>

## Checks
<paste the table from CHECKS.md; every row must be "pass", or the result is not sent>

## Claims
Tag each statement in the reply:
- [Confirmed] a number computed by the saved script and covered by passing checks
- [Inferred] a reading of the numbers (a likely cause, a trend), not itself checked
- [Could not verify] something the request asked that the data cannot settle, and why

## Assumptions
<every choice the request did not settle, e.g. "fiscal months", "closed stores excluded">

## Reproduce
<the command that re-runs the pull and the checks, e.g. `python3 pull.py && python3 checks.py checks.json`>
