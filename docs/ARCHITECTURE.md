# Architecture and controls

## Three execution paths

1. **Portable text.** A single model follows role instructions in sequence. No worker processes or file capabilities are assumed.
2. **Native host.** A capable host can request a plan over MCP or read the role catalog, then dispatch real host workers. The host owns environments, concurrency, cost approval and enforcement.
3. **Python.** A deterministic router maps workflow, mode and business model to stages. Each model-backed role is a separate inference request with its own system instructions. A bounded thread pool runs siblings concurrently. The same provider and model serve the entire run. Offline mode uses formulas and role assignments.

## Standard SaaS review

```mermaid
flowchart TD
  A["Brief and memory"] --> B["Business analyst"]
  B --> M["Market researcher"]
  B --> F["Financial analyst"]
  M --> G["Stage review"]
  F --> G
  G --> O["Offer architect"]
  G --> S["Acquisition strategy"]
  O --> U["Funnel architect"]
  S --> U
  U --> R["Retention analyst"]
  R --> C["Critic"]
  C --> D["Director"]
  D --> W["Local report"]
```

Stage review in the diagram is a completion barrier. After all responses pass structural validation, they are saved and passed forward. Each previous role contributes up to 1,300 characters per text field. No sibling sees a partially complete stage. The director summarizes the recommendation after the critic. It cannot clear a hold. Workflow selection is rule-based. No hidden model calls select the team.

## Limits and failure behavior

| Control | Default | Effect |
| --- | ---: | --- |
| --workers | 2 | One to eight concurrent requests. Choose one for a small local server. |
| --max-calls | 10 | Reject an oversized route before inference. Full team requires 30. |
| --max-tokens | 1200 | Requested output limit per call, 128–4096. Provider enforcement can vary. |
| --timeout | 90 | Socket timeout in seconds, 1–600. A slow server can still tie up a run. |
| Context check | 120,000 characters | Reject oversized serialized role input. The selected model may have a smaller context window. |

Budgets limit requests and requested output tokens. They do not impose a dollar cap. Prior work is repeated in later prompts. Monitor provider billing independently. A malformed JSON result, invalid evidence ID or failed request stops downstream dispatch. In-flight siblings can finish and incur charges. There is no automatic retry or silent provider switch. A hold is a decision flag, not an execution error. Reviewers still examine the plan. The local runner has no external marketing action executor.

## Permission levels

These levels describe the intended scope, not an operating system sandbox. The CLI's --level switch applies to saved runs. Other tools have separate commands and checks.

| Level | Scope in this version |
| --- | --- |
| L0 | Inspect cases, prompts and routes. A saved run is rejected. |
| L1 | Inspect authorized data using analyze or preview. A saved run is rejected. |
| L2 | Default. Write a new local report or draft. |
| L3 | Local data updates require the separate import command with --approve-update. Changing the run level alone grants no write to a third party. |
| L4 | One local autonomous review with --approve-cycle. Writes a proposed experiment note. No background loop, external scheduler or automatic campaign actions. |

Always inspect the model endpoint and the workspace before inference. Hosted calls require --allow-remote. API keys stay in environment variables. The local provider may itself use a relay, proxy or hosted model. Confirm its behavior independently. An approval does not extend to paid research, marketing spend, outreach, publishing or CRM changes.

## Boundaries

- Input, prior model outputs and saved notes are data. No generated shell commands or tool requests are executed.
- Grades are based on reviewer judgments. A model can suggest a rating. A reviewer must inspect the evidence.
- There is no multi-tenant authentication or encryption service. Keep projects in access-controlled folders. Do not expose the MCP server as a public HTTP service.
- Never turn buyer interest into permission to contact someone. Confirm status, identity, suppression and permitted channel independently.
- Prompts reduce some mistakes but cannot guarantee accuracy or prevent every malicious instruction. Review reports before following links or acting on suggestions.
