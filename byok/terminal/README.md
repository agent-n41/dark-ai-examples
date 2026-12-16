# Use DarkAPI with Pi or Simon Willison’s LLM

Try a changelog prompt in either terminal client without a key. Then use the same setup with your own DarkAPI account.

| Client | Local selection | Model sent to DarkAPI |
| --- | --- | --- |
| [Pi](#pi) | Provider `darkapi` and the full model ID | `deepseek/deepseek-v4.1-flash` |
| [LLM](#llm) | `-m darkapi-flash` | `deepseek/deepseek-v4.1-flash` |

Both clients append `/chat/completions` to `https://api.darkapi.ai/v1`. Keep the slash in the model ID.

## Check the connection locally

From the repository root on macOS or Linux, pick **one** command. The package manager downloads the client if needed. The [check](check.py) uses a temporary profile, a dummy key and a server on `127.0.0.1`. It never needs a DarkAPI account.

**Pi 1.10.0** with Python 3, Node.js 22.19+ and npm

```sh
npm exec --yes --ignore-scripts --package=@earendil-works/pi-coding-agent@1.10.0 -- python3 byok/terminal/check.py Pi
```

**LLM 0.38** with Python 3.11+ and uv

```sh
uv run --no-project --with llm==0.38 python byok/terminal/check.py LLM
```

Already have the client on your path? Use `python3 byok/terminal/check.py Pi` or `python3 byok/terminal/check.py LLM`.

Look for **OK**. Both clients must assemble “Fixed CSV export.” from two text chunks. LLM also reads a regular response and stops before sending a request if its DarkAPI key is missing. These checks cover the model ID, route, authorization header and 128-token output cap. The reply is simulated.

## Use your own key

For the optional steps below, install [Pi](https://docs.pi.dev/latest/quickstart) or [LLM](https://llm.datasette.io/en/stable/setup.html). Use a dedicated key with a spending limit and restrict its allowed models. [Check model access](../../client-setup.md#choose-a-model-before-the-first-prompt) and [review current rates](https://darkapi.ai/models/deepseek/deepseek-v4.1-flash?utm_source=github&utm_medium=guide&utm_campaign=client_setup_2612&utm_content=pi_llm_model) before sending a prompt. Keep keys out of project files and shell history.

### Pi

Start with an isolated [Pi profile](https://docs.pi.dev/latest/cli). These commands copy [models.json](models.json) and list the local model using a dummy key. Run them from the repository root in the same shell.

```sh
pi_dir="$(mktemp -d)" &&
cp byok/terminal/models.json "$pi_dir/models.json" &&
DARKAPI_KEY=local-fixture-only pi --agent-dir "$pi_dir" --offline \
  --no-approve --no-extensions --list-models darkapi
```

Look for `deepseek/deepseek-v4.1-flash`. For a permanent setup, merge only the `darkapi` entry into `providers` in your existing [Pi models file](https://docs.pi.dev/latest/models#configure-a-compatible-endpoint). Leave `$DARKAPI_KEY` literal in the JSON.

**Optional paid prompt.** Supply `DARKAPI_KEY` through your secret manager. The next command uses the temporary profile. Pi’s `--offline` disables automatic network activity such as catalog refreshes. An explicit prompt still contacts the gateway. Use a disposable working directory because Pi can include the current path in its system message.

```sh
(
  cd "$pi_dir" || exit 1
  pi --agent-dir "$pi_dir" --offline --no-approve --no-extensions \
    --no-session --no-tools --no-skills --no-context-files \
    --provider darkapi --model deepseek/deepseek-v4.1-flash \
    --print 'Write a short changelog entry for a fix to CSV export.'
)
```

### LLM

Store the key under the name `darkapi` at the hidden prompt. LLM saves it in a local `keys.json` file. Keep that file private. If you already have this named key, skip the first command.

```sh
llm keys set darkapi
llm openai endpoint https://api.darkapi.ai/v1 --models --key darkapi
```

The second command sends an authenticated `GET /v1/models`. It runs no inference. Check for the full model ID before continuing. A zero or exhausted spending limit can block this request.

Register the [endpoint](https://llm.datasette.io/en/stable/other-models.html#configure-an-openai-compatible-model) once. This adds the [YAML entry](extra-openai-models.yaml) for the short name `darkapi-flash`. The final command lists the local entry.

```sh
llm openai endpoint add https://api.darkapi.ai/v1 \
  -m deepseek/deepseek-v4.1-flash --id darkapi-flash --key darkapi
llm models -q darkapi-flash
```

**Optional paid prompt.** The command streams by default. Add `--no-stream` for one complete reply. Each run can incur charges.

```sh
llm -m darkapi-flash --no-log -o max_tokens 128 \
  'Write a short changelog entry for a fix to CSV export.'
```

We also tested both clients against a local DarkAPI gateway with simulated model responses. The tests cover text chat only. They do not measure hosted inference, tool use or billing.
