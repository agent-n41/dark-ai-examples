# Use DarkAPI in LibreChat

Add a single chat model to your own LibreChat installation. Each person supplies a dedicated DarkAPI key in LibreChat. The [sample YAML](librechat.yaml) keeps keys out of the file, lists one model, and disables automatic model discovery and conversation titles for this endpoint.

## Add the endpoint

1. Open your [LibreChat configuration](https://www.librechat.ai/docs/configuration/librechat_yaml). For a new setup, use the sample as `librechat.yaml`. For an existing installation, keep your current config version and append the `- name: DarkAPI` entry under `endpoints.custom`. Keep other providers intact.
2. Restart LibreChat with the file mounted or available to the server. Select **DarkAPI** and **deepseek/deepseek-v4.1-flash**. Copy that model ID exactly. An extra `openai/` prefix reaches the gateway unchanged.
3. On a LibreChat instance you trust, use its key dialog to enter a dedicated, spend-limited key. The server handles that key. Leave `user_provided` in the YAML. Review [DarkAPI pricing](https://darkapi.ai/models) before sending a chat. Messages and other enabled features can spend credit.

If the endpoint is missing, verify that the server reads your file and that any model filtering rules allow DarkAPI. For a 401, check the selected key. For an unknown model, check its scope and the full model ID. For a 404, check the base URL ends in exactly one `/v1`.

## Optional local test

No key, provider call, LibreChat server or database is needed for this test. Use a separate copy of this folder with Node.js 24 and npm. Only the test needs npm packages.

```sh
npm ci --legacy-peer-deps --ignore-scripts --no-audit --no-fund
node preflight.mjs
```

Installation downloads packages. The script validates the sample with LibreChat’s configuration schema and passes its model and URL path into the [LibreChat agent adapter](https://github.com/LibreChat-AI/agents). It substitutes a loopback host and three different dummy keys. Four PASS lines cover configuration, a standard reply, a streamed reply and a 401. The fixture checks the request path, model ID, key separation and request count.

The test uses `librechat-data-provider` 0.8.531 and `@librechat/agents` 4.2.31. Its dependency override aligns the adapter’s OpenAI package with its pinned LangChain core. Keep these test dependencies separate from your LibreChat installation.

The test does not start the full UI, exercise its credential store or verify a live DarkAPI account. See [LibreChat’s custom endpoint guide](https://www.librechat.ai/docs/configuration/librechat_yaml/ai_endpoints) and [DarkAPI client setup](https://darkapi.ai/guides/openai-compatible-clients.html).
