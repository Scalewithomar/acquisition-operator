# Acquisition Operator V2

**A practical customer acquisition workflow by Scale With Omar** · [ابدأ بالعربي](START-AR.md) · [Use terms](LICENSE.md)

Start with what the customer pays for. A designer can sell app subscriptions, custom projects or downloadable templates. Those three businesses need different sales calculations.

**Permission to use this material is limited to people Omar Mohamed directly shares it with**, including students in a class he shares it with. A forwarded link or public discovery does not grant permission. See the [Direct Recipient License](LICENSE.md).

## Pick a business model

| Payment model | Case code | What you will decide |
| --- | --- | --- |
| Monthly SaaS subscription | [saas](skills/acquisition-operator/references/classroom.md#saas-subscription) | Can better activation reduce the trials needed for 24 paid workspaces? |
| Physical e-commerce | [ecommerce](skills/acquisition-operator/references/classroom.md#physical-e-commerce) | Will more visitors help when inventory is limited? |
| Project-based services | [agency](skills/acquisition-operator/references/classroom.md#project-based-agency) | How many deposits can the team accept for this month's starts? |
| Live course | [cohort](skills/acquisition-operator/references/classroom.md#cohort-based-education) | Would better attendance solve a teaching capacity problem? |
| One-time digital sale | [digital](skills/acquisition-operator/references/classroom.md#one-time-digital-product) | How many refunds can you absorb while keeping 40 sales? |
| Transaction commission | [marketplace](skills/acquisition-operator/references/classroom.md#two-sided-marketplace) | How much of the money buyers pay belongs to the platform? |

## Start in a chat

1. Copy the [single-file prompt](portable/acquisition-operator.md) using **Raw**, or attach the file to a private chat. No API keys, browsing or Python are required for this exercise.
2. Choose a code above and replace `[case]` in this message.

> Coach me through [case]. Give me the problem without the solution. Ask one question at a time and wait for my answer. Start with what counts as a sale, then work backward through conversion rates. Give hints before corrections. End by changing one input and ask whether my decision changes. Use only the fictional data. Do not contact anyone.

3. Open the [worked exercises](skills/acquisition-operator/references/classroom.md) and expand your solution when ready. For a hybrid business, work through each revenue stream separately.

## Choose your setup

| Environment | Entry point | How to use it |
| --- | --- | --- |
| Chat model or local LLM | [Portable prompt](portable/acquisition-operator.md) | Paste as instructions or pass the UTF-8 file as a system message if supported. Allow enough context for the prompt and your inputs. |
| Agent with skill support | [Skill folder](skills/acquisition-operator) | Copy the complete `acquisition-operator` folder under the harness's skills directory. Keep `SKILL.md`, references, scripts and assets together. |
| Agent that reads repositories | [AGENTS.md](AGENTS.md) | Open the repository root and ask the agent to follow AGENTS.md. If it does not read instructions automatically, point to that file explicitly. |
| Python or custom automation | [Python scripts](skills/acquisition-operator/scripts) | Run the commands below. Read the audit JSON file for structured results. |

Text-only models can reason over supplied evidence. File access, web research, code execution and model context limits depend on your host. The Python tools run independently of the model.

## Run the offline lab

Use Python 3.9+ with the standard library. Date defaults use UTC. On Windows, use `py -3` in place of `python3` if needed.

Run these commands from the repository root. The first two compare 40% and 30% activation. Check that the required trial count rises from 300 to 400. Substitute any case code from the table.

The remaining commands demonstrate the optional B2B ledger and organizational audit using a fictional packaging supplier as a potential agency client. Use a fresh output folder each time. The scripts refuse to overwrite existing files.

```sh
python3 -B skills/acquisition-operator/scripts/funnel.py plan --case saas
python3 -B skills/acquisition-operator/scripts/funnel.py plan --case saas --rate1 30
python3 -B skills/acquisition-operator/scripts/funnel.py demo --on 2026-01-10
mkdir output
python3 -B skills/acquisition-operator/scripts/audit.py examples/seeds.json output/audit.json --evidence examples/evidence.json --on 2026-01-10
python3 -B skills/acquisition-operator/scripts/report.py output/audit.json output/report.html
```

Open `output/report.html` in a browser for the Arabic report. The sample should have **30/100** for evidence of fit, **50%** evidence coverage and **research** status. A quote form gives buyers a way to reach the supplier. It tells you nothing about whether the supplier wants to hire the agency. [Read the worked example](skills/acquisition-operator/references/classroom.md).

## Apply it to your own work

> My business is [business and market]. I serve [buyer] when [trigger]. My offer is [offer and exclusions]. Success means [event] by [date]. I have [budget], [sales hours] and [delivery hours]. Here is my anonymized evidence by channel and date [data]. Choose one primary channel and one supporting channel, show the assumptions and design one test with a decision date and stop rule. Draft only.

- [Ten exercises](skills/acquisition-operator/references/plays.md) cover channel planning, warm and cold outreach, lead magnets, hooks, content calendars, paid acquisition, referrals, affiliates and performance review.
- [Prospecting guide](skills/acquisition-operator/references/prospecting.md) explains evidence fields, deduplication, opt-outs, scoring and offline CRM previews. Score business accounts and referral partners only. Confirm the target criteria before setting `fit_confirmed`. Use anonymous aggregate counts for consumer funnels.
- [Funnel calculator](skills/acquisition-operator/scripts/funnel.py) uses fictional 30-day USD scenarios. Override `--target`, `--rate1`, `--rate2`, `--available`, `--capacity`, `--price` and marketplace `--fee-pct` as needed. Rates are percentages. `--currency` labels your amounts without converting them. `value_at_target` assumes the goal is met even when there is a capacity gap. An unspecified cap means capacity is unknown.
- The optional B2B sales ledger tracks one sales process with meetings and contracts. Use `funnel.py init FILE.json --target 4 --currency USD` to start a private ledger and `funnel.py review FILE.json --on YYYY-MM-DD` to review it. Use the [ledger fields](skills/acquisition-operator/references/plays.md#sales-led-b2b-ledger-only) only if the stages match your business.
- [Source adapters](skills/acquisition-operator/scripts/sources.py) can read saved Parallel results offline. Live Parallel, Firecrawl and Hunter modes require separate credentials, explicit cost approval and `--allow-billable`. They send queries or business domains to external providers. They are optional and outside the classroom exercise.

Keep real records outside the repository. Never include credentials, sensitive personal data or personal contact lists in prompts or commits. The examples are fictional. No script sends outreach or writes to a CRM. The optional `--model` switch on funnel demo and review requests a draft from an existing local Ollama service. Omit it for offline calculations.

## Check the installation

```sh
python3 -B -m unittest discover -s tests -v
```

The tests use temporary files and synthetic data. If you privately adapt the instructions, regenerate the single prompt from the root with `python3 -B portable/build.py > portable/acquisition-operator.md`.
