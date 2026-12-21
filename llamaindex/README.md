# Search DarkGen guides with LlamaIndex and DarkAPI embeddings

What will a 30-second ad cost if you shoot every scene twice? Try a search across three short guides. [The Python example](search.py) returns a link you can open to change the estimate.

## Try it without a key

From the repository root, use Python 3.11+ and [uv](https://docs.astral.sh/uv/). The first run downloads [dependencies](requirements.txt). The search uses simulated vectors in memory and needs no account.

```sh
uv run --no-project --with-requirements llamaindex/requirements.txt python -I llamaindex/search.py
```

Look for **Offline · simulated vectors** and the video budget link. Append `crop` or `lighting` to change the question. Add `--offline` just after `uv run` to repeat with cached packages.

| Question | Expected offline match |
| --- | --- |
| What if I shoot every scene twice? | [Video cost and retakes](https://darkgen.ai/guides/video-cost?utm_source=github&utm_medium=examples&utm_campaign=llamaindex_search&utm_content=retakes) |
| Will the vase fit a square thumbnail? | [Compare two crops](https://darkgen.ai/guides/nano-banana-2-vs-pro?utm_source=github&utm_medium=examples&utm_campaign=llamaindex_search&utm_content=crop) |
| How can I light a glass bottle? | [Plan a product photo](https://darkgen.ai/guides/packshot-brief.html?utm_source=github&utm_medium=examples&utm_campaign=llamaindex_search&utm_content=lighting) |

## Use your own DarkAPI key

**Optional and billable.** [Check model access](https://darkapi.ai/guides/openai-compatible-clients.html?utm_source=github&utm_medium=examples&utm_campaign=llamaindex_search&utm_content=check#check-key) and [review the input rate](https://darkapi.ai/models/openai/text-embedding-3-small?utm_source=github&utm_medium=examples&utm_campaign=llamaindex_search&utm_content=rate). Supply a dedicated, spend-limited key as `DARKAPI_KEY` through your local secret manager. Keep it out of the code and shell history.

```sh
uv run --no-project --with-requirements llamaindex/requirements.txt python -I llamaindex/search.py crop --live
```

Each live run sends one batch of four strings to `POST https://api.darkapi.ai/v1/embeddings`. It includes three descriptions and one fixed question. Every run embeds the descriptions again. Automatic retries are disabled. After a timeout, check usage before retrying.

[OpenAILikeEmbedding](https://developers.llamaindex.ai/python/framework-api-reference/embeddings/openai_like/) takes `api_base="https://api.darkapi.ai/v1"` and `model_name="openai/text-embedding-3-small"`. Keep the provider prefix. LlamaIndex’s [retriever](https://developers.llamaindex.ai/python/framework/module_guides/querying/retriever/) uses the question vector directly. No chat model or media generation runs.

Tested offline with LlamaIndex Core 0.14.26 and OpenAI-like embeddings 0.5.0. The sample vectors test the wiring. Live rankings can differ.
