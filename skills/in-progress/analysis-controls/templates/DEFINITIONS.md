# Data definitions

The single source of truth for what the data means. The AI may only use metrics defined here; a request that needs a new metric gets a new entry, approved by a person, before any pull. Every correction in CORRECTIONS.md that was about meaning ends up here.

## Metrics

### <metric_name>
- **Definition:** <in words, e.g. sales after returns and discounts, before tax>
- **Formula / SQL:** <the exact expression, e.g. SUM(gross_sales - returns - discounts)>
- **Grain it is valid at:** <e.g. store x day; never sum across X>
- **Trusted source to reconcile to:** <report or dashboard, owner>
- **Owner:** <who decides what it means>

## Tables

### <table_name>
- **Grain:** <one row per ...>; **primary key:** <columns>
- **Coverage:** <date range, regions, channels it covers; known gaps>
- **Refresh:** <how often, how late data arrives, whether history is restated>
- **Joins:** <safe join keys; joins that fan out>

## Known traps

| Trap | Where | How to handle it | Found (date, request) |
|---|---|---|---|
| <e.g. two stores closed for renovation> | <store ids, dates> | <exclude from comparable-store metrics> | <date, request> |
| <e.g. data missing for a region in a month> | | <treat as missing, never as zero> | |
| <e.g. one-off promotion or event> | | | |
