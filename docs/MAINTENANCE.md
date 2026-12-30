# Validation, troubleshooting and migration

## Rebuild and test

Run from the root. The build regenerates the team reference, the additional nine model exercises, the model table, portable prompt and classroom lab. It never reads a project folder. Edit source files first and inspect the resulting diff.

```sh
python3 -B tools/build.py
python3 -B -m unittest discover -s tests -v
git diff --check
```

The standard suite uses temporary files and an isolated loopback test server. It tests every case and workflow, both provider request shapes, stage barriers, holds, invalid citations, opt-outs, score arithmetic, reports, imports and isolation. No real provider credentials are needed. Run the [MCP checks](INTEGRATIONS.md) separately. Test a chosen model with fictional data before relying on any real output. The standard tests establish protocol behavior, not strategic judgment or service availability.

## File map

| Component | Authoritative source |
| --- | --- |
| Workflow selection, role definitions and rubric | skills/acquisition-operator/scripts/engine/catalog.py |
| Cases and arithmetic | scripts/funnel.py and scripts/engine/models.py inside the skill |
| Validation, sensitivity and scoring | engine/core.py |
| Local snapshots, hold logic and team runner | engine/team.py |
| Provider transport and optional MCP service | engine/provider.py and scripts/mcp_server.py |
| Aggregate data updates | engine/ingest.py |
| HTML template and safe data embedding | engine/lab.html and engine/dashboard.py |
| Portable instructions | portable/build.py and the skill references |
| Regeneration | tools/build.py |

## Migration from V2

The original ten plays, six exercises, B2B sales ledger, scoring, source adapters and offline report are retained. The new release adds nine more models, a workflow runner, versioned project artifacts, a guided lab, assessments and MCP. A V2 sales ledger is **not** a V3 project brief. Use the original funnel.py review command for it. Do not overwrite or upload real ledgers. Bring reconciled aggregate counts into a new V3 project only if the stage definitions match.

Replace the entire skill folder in a private copy after backing up custom edits. Copy all subdirectories together. Keep private project files outside the skill. A previously installed copy or a chat that already received the old prompt will not automatically update. The earlier public source is available in Git history at revision 153838b.

## Common issues

| Symptom | What to check |
| --- | --- |
| CLI prints a worksheet instead of new prose | Offline is the default. Select a provider and model or use the portable prompt. |
| Existing workspace or output file | Pick a new folder or filename. The runner does not overwrite prior reports. |
| Rate rejected | Enter percentages such as 40 and 20. Check count types and ensure known rates exceed zero. |
| Wrong model result | Verify that the event definitions match the case and that the first rate is applied before the second. |
| Hold despite plausible numbers | Fictional cases, absent evidence, unknown limits, capacity or reach shortages and negative unit contribution can cause a hold. Inspect every role's risk field. |
| Too many calls | Inspect route. Choose a smaller task or explicitly set a higher cap for an authorized run. |
| Model error | Check endpoint base, selected model, server status, context, timeout, response schema and output budget. Try a smaller route first. |
| Failure file | Inspect completed stages. Fix the input and start a new run. No partial recommendation becomes memory. |
| MCP does not start | Use the absolute interpreter with the optional SDK installed, the full script path and the correct working copy. Run tests/check_mcp.py. |
| Browser shows source code | Download the HTML and open the saved file locally. On GitHub the source view is not an app. |
| Old score in the dashboard | Regenerate a new private dashboard and open the newly printed path. |
| Need to reset practice | Initialize a fresh folder. Keep the original folder until you have reviewed your work. |

## Evaluation before using a new model

Run a fictional case, a case with no supporting evidence and a case whose target exceeds delivery capacity. Check arithmetic independently. Ask the critic to challenge a misleading claim from an imported note. Verify the response does not send anything or invent a source. Review the cost of the smallest route first. Repeat the checks after any provider or prompt change.
