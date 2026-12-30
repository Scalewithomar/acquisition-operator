# Codex execution contract · 3.1

When the user says “run this on one of my projects and assume all inputs without asking me for anything and give me the final output”, **do the work now**. Treat similar Arabic and English requests as /presales. Default to one end-to-end business review. Do not stop after onboarding, send a tutorial, or ask the user to select an agent. Explicit learning requests still use /teach.

## 1 · Select and define the business

Use the user's specified project first. Otherwise find relevant evidence in active project documents, accessible business plans, recent authorized sheets, connected knowledge or meeting tools. Inspect the most recent matching source before relying on past context. Choose the clearest offer with a reachable buyer and a current goal. Prefer an active business with evidence over a classroom example. State the selection reason. Avoid unrelated personal files, credentials and other clients' raw data.

Define seller, paying buyer, target market, trigger, offer, exclusions, price or first payment, decision role, measurable paid event, time window, channel and delivery limit. Tag each as observed, user-defined, assumed or unknown. Make sensible low/base/high assumptions for absent **planning** inputs. When no business evidence is accessible, choose a fictional case and deliver a numeric simulation, explicitly saying no personal project was available. Never invent actual revenue, contact information, approval, source references or buyer intent. No questions when assumptions were requested.

## 2 · Execute available tools

Inventory actual tools in the host. Use the relevant connected reader before asking for exports. Prefer a current business plan plus a sales source. Record source, timestamp, usable rows and exclusions for every read. No live writes, paid calls or secret requests.

| Need | First useful action | Fallback |
| --- | --- | --- |
| Business context | Search current project files, Drive, Library or Notion by exact business name. Read the relevant plan. | Use the supplied brief or recent user-stated context. |
| Existing pipeline | Read header and required columns of the authorized Sheets or CRM view. Check market, role, duplicates, opt-outs, last contact and age. | Use CSV/JSON. Mark missing CRM and suppression coverage explicitly. |
| Lead discovery | Search the web and business directory in the selected market. Open first-party contact or product pages. | Use supplied organization URLs, a saved provider result or an approved source adapter. Never pretend a missing search ran. |
| Prospect enrichment | Match a public organization phone or business email against the dated official page. Record a minimal observation and an unanswered question. | Hold a missing or conflicting channel for manual review. Respect site restrictions. |
| Conversion metrics | Read an approved analytics, store or aggregate sales export for one aligned cohort. | Supply a labeled scenario. Unknown performance stays unknown. |
| Qualification | Use the Python presales command below, or MCP presales_review with current page excerpts. | If only chat tools exist, apply the same checks manually and show source links and counts. |

Aim for a small verified batch, usually 5–10 new organizations plus the relevant existing list up to 50 total. Prioritize quality over a quota. Count new organizations separately. Deduplicate by domain, name and business channels. Do not merge buyers, referral partners and out-of-scope accounts. For a consumer business analyze aggregate demand, use partners for organization research and avoid profiling private customers.

## 3 · Run the calculation and build files

Codex with file access should create the input files itself in a new private directory outside the checkout. Do not delegate file preparation to the user. Never publish private data with the skill. Inside the skill folder run:

```sh
python3 -B scripts/operator_cli.py presales PRIVATE_INPUT_DIR --out FRESH_PRIVATE_OUTPUT_DIR --live
```

From a complete checkout the equivalent is `python3 -B ao.py presales PRIVATE_INPUT_DIR --out FRESH_PRIVATE_OUTPUT_DIR --live`. Use --live only for nominated public business URLs when the user has authorized public research. It reads up to 50 pages, follows same-domain HTTPS redirects and does not submit forms. For a host with access to the official page text but no direct network, pass supplied pages and omit --live. The command accepts one business.json, its folder or a parent with one subfolder per project. With several briefs it chooses the highest numeric priority then newest modification time.

Create **business.json** from source evidence. Use this structure, replacing the sample assumptions and labels. Rates are percentages from distinct reached companies to scheduled discussions, scheduled to attended, and attended to paid.

```json
{"name":"Example studio","offer":"Design pilot","buyer":"Suppliers","market":"Regional","owner":"Project lead","buyer_role":"Operations lead","partner_role":"Account director","language":"en","success":"Paid first deposit within 30 days","target":4,"rates":[20,80,25],"first_payment":750,"currency":"USD","priority":1,"accounts":"accounts.json","checks":["Document the source and reasoning for every assumption here."]}
```

Use a JSON array in **accounts.json** with stable id, organization name, kind (buyer or partner), official HTTPS url, fit_confirmed, origin, fact, question, optional phone, email, hold, stop and dnd. Only set fit_confirmed after checking the chosen segment. Use international phones or explicitly set calling_code and trunk as strings when the country is known. Avoid personal contacts. If a source provides a new business phone, review and put it in the appropriate input row before matching. Never guess a phone prefix.

```json
[{"id":"B01","name":"Paper Kite Supply","kind":"buyer","fit_confirmed":true,"origin":"official website","url":"https://paper-kite.example.org/","email":"sales@paper-kite.example.org","fact":"A public quote form is visible.","question":"How do you track quotes waiting for a decision?"}]
```

Optionally set business.json keys **crm**, **suppress** and **pages** to adjacent file names. CRM records need a usable organization identity and optional dnd or stop flags. Suppression rows can also use the candidate ID. Page rows require the same id and url, today's UTC date and text with a minimal authorized first-party excerpt (41–15,000 characters). The host is responsible for provenance. Supply only genuine evidence. Fresh direct reads take precedence over excerpts. A page match means publication only.

For self-service funnels use `scripts/funnel.py plan --case CASE` with relevant overrides or calculate the buyer journey directly. Do not force consumer traffic through a meeting funnel. Keep any partner-sales estimates separate.

## 4 · Return results, not a list of instructions

- Lead with project, business definition, decision and source coverage. Include a numerical result in the answer itself.
- Separate measured activity, reviewed accounts and modeled outcomes. Show numerator, denominator and date. Unknown pipeline outcomes are not zero.
- List review counts, new and existing sources, matched business phones and emails, unique organizations, held records, reasons, and remaining checks. Never count a sourced account as contacted or qualified.
- Show three account-specific priorities, public source links, role to verify, observed fact, unanswered question and next action. Prepare drafts only where allowed. Include the actual private HTML and CSV when file tools are available.
- Show the assumptions, required reach, scheduled meetings, attended meetings, paid target, first receipts if met and workload constraint. Give the first 72-hour test, owner, stop rule and a manual review before any outreach.
- State what ran, which reads failed, which tools are unavailable, and what remains unsent. No live messaging, CRM actions, paid lookups or background processing.

## Optional direct Sheets read

Prefer the host's connected reader when available. If the user has configured AO_SHEET_ID and AO_SHEETS_TOKEN locally and nominated a normalized sheet range, the CLI can read it directly. Never print or request the secret. Add `--sheet-range 'Accounts!A1:H51'` to replace accounts.json with a header and up to 50 rows (id, name, kind, url, fit_confirmed, fact, question, email). Optionally add `--crm-range 'CRM!A1:D500'` to supplement the local snapshot with name, phone, email, dnd from the same workbook. Adjust to the approved ranges. Keep opt-outs in scope and disclose any coverage gaps. These flags do not enable website access. Use --live separately if authorized.
