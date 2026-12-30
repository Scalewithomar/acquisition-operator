# Acquisition Operator V3.1

**Scale With Omar** · [ابدأ بالعربي](START-AR.md) · [Student workbook](skills/acquisition-operator/references/classroom.md) · [Documentation](docs/README.md) · [License](LICENSE.md)

How many trials does a software product need to win 24 paid workspaces? What if you can sell five projects but only deliver three? Start with the decision, calculate what it takes, then have specialists challenge your plan.

**Access terms** · Omar Mohamed grants usage permission to direct recipients, including students in a class he directly shares this with. A public or forwarded link alone does not grant permission. Read the [Direct Recipient License](LICENSE.md).

## Run on a project in Codex

[Download the full project](https://github.com/Scalewithomar/acquisition-operator/releases/download/v3.1.0/acquisition-operator-v3.1.0.zip), extract it and open the folder containing AGENTS.md in Codex. Give the session read access to the business material you want it to use. Paste this in a private session.

> Read AGENTS.md and follow /presales. Run this on one of my projects and assume missing planning inputs without asking me anything. Use available connected readers and public websites. Give me the final numbers, sources, holds, and private HTML and CSV. Do not send or change anything externally.

Codex selects a project from available evidence and prepares the inputs. The [pre-sales engine](docs/OPERATIONS.md) checks supplied websites and delivers a review queue. Your active session determines which apps it can read. If no project is accessible, expect a clearly labeled simulation. The [execution guide](skills/acquisition-operator/references/execute.md) defines the checks and fallback for other models.

## Start in two minutes

| I want to… | Start here |
| --- | --- |
| Try the numbers without installing anything | [Download the student lab](https://github.com/Scalewithomar/acquisition-operator/releases/download/v3.1.0/student-lab.html). Open the HTML file in your browser. Choose a case and change an input to see the numbers update. |
| Learn with my chat model | Attach the [portable prompt](portable/acquisition-operator.md) in a private chat with enough context. Paste the request below. |
| Install the skill in a harness | Copy the complete [acquisition-operator folder](skills/acquisition-operator) or use the [adapter guide](adapters/README.md). |
| Run a project locally | Follow the [CLI walkthrough](docs/OPERATIONS.md). Core calculations use Python 3.10+ and the standard library. |
| Connect a local model or an MCP client | Follow [providers and MCP](docs/INTEGRATIONS.md). |
| Review a student's work | Open the [instructor guide](docs/TEACHING.md) and [ratings example](examples/reviewer.json). |

> /teach — Ask what my customers pay for. Choose one exercise that matches my business. Give me the inputs and one question at a time. Wait for my answer before showing any solution. End by changing one assumption and asking whether my decision changes.

## How it works

1. **Select a business model.** Fifteen [fictional cases](docs/MODELS.md) cover recurring revenue, transactions, services, education, marketplaces and more. Separate streams for hybrid businesses.
2. **Check the numbers.** Use the calculator to estimate reach, conversion, delivery limits and the value at target. Compare measured cohorts with scenarios.
3. **Choose a team.** The [26 workflows](skills/acquisition-operator/references/team.md) draw on 30 specialist roles. The standard team uses eight core roles and adds specialists for the selected model. Independent roles can run concurrently.
4. **Challenge the decision.** A critic checks assumptions before the director summarizes the next test. Holds remain visible. Learning and coaching modes use shorter teaching routes.
5. **Keep a record.** Each private project stores its brief, dated evidence, decisions, experiments, reports and feedback outside the repository.

## First offline run

Run from the extracted repository. Choose a fresh folder outside any Git checkout. On Windows replace `python3` with `py -3` and use a path such as `"$HOME/ao-class-01"` in PowerShell.

```sh
python3 ao.py route run-team --case saas
python3 ao.py init "$HOME/ao-class-01" --case saas
python3 ao.py run "$HOME/ao-class-01" run-team
python3 ao.py dashboard "$HOME/ao-class-01"
```

Open the printed dashboard path. You should see a fictional subscription exercise requiring **300 trials → 120 activated workspaces → 24 paid workspaces**. At $25 each, the target represents $600 in new monthly recurring revenue.

Offline mode makes zero model calls. It calculates the scenario and prepares a worksheet with assignments. To generate original specialist drafts, configure an [inference provider](docs/INTEGRATIONS.md) or follow the [native handoff protocol](adapters/README.md). In chat, slash commands are prompt conventions.

## Scope

- Five modes cover learning, coaching, consulting, drafting and a bounded internal review cycle.
- The browser lab is a local calculator and team explorer. Its interface supports English and Arabic. Role descriptions, case names and some technical terms remain in English.
- The optional MCP server exposes seven tools. Source adapters support saved results and opt-in external research. Aggregate CSV/JSON import works with normalized exports.
- No live outreach, CRM mutations, ad spend, scheduled jobs or customer-facing services are enabled. Hosted model calls and external research can send data and incur charges.
- The B2B audit, ten playbooks, private HTML reports and sales ledger from V2 remain available. [See migration notes and tests](docs/MAINTENANCE.md).

[Full manual](docs/README.md) · [Project files](https://github.com/Scalewithomar/acquisition-operator/archive/refs/heads/main.zip) · [Arabic guide](START-AR.md)
