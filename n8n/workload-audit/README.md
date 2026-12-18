# Which AI workloads have a backup inside the budget?

A catalog team expects 10,000 image reviews. Its usual text model cannot see images. Two approved replacements support vision. With a $45 limit, which is affordable? Run the example to see a per-workload answer and a reason for every rejected backup.

## Try it in n8n

1. Download [audit.json](audit.json) and [workflows.csv](workflows.csv). Import the JSON into a new, inactive workflow. The example uses built-in n8n nodes. It was tested with n8n 2.50.12.
2. Select **Execute workflow**. Upload the sample CSV in the test form. Open the returned file, called `workload-audit.csv`.
3. Find **Catalog photos**. In the [sample result](sample-report.csv) the primary lacks vision. At the example rates, Gemini costs $48.00 and Sonnet costs $40.50. The latter leaves $4.50. Change the budget to 40 and repeat. If the rates are unchanged, neither backup fits.
4. Try **Helpdesk**. Its forecast exactly meets the budget. Add an approved backup or reduce the budget by one microdollar and check the new decision.

The sample report is a dated example using a public catalog snapshot from December 18, 2026. Available models, routes, limits and prices can change.

## Prepare a workload file

Use UTF-8 comma-separated CSV, up to 128 KiB and 250 workloads. Keep the eight columns in this order. Quote a name containing a comma. Use a neutral label such as `Tickets 1` instead of private names or prompts.

| Field | What to enter |
| --- | --- |
| `workflow` | Unique name ignoring case, 1–64 ASCII characters. Start with a letter or digit. The remaining characters can also include spaces, periods, commas, parentheses, underscores, slashes or hyphens. |
| `primary` | One exact `provider/model` ID from the [public model catalog](https://darkapi.ai/api/v1/models). |
| `approved_fallbacks` | Up to five other IDs in preference order, separated by `\|`. Leave empty to audit the primary alone. |
| `calls` | Requests for the chosen period. Pick one period per workload. |
| `input_tokens` | Estimated input per request, including system instructions, tool definitions and other overhead. |
| `output_tokens` | Planned output per request. Counts in all three count fields must be whole numbers from 1 to 99,999,999. |
| `budget_usd` | Total for the same period, such as `45` or `0.098300`. Use up to eight whole digits and six decimals. Enter zero to flag every billable candidate. |
| `requires` | Any combination of `vision`, `tools` and `streaming` joined with `\|`. Leave empty if none apply. |

Names and IDs are trimmed. Use plain numbers without currency symbols, grouping, exponents or leading zeroes. A field error invalidates one row. An invalid CSV structure or header rejects the file. The report's record numbers count the header as 1, skip empty lines and use 0 for a file error.

## Read the report

| Decision | Next action |
| --- | --- |
| `INVALID_INPUT` | Correct the indicated field or file. Repeated names invalidate each occurrence. |
| `CATALOG_UNAVAILABLE` | Retry later. Estimates are blank. |
| `NO_FIT` | No listed choice has confirmed coverage within budget. Inspect the checks for missing information, token limits or pricing. |
| `REVIEW_SWITCH` | Test the eligible approved alternative before switching. |
| `NO_BACKUP` | The primary fits. Add or recheck alternatives if continuity matters. |
| `KEEP` | The primary fits and at least one approved backup qualifies. Confirm access to both. |

A primary that fits stays first. The cheapest eligible backup wins. The input order breaks ties. Each candidate runs the full volume in its own scenario. Adding the primary and backup prices would count those calls twice. A blank forecast is unknown or ineligible. Only sum confirmed candidate estimates, and list unresolved workloads separately.

## Scope and privacy

Each valid batch makes one fixed GET to [DarkAPI's public catalog](https://darkapi.ai/api/v1/models) without sending your file, fields or an API key. The catalog server can see ordinary connection metadata. The calculation runs in your n8n instance. Empty or wholly invalid batches skip the lookup. No model is called, no account is created and no route is changed.

The check covers enabled text chat models billed by token. It checks active provider and key counts, required features, context and the smaller of the published output limit and 32,768 tokens. Current key access, rate limits and uptime cannot be confirmed from the catalog.

The calculation uses uncached retail rates for one request and rounds to the nearest microdollar, with a one-microdollar minimum, before multiplying by calls. It applies the gateway's long-input rule for eligible Google and Anthropic families above 200,000 input tokens and OpenAI families above 272,000. The whole request then uses twice the input rate and 1.5 times the output rate. Recheck these rules if the provider changes its pricing logic. Actual token usage, media, discounts, caching and selected routes can change the bill. This workflow does not enforce spending limits.

The included form has no authentication. Keep the workflow inactive for private testing. Set access controls, upload limits and execution retention before sharing a form. n8n can retain the uploaded file and execution history. Do not upload client material, API keys or secrets.
