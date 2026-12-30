# Harness adapters and native handoff

Choose the interface your host actually supports. These are portable files and a protocol. They do not install software, alter host settings or grant tool permissions.

| Host capability | What to load |
| --- | --- |
| Chat or generic LLM | [Single prompt](../portable/acquisition-operator.md). If context is tight, send SKILL.md and just the selected exercise or role. |
| Codex or another skill-aware host | The complete [skill directory](../skills/acquisition-operator), with SKILL.md at its root. Use the host's documented skill import path. |
| Repository agent | [AGENTS.md](../AGENTS.md) from the checkout root. |
| Hermes, Antigravity or OpenClaw | Use the skill folder if that installation supports it. Otherwise pass the portable instructions, run the CLI or configure MCP if available. No vendor installation path is assumed. |
| Ollama or LM Studio | [Python provider setup](../docs/INTEGRATIONS.md) for actual separate inference requests. |
| Agent orchestrator with worker support | Use the native contract below. |
| Tool-capable MCP host | Use the seven [stdio tools](../docs/INTEGRATIONS.md). |

## Native contract

1. Obtain a sanitized project brief and run the scenario check. Ask the user to select a route and confirm the worker budget. For a permissioned host, fetch team_plan with the command, case and mode. Alternatively obtain the stages with `python3 ao.py route run-team --case saas` and one role's prompt with `python3 ao.py role finance`.
2. For each stage, launch at most the approved number of workers in parallel. Give each worker its own role prompt, the same sanitized brief, evidence IDs, recent decisions, the scenario result and completed prior stages. In learning or coaching mode omit the solution. Do not expose credentials, network tools or write permissions to workers.
3. Require one [role JSON object](../docs/DATA.md) per worker. Validate each using the Python function `engine.team.check_output(response, allowed_evidence_ids)` from the skill scripts directory or implement the same schema in the host. Stop the next stage on invalid output. Keep a logical OR of all hold flags.
4. After the barrier pass completed results to the next group. Keep disagreement visible. Report who actually ran, the number of requests, hold reasons, the decision and one next test. A native host is responsible for its own memory and traces. Use the Python runner for automatic local files.
5. If the host lacks parallel agents, perform the assignments sequentially in one chat and label that limitation. Never infer background work from role names.

## Copy into an authorized host

> Use Acquisition Operator V3. My model is agency. Show me the run-team route and number of workers first. Use real independent workers only if supported and permitted by this host. Each role must cite supplied evidence IDs or mark the statement as an assumption. Do not contact anyone, spend money or write to a CRM. Preserve every unresolved hold. Finish with one test and a decision date.

A host that executes the Python CLI should run it once. Avoid launching native workers and the Python team simultaneously for the same task. See the [skill overview](https://developers.openai.com/codex/skills/) for host-specific background.
