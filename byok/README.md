# Connect Dify, LiteLLM or OpenClaw to DarkAPI

A model name can have two slashes in a client and one at the gateway. Pick the row for your client. These examples use the same chat model and the same base URL, `https://api.darkapi.ai/v1`.

| Client | Name to use | Check |
| --- | --- | --- |
| [Dify](#dify) | `deepseek/deepseek-v4.1-flash` | Compare chat and embedding settings below. Saving credentials can send a paid request. |
| [LiteLLM](#litellm) | `openai/deepseek/deepseek-v4.1-flash` | Preview the request settings offline. |
| [OpenClaw](#openclaw) | `darkapi/deepseek/deepseek-v4.1-flash` | Validate a local provider entry. |

Before sending a request, [check which models your key can use](../client-setup.md#choose-a-model-before-the-first-prompt). Use a dedicated key with a spending limit and restrict its allowed models. Keep keys out of code, screenshots and shared workspaces.

## Dify

In Dify's [OpenAI-API-compatible plugin](https://marketplace.dify.ai/plugin/langgenius/openai_api_compatible), add separate entries for the two model types. [Check both IDs in the catalog](https://darkapi.ai/models?utm_source=github&utm_medium=guide&utm_campaign=client_setup_2612&utm_content=dify_models). Validation can consume balance.

| Field | Chat | Document search |
| --- | --- | --- |
| Type | LLM | Text Embedding |
| Model Name | `deepseek/deepseek-v4.1-flash` | `openai/text-embedding-3-small` |
| API Base URL | `https://api.darkapi.ai/v1` | `https://api.darkapi.ai/v1` |
| Completion mode | Chat | Leave unset |

Enter the dedicated key in **API Key**. Keep the slash in each model ID. Test with sample text before connecting a document library.

**If chat works but embeddings return 404**, open the embedding model's settings. With plugin 0.0.89 the text adapter adds `/embeddings` to the base you supply. With `/v1` in the base, it calls `/v1/embeddings`. A bare host sends it to `/embeddings`. The base should end at `/v1`.

## LiteLLM

Run this from the repository root with Python 3. No SDK or key is needed for the preview.

```sh
python3 byok/litellm_chat.py
```

The [LiteLLM adapter](https://docs.litellm.ai/docs/providers/openai_compatible) uses `openai/` to select its chat protocol. The gateway receives the remaining ID, `deepseek/deepseek-v4.1-flash`.

**Optional paid test**. [Check the estimated cost](https://darkapi.ai/guides/token-cost.html?utm_source=github&utm_medium=guide&utm_campaign=client_setup_2612&utm_content=litellm_estimate). In an isolated Python environment with `litellm` installed, set `DARKAPI_KEY` using your local secret manager. The next command sends one short prompt with a 48-token output limit. Add `--stream` to the same command for a streamed response. Each run with `--send` can incur charges.

```sh
python3 byok/litellm_chat.py --send
```

## OpenClaw

[View the provider configuration](openclaw.json). It adds one text model. The JSON references `${DARKAPI_KEY}` from your environment. Keep the reference literal in the file.

1. Copy only the `darkapi` entry into `models.providers` in your existing [OpenClaw configuration](https://docs.openclaw.ai/concepts/model-providers/custom-providers). Preserve your other providers and agent settings. Use a separate profile if you want to test in isolation.
2. Make `DARKAPI_KEY` available to the process. Use a dummy value for local configuration checks. Keep your gateway stopped during that check.
3. Run `openclaw config validate` and `openclaw models list --all --provider darkapi --json`. Look for `darkapi/deepseek/deepseek-v4.1-flash`. This checks local discovery only.
4. Before using a real key, [review model limits](https://darkapi.ai/docs?utm_source=github&utm_medium=guide&utm_campaign=client_setup_2612&utm_content=openclaw_docs). Agent tasks may send several billable requests. Try a short chat without tools first.

## Local verification

| Version | What we checked |
| --- | --- |
| Dify OpenAI-API-compatible 0.0.89 | Chat and embedding credential validation, the missing `/v1` error and two 1,536-dimensional vectors. |
| LiteLLM 1.113.5 | Both reply modes of [the script](litellm_chat.py), with the destination redirected to a local DarkAPI instance. |
| OpenClaw 2026.12.12 | CLI validation and the local model list. No agent execution. |

The local gateway used synthetic credentials and simulated model responses. These checks cover request formatting and routing. They do not measure hosted model quality, production billing or live tool calls.
