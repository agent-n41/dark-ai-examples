# Check whether a model fits an n8n job

A support workflow needs to read a screenshot and call a tool. The text model you already use might handle the tool call and miss the image. Check those requirements before sending anything to a model.

[Download the workflow JSON](https://raw.githubusercontent.com/agent-n41/dark-ai-examples/main/n8n/check-model.json) · [Inspect the nodes](check-model.json) · [Browse the model catalog](https://darkapi.ai/models?utm_source=github&utm_medium=guide&utm_campaign=client_setup_2612&utm_content=n8n_model_check)

For a whole team, [upload a workload CSV and check costs and approved backups](workload-audit/). The form returns a report without making model calls.

For product photography, [check a batch of products and prepare a printable shot list](packshot-review/). The template works offline.

## Run it

1. In a new n8n workflow, choose **⋯ → Import from File** and select `check-model.json`. The workflow uses a manual trigger, Edit Fields, HTTP Request and Code.
2. Select **Execute workflow**. Open **Check model fit** and read the output. The sample asks for vision, tools and streaming. It reserves 4,096 input tokens and 1,024 output tokens.
3. In **Set requirements**, turn off `needsVision` for a text-only ticket. Execute again. Compare the decisions.
4. To check a different model, paste its exact catalog ID in `modelId`. Clear `alternativeId` to turn off suggestions.

| Example with the catalog at testing time | Decision | Meaning |
| --- | --- | --- |
| DeepSeek V4.1 Flash with a screenshot | `review` | Vision support is missing. The example suggests Gemini 4 Neon for review. |
| Same model, text only | `ready` | The model meets these public requirements. |
| Gemini 4 Neon with a screenshot | `ready` | This choice meets all three requested capabilities. |

The catalog can change. Run the workflow again when you change models, request size or capabilities.

## Use the result safely

- Only `ready` returns a selected `modelId`. A `review` decision returns `null` for that field. A suggestion is optional and never replaces your chosen model.
- Include system instructions, tool definitions and any images in your input token estimate. The workflow checks the output cap and combined context size. It does not tokenize content.
- Missing entries, duplicate IDs and invalid limits require review. If the HTTP request fails, execution stops. If you extend the workflow, keep any paid step behind an explicit `decision == ready` check and confirm access, price and budget first.

The only outgoing request is a public GET to `https://darkapi.ai/api/v1/models`. No account, API key, prompt or uploaded file is needed. The workflow cannot check your balance, key permissions or live provider health. Your n8n instance may retain its execution history.

## Reproduce the checks

Imported and executed in n8n 2.50.12 with the public catalog. To check the decision code offline, use Node.js 24 from the repository root.

```sh
node --test tests/model-check.test.mjs
```

For the image studio, [prepare a product photo and check its estimate](../README.md#prepare-a-product-photo-without-generating-one) with the separate [DarkGen workflow](packshot-guided.json).
