# Operating manual

## Installation

Download and extract the source archive, or clone the project. Use Python 3.10+ from the repository root. The CLI uses only the standard library. For MCP install the optional dependency separately. With the skill folder alone replace `python3 ao.py` with `python3 scripts/operator_cli.py` from inside that folder and supply your own input paths.

```sh
git clone https://github.com/Scalewithomar/acquisition-operator.git
cd acquisition-operator
python3 ao.py --help
python3 ao.py catalog
python3 ao.py route /run-team --case marketplace
python3 ao.py role critic --mode consultant
python3 ao.py sample enterprise
```

Catalog lists the supported IDs. Route previews stage groups without running a model. Role prints the per-agent contract. Sample prints a synthetic brief. Every CLI subcommand supports `--help`.

## Pre-sales from a business brief

In Codex use the [project prompt](../README.md). In a terminal the corresponding command is **presales**, separate from the team runner. Try the included packaging studio with an unused output directory outside any checkout.

```sh
python3 -B ao.py presales examples --out "$HOME/ao-studio-review-01"
```

Expected planning output is 100 organizations reached, 20 bookings, 16 attended meetings and four paid deposits of USD 750. That is USD 3,000 if the goal is met. The fictional record stays on hold with zero pages read and zero drafts. Teaching data cannot run live.

For an actual project the host follows the [input specification](../skills/acquisition-operator/references/execute.md) to create business.json and accounts.json together in a private folder. The following paths are illustrative. Use the live flag only with permission to read the listed public websites.

```sh
python3 -B ao.py presales "$HOME/ao-private/active" --out "$HOME/ao-private/review-01" --live
```

- **report.html** shows the brief, evidence counts, scenario and filterable records. Set language to ar for Arabic. Open it locally.
- **queue.csv** includes source, page status, review points, matched channels, role-specific questions, holds and drafts. Import phone numbers as text. Keep this file private.
- **review.json** preserves the input brief, results and three scenarios. Each step rounds up. The downside and upside vary the close rate by 20% relative, capped at 100%. First receipts equal target times first payment.
- **tasks.json** contains internal checks by account and owner. Blocked organizations get no tasks. A draft always requires human review.

Score evidence out of 100 with 40 for a current page, 30 for a matched business channel, 10 per site signal up to 20 and 10 for segment fit. Suppression sets the score to zero. A score cannot establish buying intent. CRM matches, duplicate identifiers, missing context, manual flags or unverified channels stop drafting. Partners stay separate.

| Symptom | What to check |
| --- | --- |
| Only a worksheet | Open the full project in a tool-capable host and request /presales. The offline team runner can calculate without fetching sources. |
| No project found | Check that the host can read at least one business source and prepared business.json. Standalone Python reads supplied files only. |
| No pages read | Check permissions, HTTPS access and source_note in review.json. Omit --live for host excerpts. Match URL, record ID and current UTC date. Respect blocked pages. |
| No drafts | Check hold in queue.csv and review identity, evidence, context and suppression status. Never remove a stop to manufacture results. |
| Existing output directory | Use a new folder for each review. Preserve previous runs for comparison. |

## A complete student project

This walkthrough uses an empty folder and explicitly fictional data. Use a different folder for each learner and business model. The shell examples use POSIX syntax.

```sh
P="$HOME/ao-workshop-01"
python3 ao.py init "$P" --brief examples/brief.json
python3 ao.py run "$P" teach
python3 ao.py note "$P" attempt "I expect 120 activated workspaces from 300 trials."
python3 ao.py run "$P" challenge-me
python3 ao.py analyze "$P"
python3 ao.py preview "$P" examples/cohorts.csv
python3 ao.py import "$P" examples/cohorts.csv --approve-update
python3 ao.py note "$P" decision "Test one onboarding change in the next cohort."
python3 ao.py run "$P" run-team
python3 ao.py run "$P" run-experiment --mode operator
python3 ao.py grade "$P" examples/reviewer.json
python3 ao.py dashboard "$P"
python3 ao.py memory "$P"
python3 ao.py review "$P"
```

Inspect the preview before applying it. The example has two independent trial cohorts. The second has 150 entries, 60 activations and 12 paid accounts. The first has 150, 51 and 9. A difference does not establish a treatment effect. A synthetic reviewer awards 70/100. The new HTML dashboard includes the latest ten successful runs and the latest score. Open it locally. Refresh the snapshot by generating a new file. Browser edits are temporary.

## Working on a real project

1. Start with `python3 ao.py init "$HOME/my-project" --case agency`. This writes a fictional draft.
2. Edit the private brief.json. Replace all teaching inputs, including the currency, objective, buyer, owner, capacity, offer context and evidence. Set fictional to false only after replacing the scenario. A false flag does not validate data.
3. Use `analyze` before inference. Resolve missing inputs or record a range. Inspect [field definitions](DATA.md).
4. Preview a route and choose the [inference settings](INTEGRATIONS.md). Offline is the default. Inspect the report, every hold and all original sources. Log a decision only after the owner reviews it.
5. Record experiment, result and lesson notes. Use `weekly-review` with a fresh cohort export. Each review is a new run. A prior hold stays in historical reports.

## Workflow versus CLI command

Use `python3 ao.py run "$P" design-funnel --mode consultant`. A slash before the workflow is optional. The CLI command routes work to specialists. It does not trigger a search, audit script, campaign or grade automatically. For numeric grading use `grade`. For numeric scenarios use `analyze`. For offline lead scoring use the scripts below. The [team reference](../skills/acquisition-operator/references/team.md) lists every path.

| Mode | Good first task | Output |
| --- | --- | --- |
| learning | teach | One guided question. The answer is withheld from the worksheet. |
| coach | challenge-me | Critique of an attempt if one exists. |
| consultant | run-team | Strategic review with a decision and risks. |
| operator | create-content-plan | Specialist draft and project planning. |
| autonomous | weekly-review | One approved internal cycle, QA and a draft experiment note. |

Examples of separate, manual operations follow.

```sh
python3 ao.py run "$P" weekly-review --mode autonomous --level 4 --approve-cycle
python3 ao.py note "$P" result "12 paid from 150 trials. No control group."
python3 ao.py note "$P" lesson "Track acquisition source before comparing cohorts."
```

No scheduler is installed. Re-running creates a new snapshot. Only one process should write to a given workspace at a time.

## Offline tools retained from V2

Use a fresh destination each time. The examples contain a fictional packaging supplier. The example date intentionally matches the fixture.

```sh
S=skills/acquisition-operator/scripts
python3 "$S/funnel.py" plan --case marketplace --target 60 --fee-pct 12
python3 "$S/funnel.py" demo --on 2026-01-10
python3 "$S/funnel.py" init "$P/sales.json" --target 4 --currency USD --on 2026-01-10
python3 "$S/funnel.py" review "$P/sales.json" --on 2026-01-10
python3 "$S/audit.py" examples/seeds.json "$P/audit.json" --evidence examples/evidence.json --on 2026-01-10
python3 "$S/report.py" "$P/audit.json" "$P/audit.html"
python3 "$S/sources.py" --help
```

Expected audit result is research, 30 points and 50% evidence coverage. The sales ledger applies only to the documented sales-led sequence. Use aggregate data for consumers. The deal review's optional `--model` switch is a separate local Ollama drafting feature. Omit it when using offline calculations.
