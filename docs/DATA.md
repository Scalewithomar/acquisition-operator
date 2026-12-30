# Data contracts and private memory

## Brief

Generate a valid template with `python3 ao.py sample CASE`. [Example](../examples/brief.json). Files use UTF-8. CLI input reads are limited to 2 MB. Do not add credentials or unrelated fields.

| Field | Type and meaning |
| --- | --- |
| name, goal, owner, buyer, language | Nonempty strings. Use a role or alias as owner. Include the decision date in the goal. |
| case | One of the [15 case codes](MODELS.md). |
| fictional | Boolean. True marks the entire exercise as synthetic and forces a hold. |
| inputs | Exact keys below. Supply assumptions even if observations exist. The tool never silently learns a new rate. |
| evidence | Up to 50 objects with unique id, source, date and fact. Use ISO dates on or before today UTC. IDs use letters, digits, hyphen or underscore, up to 48 characters. |
| observations | Supply distinct cohort labels, source_id matching evidence, and integer entry ≥ middle ≥ outcome ≥ 0. Each row represents a separate, comparable population. |
| variable_cost | Optional nonnegative cost per outcome on the same basis as the scenario value. |
| acquisition_budget | Optional nonnegative total for the window. Budget per target unit is a planning ratio. |

Inputs require target (positive integer), rate1 and rate2 (percentages above 0 up to 100), available (entry count), capacity (outcome count), price (positive value), currency (uppercase three-letter code or UNIT). Use integer counts. A null capacity is accepted only when the selected template has no limit. Marketplace also requires fee_pct from 0 through 100. Its price represents transaction value. A currency label changes no amounts.

## Normalized exports

Use [this CSV example](../examples/cohorts.csv) or a JSON array with the same keys. Each row needs id, date, source, fact, cohort, entry, middle and outcome. Supply whole counts without separators. Normalize your authorized export first. Include no names, contact details or raw CRM records. Dates and sources are supplied by the operator. Extra columns are ignored. Unknown IDs, duplicate cohort labels, repeated evidence IDs and inconsistent counts stop the import. Blank or zero denominators produce no invented rates. Import appends observations to the brief, creating a dated backup before replacing the file.

## Project folder

| Item | Contents |
| --- | --- |
| brief.json | Current source of truth. Review changes before each run. |
| before-*.json | Prior brief before an approved local import. To recover, copy a backup to a fresh project via init --brief. |
| memory/*.json | Dated events. Supported kinds include decision, lesson, experiment, result, constraint, attempt, offer, channel, competitor, segment, product and funnel. |
| runs/ID/config.json | Stage order, mode, provider, model, workers, level and planned call budget. No API keys. |
| runs/ID/snapshot.json | Brief plus the 12 latest memory events and most recent completed summary. |
| runs/ID/ROLE.json | Validated output from one completed specialist. |
| runs/ID/analysis.json | Scenarios and cohort counts. Omitted for teaching routes. |
| runs/ID/report.md and summary.json | Human worksheet or model report and machine-readable completion record. |
| runs/ID/failure.json | Incomplete attempt. Completed stages are retained but the run is excluded from memory. |
| assessments/*.json | Reviewer ratings, point allocation, improvement areas and change since last submission. |
| dashboard-*.html | Private snapshot with the current scenario, recent summaries and assessment data. |

## Model response schema

Each call must return a single JSON object. The example below is illustrative.

```json
{
  "finding": "The target needs 300 trials.",
  "deliverable": "Test a prefilled report with one comparable cohort.",
  "risk": "A different traffic mix could change activation.",
  "next": "Product owner reviews activation after 100 trials per variant.",
  "evidence_ids": [],
  "hold": true
}
```

All four text fields are required and limited to 12,000 characters each. Use only evidence IDs present in the brief. Use an empty array for hypotheses. A valid citation ID cannot prove a claim. Compare the original source and its date before relying on the conclusion. The host must validate the substance separately.

## Portability

Copy the private workspace as a unit to another trusted device outside a checkout. The code uses no centralized database or remote synchronization. Files are plain text. Use appropriate device storage and backup protections. Keep generated reports private even if the repository is public.
