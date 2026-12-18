# Test a DarkAPI classifier with Promptfoo

[Two synthetic tickets](darkapi-eval.json) exercise a billing complaint and a password reset. Promptfoo compares each reply with the expected label locally. No grading model is involved.

## Run the offline check

Use this folder on its own with Node.js 24.15 or later in the 24.x line and npm. Installation downloads Promptfoo 0.128.0 and its dependencies.

```sh
npm install --ignore-scripts --no-audit --no-fund
npm test
```

The [test](preflight.mjs) starts the installed CLI in a temporary directory with dummy credentials and a loopback gateway. It checks three outcomes.

1. Both labels match after exactly two chat requests with the dedicated key.
2. A deliberately wrong label fails one check and the CLI exits with status 100.
3. Without `DARKAPI_KEY`, the CLI makes zero model requests even when `OPENAI_API_KEY` is set.

The test disables sharing and updates. Its local proxy drops outbound tunnels, including Promptfoo’s [telemetry opt-out acknowledgment](https://www.promptfoo.dev/docs/configuration/telemetry/). The fixture checks routing and scoring only. It cannot measure a live model’s accuracy.

## Optional live evaluation

**The next command sends the two sample tickets to DarkAPI and can spend credit.** Check [pricing](https://darkapi.ai/models?utm_source=github&utm_medium=guide&utm_campaign=client_setup_2612&utm_content=promptfoo_models) and set a dedicated spend-limited `DARKAPI_KEY` through a secret manager first. The live CLI runs outside the test’s proxy. Promptfoo can send an opt-out acknowledgment even with telemetry disabled.

```sh
PROMPTFOO_INSECURE_SSL=false PROMPTFOO_DISABLE_TELEMETRY=1 PROMPTFOO_DISABLE_UPDATE=1 \
  ./node_modules/.bin/promptfoo eval -c darkapi-eval.json \
  --no-cache --no-write --no-share --max-concurrency 1
```

The [provider configuration](https://www.promptfoo.dev/docs/providers/openai/) uses `openai:chat:` to select Chat Completions. The gateway receives only `deepseek/deepseek-v4.1-flash`. Keep `/v1` once in the base URL and keep `apiKeyEnvar` pointed at `DARKAPI_KEY`. Each case requests up to 128 completion tokens. More cases, repeats or retries can increase usage.

If a response contains an explanation, the exact match may fail even when the label is correct. Inspect the response before adjusting the prompt. For a 401, check the selected key. For a 404, check the base URL and model access. See the [CLI options](https://www.promptfoo.dev/docs/usage/command-line/) for reporting and cache controls.
