# Providers, MCP and data tools

## Local model

Use an existing model that accepts chat messages and can reliably return one JSON object. No model is downloaded by this project. Run from the repository root. Set P to a private workspace you initialized. Use the actual model identifier shown by your provider.

```sh
P="$HOME/ao-class-01"
python3 ao.py route run-team --case saas
python3 ao.py run "$P" start --provider ollama --model YOUR_LOCAL_MODEL --workers 1
python3 ao.py run "$P" run-team --provider compatible --model YOUR_LOCAL_MODEL --workers 1
```

| Choice | Default base | Path appended by the runtime | Output |
| --- | --- | --- | --- |
| offline | none | none | Deterministic worksheet |
| ollama | http://127.0.0.1:11434 | /api/chat | message.content JSON string |
| compatible | http://127.0.0.1:1234/v1 | /chat/completions | choices[0].message.content JSON string |

The default compatible address targets a local LM Studio-style server. Configure `AO_BASE_URL` to override the base. Include the API version prefix if required. Do not include the final method path. The runtime expects a non-streaming response. The Ollama adapter asks for JSON format. The compatible adapter sends messages, model, stream and max_tokens. Models requiring alternative request fields need a custom adapter. Use the smaller route first and inspect its outputs.

[Ollama chat format](https://docs.ollama.com/api/chat) · [LM Studio chat format](https://lmstudio.ai/docs/developer/openai-compat/chat-completions)

## Hosted inference

Set AO_BASE_URL to an approved HTTPS base. Set AO_API_KEY using a trusted secret manager in the execution environment. Never paste it into chat, a tracked file or a command you intend to share. The compatible adapter sends a bearer token only to the configured non-loopback service. Do not use this adapter with a local endpoint requiring authentication.

```sh
python3 ao.py run "$P" start --provider compatible --model YOUR_HOSTED_MODEL --allow-remote --max-calls 3
```

Every inference call can transmit the current brief, supplied evidence, recent project history, prior stage results and calculated metrics. Use a fictional project first. No provider receives project files in offline mode. Review AO_BASE_URL before changing providers. The remote opt-in and call cap do not control the server's own costs, retention or downstream forwarding.

## MCP over standard input and output

Use Python 3.11 for the optional SDK setup. The core CLI does not require these packages. On Windows use the virtual environment's Scripts directory. Place the virtual environment outside the checkout.

```sh
python3 -m venv "$HOME/ao-mcp"
"$HOME/ao-mcp/bin/python" -m pip install -r requirements-mcp.txt
"$HOME/ao-mcp/bin/python" -B tests/check_mcp.py
```

The smoke test starts a subprocess, negotiates a session and calls every tool. For clients accepting an mcpServers mapping, replace both example paths with absolute paths. Other clients may use a different configuration format.

```json
{
  "mcpServers": {
    "acquisition-operator": {
      "command": "/absolute/path/ao-mcp/bin/python",
      "args": ["-B", "/absolute/path/acquisition-operator/skills/acquisition-operator/scripts/mcp_server.py"]
    }
  }
}
```

| Tool | Arguments | Return value |
| --- | --- | --- |
| catalog | None | Cases, role assignments, command definitions, modes and rubric |
| team_plan | command, case, mode | Ordered stages and system prompts. Set the mode explicitly for teaching. |
| exercise | case | Synthetic brief |
| scenarios | brief | Sensitivity check, capacity, contribution and measured cohort rates |
| assessment | ratings | Weighted scores, gaps and feedback |
| audit_organizations | records, evidence, as_of, suppressions, crm | Offline audit. Use empty arrays for missing snapshots and disclose the gap. |

These tools do not accept arbitrary file paths, run shell commands, call model providers or mutate external systems. The client is responsible for passing only authorized data. For native team execution follow [handoff instructions](../adapters/README.md). [SDK reference](https://github.com/modelcontextprotocol/python-sdk).

## Research providers and business systems

| Data source | Supported path | Boundary |
| --- | --- | --- |
| Parallel | Saved response via parallel-file, or approved API request | Candidates are hints pending verification. |
| Firecrawl | Approved API request for curated public domains | Review destination and usage authorization first. |
| Hunter | Approved generic domain email hints | Confirm from an official business channel. |
| Ad platforms, GA4, stores, sheets or CRM | Authorized normalized [cohort export](../examples/cohorts.csv) via preview/import | Manual export. No live synchronization. |
| CRM or suppression list | Local audit flags --crm and --suppress | Matching and draft mapping only. No upload. |
| Other MCP tools in the host | Human-reviewed read-only evidence supplied by the host | No embedded credentials or universal vendor adapters. |

See [provider inputs and fields](../skills/acquisition-operator/references/prospecting.md). Live source adapters require their own keys and --allow-billable. Treat third-party limits, response schemas and prices as external dependencies. No social, email, CRM, ad platform, store or chat connection is established by installing this repository.
