# Corrections log

| Date | Request | What was wrong | Root cause | Fix | Done |
|---|---|---|---|---|---|
| 2026-12-04 | fall sales by province | Newfoundland +32% year over year passed the reconciliation but would have gone out unexplained | the pull dropped Statistics Canada's quality grades, so a noisy base month (graded E) was invisible | the pull now carries the worst grade per value; checks.py gained a quality check; trap added to DEFINITIONS.md | yes |
