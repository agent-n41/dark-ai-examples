# Try two n8n workflows without an API key

Each example uses a manual trigger, local inputs and a small sample response. Neither workflow makes an HTTP request, submits a render or spends a balance. Use fictional inputs because n8n may save execution data.

| Try this | Workflow | First result |
|---|---|---|
| [Check a support ticket against a chat model](darkapi.md) | [check-model.offline.json](check-model.offline.json) | A screenshot requires vision. The example flags the mismatch and leaves the model choice to you. |
| [Prepare a product photo](darkgen.md) | [packshot-guided.offline.json](packshot-guided.offline.json) | An editable product brief, exclusions, a seed and an illustrative price. |

Open the JSON link, download the raw file and import it into a new n8n workflow. Keep the workflow inactive. Inspect the nodes and select **Execute workflow**. The instructions above include a second input to try and a failure you can reproduce.

The sample model capabilities and prices are fictional. To read current public metadata, see [the HTTP examples](../README.md). Running a real model is a separate, billable action.

## Verification

Tested with the n8n 2.50.15 server CLI and its JavaScript runner. Each workflow was imported into a local test instance and executed by ID with external connections blocked. The checks covered a screenshot, a text-only request, an output limit, a product brief, a changed composition and an empty brief. The empty brief intentionally stops the final node. No credentials were configured.
