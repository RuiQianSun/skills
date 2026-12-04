# Elephant Goldfish Analyst

An AI data-analysis workflow that turns a dataset into insights you can **test, falsify, trace and repeat**, and that keeps re-testing them as new data arrives.

- The **elephant** is the main agent. It remembers everything, explores the data, proposes claims, and keeps an append-only evidence ledger. Because it remembers everything, it is also the one most likely to fool itself.
- **Goldfish** are fresh-context subagents that remember nothing. A *critic* goldfish attacks each claim before it is tested; a *tester* goldfish re-tests it blind afterwards, writing its own code from the claim text alone.
- An **insight** is a claim that survived all of that and would change a decision. Everything else is reported as a hunch, a refuted claim, or trivia.

## What is in this folder

| Path | What it is |
|---|---|
| `SKILL.md` | The agent instructions (a Claude Code / Claude skill). |
| `agents/openai.yaml` | Display metadata for Codex. |
| `scripts/ledger.py` | The evidence ledger. Python 3 standard library only. Run `python3 scripts/ledger.py --help`. |
| `scripts/test_ledger.py` | Test suite for the ledger (`python3 scripts/test_ledger.py`, about 6 seconds). |
| `examples/` | Five worked runs on public data, each with its ledger, tests and goldfish scripts. `fuel-economy` is the complete flow: confirmed roles, four stages, paper, referee, revisions and audit. |

