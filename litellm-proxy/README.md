# Test a DarkAPI route through LiteLLM Proxy

Check that a real [LiteLLM Proxy](https://docs.litellm.ai/docs/providers/openai_compatible) forwards the right model ID, keeps the two credentials separate and returns a streamed reply. No account or API key is needed. The test starts both the proxy and a fake OpenAI-compatible backend on loopback. It sends no requests to a model provider.

## Run the local check

Use Python 3.12 from this directory. Installation downloads packages. The check itself runs locally.

```sh
python3.12 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python -IB preflight.py
```

Look for five PASS lines covering discovery and authentication, a standard reply, an SSE stream ending with `[DONE]`, a rejected upstream key (401) and a rate limit (429). Each chat case must reach the fake backend exactly once. The check uses random dummy credentials, a fresh child environment and a temporary copy of [config.yaml](config.yaml). It substitutes a loopback URL and turns off deployment cooldown **only in that copy**. Otherwise a 401 can trigger a local 429 without the next call ever reaching the backend.

| Where | Value |
|---|---|
| Client model alias | `darkapi-chat` |
| LiteLLM adapter and model | `openai/deepseek/deepseek-v4.1-flash` |
| Model received upstream | `deepseek/deepseek-v4.1-flash` |
| DarkAPI base URL | `https://api.darkapi.ai/v1` |
| Chat request path | `/v1/chat/completions` |

## Adapt the route

**Running the original YAML routes chat requests to DarkAPI and can spend credit.** Review the model and key limits first. Keep `DARKAPI_KEY` on the proxy host. Set a separate strong `LITELLM_MASTER_KEY` for the proxy administrator and keep it private. Issue clients their own [restricted proxy keys](https://docs.litellm.ai/docs/proxy/virtual_keys). Configure clients with the proxy’s base URL ending in `/v1` and the alias above.

- **Missing model** — Confirm the proxy lists the alias. That checks the proxy configuration. Check DarkAPI model permissions separately.
- **404 or unknown model** — Use one `/v1` in the base URL. Keep both prefixes in the YAML. LiteLLM strips the first `openai/` and forwards the full DeepSeek ID.
- **401** — Check the credential for the failing hop. Keep the upstream key out of client settings.
- **429** — Check for a recent authorization failure and a proxy cooldown before retrying. Respect the upstream rate limit.

Tested with LiteLLM 1.114.0. The dependency list includes `a2a-sdk` because the proxy imported its resolver at startup in this release. The fixture verifies routing and response handling. It cannot verify current availability, pricing, spend, or access on your account.
