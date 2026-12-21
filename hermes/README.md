# Hermes Agent with DarkAPI

Try a product shoot checklist before giving an agent a real key. [The provider preset](config.yaml) selects DeepSeek V4.1 Flash. [The offline rehearsal](preflight.py) uses the real Hermes agent and scripted replies.

## Run without a key

From this example folder, use Python 3.14 and [uv](https://docs.astral.sh/uv/). The first three commands download the [Hermes v1.0.8 source](https://github.com/NousResearch/hermes-agent/releases/tag/v1.0.8) and prepare a local environment with its core dependencies. The final command runs offline. These commands use a POSIX shell and a fresh folder.

```sh
git clone --depth 1 --branch v1.0.8 https://github.com/NousResearch/hermes-agent.git hermes-src
uv venv --python 3.14 .hermes-check
uv pip install --python .hermes-check/bin/python --only-binary=:all: -r hermes-src/pyproject.toml
.hermes-check/bin/python -IB preflight.py hermes-src
```

Already have a clean, [activated Hermes source checkout](https://hermesagent.com/docs/guides/python-library)? Use its Python and pass the path to that checkout as the final argument. Use a checkout without a `.env` file.

```text
PASS  Dedicated key, model ID and Chat Completions route
PASS  Split tool arguments and matching tool ID on round two
  [ ] Front label
  [ ] Side light
  [ ] Wide crop
PASS  Simulated 401 stopped after one attempt
Three intercepted requests. No model or image generation.
```

The script copies the preset to a temporary Hermes home, uses a dummy key and intercepts HTTP requests. It asks for three photos of an amber soap bottle. The first stream splits a tool argument inside the word “Front”. Hermes assembles it, runs its built-in checklist tool and returns all three items under the same call ID. The second stream confirms the plan. A separate rejected request tests the 401 path. [Turn the checklist into a product brief](https://darkgen.ai/guides/packshot-brief.html?utm_source=github&utm_medium=examples&utm_campaign=hermes_agent&utm_content=shots).

## Connect an existing Hermes installation

**Optional and billable.** An agent task can send several requests, including tool results and retries. [Check model access and pricing](https://darkapi.ai/models/deepseek/deepseek-v4.1-flash?utm_source=github&utm_medium=examples&utm_campaign=hermes_agent&utm_content=model). Use a dedicated spend-limited key restricted to this model. Supply it as `DARKAPI_KEY` through your secret manager. Keep it out of YAML and version control.

1. For a fresh [Hermes profile](https://hermesagent.com/docs/user-guide/profiles), use `hermes profile create darkapi-demo --no-credentials`. This flag avoids copying keys from your current profile. Add the two sections in [config.yaml](config.yaml) to the new profile’s `config.yaml`, normally under `~/.hermes/profiles/darkapi-demo/`. Merge any existing `model` or `providers` sections. Leave other settings intact.
2. Keep the [custom provider](https://hermesagent.com/docs/integrations/providers#named-custom-providers) on `chat_completions`. Its base ends in `/v1`. Hermes appends `/chat/completions`. The per-model `context_length` of 256,000 follows the published model limit. In our v1.0.8 rehearsal it avoided automatic probes to `/v1/models` and `/api/show`.
3. Review the active profile, tool permissions and attached context before sending anything. When ready for a paid test, open `hermes -p darkapi-demo chat --toolsets todo --max-turns 3` in a clean folder and try a short, non-sensitive message. Set the spending limit on the key itself. After a 401, [check the dedicated key](https://darkapi.ai/guides/openai-compatible-clients.html?utm_source=github&utm_medium=examples&utm_campaign=hermes_agent&utm_content=check#check-key) before retrying.

Tested with the Hermes v1.0.8 source, Python 3.14.7, OpenAI Python 2.54.0 and HTTPX 0.28.1. A separate local DarkAPI gateway test used a simulated model. These checks cover client behavior and the request format. Hosted access, real model choices and billing remain untested.