The examples, from simplest to most complete: `wine` (sklearn's wine data), `tire-stores` (US tire-store sales from FRED), `canada-tire-stores` (Statistics Canada, NAICS 4413), `coverage-other-provinces` (typed claims, coverage map, retest on data published after the seal), and `fuel-economy` (EPA vehicle data through the whole flow, including a referee who sent it back for major revisions).

## Install

**Claude Code:** copy the folder into your skills directory, then start a new session.

```bash
cp -r elephant-goldfish-analyst ~/.claude/skills/
```

**Claude apps (claude.ai, desktop):** upload the zip under Settings, Capabilities, Skills, if your organisation allows custom skills.

**Any other agent:** give it `SKILL.md` as instructions and `scripts/ledger.py` as a tool. The workflow needs an agent that can run shell commands and start subagents with a fresh context.

Requirements: Python 3.9+ for the ledger. The test scripts an agent writes usually need `pandas`, `numpy` and `scipy` (the examples also use `scikit-learn`).

## Use

Ask the agent for an analysis it can stand behind, for example: "Use elephant-goldfish-analyst on `sales.csv`. I want to know what drives fall demand by region." It then follows a fixed flow (see the flow chart, or `SKILL.md`):

1. **Set up.** Write down what your team already knows (`analysis/KNOWN.md`), seal the data (`init`: a random split for cross-sectional data, by date for time series, `--panel` when there are many rows per period), and profile every column (`profile`).
2. **Confirm roles (you).** The agent proposes the dependent variable, the independent variables, keys, time, segments, and the columns to exclude because they are recorded after the outcome or calculated from it. You confirm, and it records your answer (`schema`). Forecasts and rules can never use an excluded column.
3. **Four stages, in order:** descriptive (what happened), diagnostic (why), predictive (what next), prescriptive (what to do). Each stage runs the same cycle (plan, explore, sharpen, critic review, register through the gates, run on the sealed data, blind replication, reconcile) and must be closed before the next opens.
4. **Publish.** `paper` writes `analysis/PAPER.md`, a peer-review style write-up in which every number cites the ledger. A fresh referee agent reviews it; the agent answers with revised claims and a recorded response, then a new referee reviews again. `audit` re-executes everything and writes `analysis/AUDIT.md`.
5. **Keep testing.** When new data is published:

```bash
python3 scripts/ledger.py extend new_full_file.csv
```

```bash
python3 scripts/ledger.py retest all
```

```bash
python3 scripts/ledger.py paper
```

## Before using it at work

- **Check your data policy.** The agent and its subagents read the rows they analyse, so the data goes to the model. Ask your data or IT team whether that is allowed for each dataset.
- **Keep data out of git.** The ledger copies the data into `analysis/explore.csv`, `analysis/holdout.csv` and `analysis/confirm.csv`. Work in a private folder, never in a shared repository.
- **Mask what you can.** Store, customer and SKU identifiers can be replaced with stable codes; the method only needs consistent labels.
- **Install the libraries** the agent's test scripts usually need: `pip install pandas numpy scipy scikit-learn`.
- **Confirm roles yourself.** The agent stops and asks which column is the outcome and which columns are recorded after it. That answer is yours to give, and leakage hides there.

## Working through a list of requests

The full flow is thorough and slow: a typical analysis takes 10 to 20 subagent runs (critics, testers, referees) and can hit usage limits. Triage the list first:

| Request looks like | Use |
|---|---|
| A lookup: "what were fall sales by region last year?" | Answer directly. No ledger: nothing is being inferred. |
| A pattern someone will act on: "is Alberta's rush moving earlier?" | `init` + `schema`, one or two claims, a tester each, `audit`. Skip the referee. |
| A decision with money or reputation at stake: "should we shift fall stock to October?" | The full flow: all stages, critic, testers on two models, `seeds all`, paper, referee rounds, audit. |

Keep one workspace per question (one dataset, one sealed holdout); never reuse a holdout across unrelated questions. Give every requester the paper's abstract and the audit file, not the agent's chat summary.

## Command reference

Run `python3 scripts/ledger.py <command> --help` for options.

| Stage | Commands |
|---|---|
| Set up | `init`, `profile`, `schema`, `types` |
| Each claim | `register` (lint, smoke run and mutation gate), `run`, `replay`, `goldfish` |
| Each stage | `waive`, `close`, `reopen` |
| Robustness | `seeds` (rerun under several seeds), `skip` (a claim left untested by design, such as a fixed-sequence rule) |
| Revisions | `supersede`, `withdraw`, `referee`, `respond` |
| Publish | `paper`, `report`, `audit`, `verify` |
| New data | `extend`, `retest` |

## What an auditor gets

| File | What it is |
|---|---|
| `analysis/PAPER.md` | The findings as a peer-reviewed paper: abstract, data and variable roles, methods, results by stage with each claim's scope, threats to validity, referee reports and responses, how to reproduce. |
| `analysis/AUDIT.md` | Every recorded result re-executed from its frozen script against the sealed data: pass or fail, with the ledger's head hash. Re-run it with `python3 scripts/ledger.py audit`. |
| `analysis/LEDGER.jsonl` | The append-only, hash-chained record of every claim, refusal, result, replication, review and amendment. |

## How it earns trust: the verification layers

Ordered from cheapest to dearest. Each layer catches something the ones above cannot.

| Layer | Cost | What it contains |
|---|---|---|
| 1. Structure | free | Sealed explore/holdout split (by date for time series), frozen hashed tests, one holdout look per claim, holdout budget, typed claims, prescriptive claims blocked until their support is established, hash-chained ledger. |
| 2. Static checks | instant | Data audit before sealing (gaps, duplicates, suppressed cells), a lint for future-peeking code and hard-coded files, the output contract. |
| 3. Runtime verification | seconds | Smoke run on explore data, mutation gate (the test must falsify copies of the data with the claimed pattern destroyed), holdout run, byte-identical replay, retests on newly published data. |
| 4. Agent judgment | minutes | Critic goldfish (trivial? worded beyond its test? would the decision change? right type? uses data not yet available?), tester goldfish on more than one model, reconciling disagreements. |
| 5. Human review | your time | Which insights matter, what the team already knows, field tests of prescriptive claims. |

## Insight types

Every claim declares a category and a kind, and each kind has its own standard of evidence (`python3 scripts/ledger.py types`).

- **Descriptive** (what happened): level, trend, seasonality, composition, comparison, distribution, anomaly, change point.
- **Diagnostic** (why): attribution, driver (association only), causal (needs a design and a placebo), root cause.
- **Predictive** (what next): forecast, leading indicator, classification, timing.
- **Prescriptive** (what to do): policy, allocation, trigger. Must rest on an established predictive or diagnostic claim.

The report ends with a coverage map: each kind is tested, waived with a reason (which says what data would unlock it), or not covered.

## Reading a report

| Status | Meaning |
|---|---|
| established | survived the holdout, replayed identically, every tester agreed |
| established (narrowed) | holds, but only in the narrower reading a tester stated; quote that reading |
| refuted | falsified and confirmed the same way (a finding too) |
| contested | a tester disagreed; not an insight until reconciled |
| blocked | a prescriptive claim whose supporting claim is not established |
| seed-sensitive | the verdict changes with the random seed, so it is not a finding |
| superseded | replaced by a later, better-designed test; read the later one |
| not tested | registered but deliberately not run (for example by a fixed-sequence rule) |
| held / BROKE / REVIVED on fresh data | the frozen test rerun on data published after the seal |

## Known limits

- It checks whether a pattern is real, not whether it is interesting. Relevance stays with you and the critic.
- Associations are never causes. Prescriptive claims are backtests until a field test confirms them.
- Recorded sales understate demand when stores run out, so stock-out data makes policy tests honest.
- Three rules rest on the agent's discipline alone: explore without reading the holdout, set honest thresholds, and judge novelty.
- Small samples (a handful of years) limit what any test can establish; reports say so. "Not significant" means "not detected", not "no effect".
- Not yet built: a lint for claim wording (causal words in an association, "every" where the test allows exceptions). The critic covers it for now.
