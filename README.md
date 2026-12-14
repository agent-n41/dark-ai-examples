# Dark AI examples

Start with a local test or a public endpoint before paying for a model request.

| Task | Example |
| --- | --- |
| Read a simulated stream and catch a rejected key | [OpenCode and Python](opencode/) |
| Check a hosted API connection | [Postman collection](#check-an-api-connection) |
| Configure a client | [Open WebUI](client-setup.md#open-webui) · [Cline](client-setup.md#cline-in-vs-code) · [Aider](client-setup.md#aider-in-the-terminal) |
| Estimate a batch | [Input vs output token costs](https://darkapi.ai/guides/token-cost.html?utm_source=github&utm_medium=examples&utm_campaign=batch_cost) |
| Check three product briefs for extraction errors | [Offline scoring script](brief-check/) |
| Plan a catalog photo | [Brief builder and n8n](#prepare-a-product-photo-without-generating-one) |
| Request a media quote from an assistant | [DarkGen Studio MCP](https://github.com/agent-n41/darkgen-mcp#first-session) |

## Check an API connection

[Import the Postman collection](DarkAPI-First-Connection.postman_collection.json) and run its three GET requests in order. With no environment selected, expect HTTP 200 on health and HTTP 401 on models and balance. The latter two require authentication. The collection contains synthetic responses for comparison.

To check your own account, set the local Postman environment value `darkapi_read_key` to a read-scoped key. Leave the shared value blank. Rerun the catalog request and look for the model ID your application expects. See the [client setup guide](client-setup.md) for Open WebUI, Cline and Aider. Sending a model prompt can incur a charge.

[Watch the 40-second local demonstration](https://darkapi.ai/downloads/darkapi-first-request.mp4) · [Read the API documentation](https://darkapi.ai/docs?utm_source=github&utm_medium=examples&utm_campaign=first_connection)

## Prepare a product photo without generating one

1. Open the [brief builder](https://darkgen.ai/guides/packshot-brief.html?utm_source=github&utm_medium=examples&utm_campaign=packshot). Describe a product, select a light and reserve room for a headline.
2. Alternatively, import [the n8n workflow](packshot-handoff.n8n.json) into your own instance. Open **Write your brief**, edit the three fields and run the manual workflow.
3. Check **Copy into Studio** for your brief, exclusions, seed and the public Flow estimate. The workflow reads the published estimate and does not send the brief to the generation service.
4. If you choose to use Studio, paste the fields and check its current estimate before deciding whether to pay for a run.

[Watch the 22-second walkthrough](https://darkgen.ai/guides/packshot-brief/mobile-demo.mp4) · [Open the Studio form](https://darkgen.ai/app/product-ad-packshot-studio)
