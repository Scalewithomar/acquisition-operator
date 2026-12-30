# Acquisition Operator V2

**A practical customer acquisition workflow by Scale With Omar** · [ابدأ بالعربي](START-AR.md) · [Use terms](LICENSE.md)

Use one fictional clinic to learn how to qualify a lead, check the evidence behind a score, and calculate how many demos you can actually deliver. Then bring your own business brief to the ten acquisition exercises.

**Permission to use this material is limited to people Omar Mohamed directly shares it with**, including students in a class he shares it with. A forwarded link or public discovery does not grant permission. See the [Direct Recipient License](LICENSE.md).

## Start in a chat

1. Open the [single-file prompt](portable/acquisition-operator.md). Choose **Raw** and copy the full text, or download the file and attach it in a private chat.
2. Paste the request below after the instructions. No API keys or browsing are needed for the exercise.

> Use Acquisition Operator V2. Walk me through the fictional clinic exercise. Ask me to score the evidence before showing your answer. Then calculate how many demo slots and implementation hours we need. Use only the supplied exercise. Do not browse or contact anyone.

3. Try changing attendance to 60%. What changes, and what stays fixed? Check that you now need 25 slots and can still implement 4 accounts.

## Choose your setup

| Environment | Entry point | How to use it |
| --- | --- | --- |
| Chat model or local LLM | [Portable prompt](portable/acquisition-operator.md) | Paste as instructions or pass the UTF-8 file as a system message if supported. Allow enough context for the prompt and your inputs. |
| Agent with skill support | [Skill folder](skills/acquisition-operator) | Copy the complete `acquisition-operator` folder under the harness's skills directory. Keep `SKILL.md`, references, scripts and assets together. |
| Agent that reads repositories | [AGENTS.md](AGENTS.md) | Open the repository root and ask the agent to follow AGENTS.md. If it does not read instructions automatically, point to that file explicitly. |
| Python or custom automation | [Python scripts](skills/acquisition-operator/scripts) | Run the commands below. Read the audit JSON file for structured results. |

Text-only models can reason over supplied evidence. File access, web research, code execution and model context limits depend on your host. The Python tools run independently of the model.

## Run the offline lab

Use Python 3.9+ with timezone data for Africa/Cairo. The scripts use the standard library. If your system lacks timezone data, install `tzdata` in your Python environment. On Windows, use `py -3` in place of `python3` if needed.

Run these commands from the repository root. Use a fresh output folder each time. The scripts refuse to overwrite existing files.

```sh
python3 -B skills/acquisition-operator/scripts/funnel.py plan
python3 -B skills/acquisition-operator/scripts/funnel.py demo --on 2026-01-10
mkdir output
python3 -B skills/acquisition-operator/scripts/audit.py examples/seeds.json output/audit.json --evidence examples/evidence.json --on 2026-01-10
python3 -B skills/acquisition-operator/scripts/report.py output/audit.json output/report.html
```

Open `output/report.html` in a browser for the Arabic report. The sample should have **30/100** for evidence of fit, **50%** evidence coverage and **research** status. The booking form supports a public contact path. It tells you nothing about the clinic's buying intent. [Read the worked example](skills/acquisition-operator/references/classroom.md).

## Apply it to your own work

> My business is [business and market]. I serve [buyer] when [trigger]. My offer is [offer and exclusions]. Success means [event] by [date]. I have [budget], [sales hours] and [delivery hours]. Here is my anonymized evidence by channel and date [data]. Choose one primary channel and one supporting channel, show the assumptions and design one test with a decision date and stop rule. Draft only.

- [Ten exercises](skills/acquisition-operator/references/plays.md) cover channel planning, warm and cold outreach, lead magnets, hooks, content calendars, paid acquisition, referrals, affiliates and performance review.
- [Prospecting guide](skills/acquisition-operator/references/prospecting.md) explains evidence fields, deduplication, opt-outs, scoring and offline CRM previews. The automated rubric is specific to Egyptian centers and partners. Adapt it manually for another sector or country.
- [Funnel calculator](skills/acquisition-operator/scripts/funnel.py) uses fictional EGP amounts. Run `plan --help` for parameters. For example, `plan --show 60` changes attendance. A separate review ledger uses its own `target` field and a 30-day window. Plan flags do not change it.
- [Source adapters](skills/acquisition-operator/scripts/sources.py) can read saved Parallel results offline. Live Parallel, Firecrawl and Hunter modes require separate credentials, explicit cost approval and `--allow-billable`. They send queries or business domains to external providers. They are optional and outside the classroom exercise.

Keep real records outside the repository. Never include credentials, patient data or personal contact lists in prompts or commits. The examples are fictional. No script sends outreach or writes to a CRM. The optional `--model` switch on funnel demo and review requests a draft from an existing local Ollama service. Omit it for offline calculations.

## Check the installation

```sh
python3 -B -m unittest discover -s tests -v
```

The tests use temporary files and synthetic data. If you privately adapt the instructions, regenerate the single prompt from the root with `python3 -B portable/build.py > portable/acquisition-operator.md`.
