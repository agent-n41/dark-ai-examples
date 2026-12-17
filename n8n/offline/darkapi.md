# Can your n8n support workflow read a screenshot?

Try the same support ticket with and without an image. This offline DarkAPI example uses built-in n8n nodes and a sample catalog. You need a local n8n instance with JavaScript Code nodes enabled. No API key, account with DarkAPI or network request is required.

## Run the offline check

1. Save [check-model.offline.json](check-model.offline.json). In a new workflow, choose **⋯ → Import from File** and select that file. Confirm the third node is **Sample catalog**.
2. Keep the defaults in **Set requirements**. The ticket needs vision, tools and streaming. It reserves 4,096 input tokens and 1,024 for the reply.
3. Select **Execute workflow**. Open **Check model fit** and inspect the first output item.

```json
{
  "decision": "review",
  "modelId": null,
  "reason": "Vision support is missing. This job includes an image.",
  "suggestion": "google/gemini-4-neon"
}
```

The example keeps the selected ID empty when review is needed. It never switches models automatically. For a text-only ticket, set `needsVision` to boolean `false` and execute again. Expect `ready` with `modelId` set to `deepseek/deepseek-v4.1-flash`.

**Try a failure.** Leave vision off and set `maxOutputTokens` to 2,049. The sample caps replies at 2,048, so the reason becomes “The reply exceeds the output limit.” Restore 1,024 to recover. The sample values illustrate the logic and can differ from current capabilities.

## Where a charge can begin

The [published HTTP workflow](https://github.com/agent-n41/dark-ai-examples/blob/main/n8n/check-model.json) uses **Read public models** to send one unauthenticated GET to `https://darkapi.ai/api/v1/models`. It sends no ticket, image or key. Both versions stop at the decision.

A separate inference request can spend balance. Before adding one, verify the current price, key permissions and available balance. Store any key in n8n credentials. A `ready` decision only checks catalog fit.
