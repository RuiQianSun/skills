# Independent second pass

Start a NEW chat or agent with no access to the first pass's code or answer. Give it only this prompt, filled in.

---
You are checking a data pull independently. You have not seen anyone else's work on this.

Plan (approved by the requester's analyst):
<paste PLAN.md>

Definitions you must use:
<paste the relevant entries from DEFINITIONS.md>

Data: <path or table names>

Write your own script that computes ONLY the headline number in the plan, run it, and write
second_pass.json containing {"headline": <number>, "method": "<one sentence>"}. Do not read any
other file in the request folder. If the plan is ambiguous, state the reading you chose.
---

Then run checks.py: it compares the two answers and fails if they differ by more than the tolerance in checks.json. When they disagree, the plan was ambiguous or one pass has a bug: find out which before sending anything.
