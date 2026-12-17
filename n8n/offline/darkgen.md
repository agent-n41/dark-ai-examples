# Plan a DarkGen product shot in n8n

Prepare a bottle photo with room for a headline. This offline workflow returns a brief, exclusions, a seed and an example estimate. You need a local n8n instance with JavaScript Code nodes enabled. No DarkGen account, API key or network request is required.

## Run the offline check

1. Save [packshot-guided.offline.json](packshot-guided.offline.json). In a new workflow, choose **⋯ → Import from File** and select that file. Confirm the third node is **Sample Studio form**.
2. Open **Write your brief**. Keep the smoked-glass fragrance bottle example and the numeric seed `202602`.
3. Select **Execute workflow** and open **Copy into Studio**. Verify that **Product Brief** and **Exclude Artifacts** match your inputs. The same item also contains these fields.

```json
{
  "Packshot Seed": 202602,
  "Estimated USD per Studio run": 0.123,
  "Studio Flow": "https://darkgen.ai/app/product-ad-packshot-studio"
}
```

**The $0.123 estimate is fictional.** The link is plain output text. Leave it unopened for the offline exercise. To compare compositions, change “right third” to “left third” in the brief, keep the seed and run again.

**Try a failure.** Clear **Product Brief** and execute. The final node stops with “Enter a Product Brief in Write your brief, then execute the workflow again.” Restore the description and retry. If the estimate reads “Unavailable,” check the current price in Studio before deciding to render.

## Where a charge can begin

The [published HTTP workflow](https://github.com/agent-n41/dark-ai-examples/blob/main/n8n/packshot-guided.json) uses **Get published estimate** to send one unauthenticated GET to `https://darkgen.ai/api/v1/flow/apps/product-ad-packshot-studio`. It reads the public form. Your brief stays in n8n, which may retain execution data.

Neither workflow submits a render. A separate Studio run requires an account and costs money. To proceed later, copy the brief, exclusions and seed into the matching Studio fields, review the current estimate and decide whether to start the run.
