#!/usr/bin/env python3
"""Refuse to ship a result that has not passed its checks. Python 3 standard library only.

    python3 gate.py [requests_dir]       (default: ./requests)

For every request folder holding a result.csv, requires:
  - CHECKS.md exists, was produced for the current result.csv (same sha256), and is not BLOCKED;
  - RECORD.md exists and no longer contains template placeholders like <...>.
Exit 0 when every request is clean, 1 otherwise, with one line per problem. Wire it into a git
pre-commit hook, a CI job, or a Claude Code Stop hook (see templates/).
"""
import hashlib, re, sys
from pathlib import Path

root = Path(sys.argv[1] if len(sys.argv) > 1 else "requests")
problems = []
for result in sorted(root.glob("*/result.csv")):
    req = result.parent
    checks, record = req / "CHECKS.md", req / "RECORD.md"
    if not checks.exists():
        problems.append(f"{req.name}: no CHECKS.md; run checks.py on {req / 'checks.json'}")
        continue
    text = checks.read_text()
    sha = hashlib.sha256(result.read_bytes()).hexdigest()[:16]
    if f"sha256 `{sha}`" not in text:
        problems.append(f"{req.name}: CHECKS.md was produced for a different result.csv; re-run checks.py")
    if "BLOCKED" in text:
        problems.append(f"{req.name}: checks failed (see CHECKS.md); fix the pull or report the data problem")
    if not record.exists():
        problems.append(f"{req.name}: no RECORD.md; fill in templates/RECORD.md")
    elif re.search(r"<[a-z][^>]*>", record.read_text()):
        problems.append(f"{req.name}: RECORD.md still has unfilled <placeholders>")
for p in problems:
    print(p, file=sys.stderr)
if not problems:
    print(f"gate: {len(list(root.glob('*/result.csv')))} request(s) clean")
sys.exit(1 if problems else 0)
