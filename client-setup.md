# Connect Open WebUI, Cline or Aider to DarkAPI

You can check which models your key can see before sending a prompt. All three clients use the same gateway. Aider adds one prefix to the model ID when you start it.

| Setting | Value |
| --- | --- |
| API base URL | `https://api.darkapi.ai/v1` |
| API key | Your DarkAPI key from [Console → API Keys](https://darkapi.ai/console/keys) |
| Model ID | The exact `id` of a text model your key can access, including the provider and slash |
| Example ID | [`deepseek/deepseek-v4.1-flash`](https://darkapi.ai/models/deepseek/deepseek-v4.1-flash) if it appears for your key |

Use a dedicated key. In **Create API Key**, set a **Spend Limit** and use **Security Scoping → Allowed Models** to restrict access to your chosen model. Leave the shared Postman value blank. The variable name `darkapi_read_key` does not make the key read-only.

### Choose a model before the first prompt

1. Open the public catalog, choose a text model and check its input and output prices. Pick one with streaming for chat and tool support for Cline. [DarkAPI model catalog](https://darkapi.ai/models?utm_source=github&utm_medium=guide&utm_campaign=first_connection&utm_content=client_setup)
2. [Import the Postman collection](https://raw.githubusercontent.com/agent-n41/dark-ai-examples/main/DarkAPI-First-Connection.postman_collection.json). Set `darkapi_read_key` as a **local** secret in your active environment. Run **Read account balance** first. HTTP 200 confirms authentication even with a $0 balance or a $0 spending limit.
3. Run **List available models**. Copy the model’s `id` from the `data` array. If the key has a zero or exhausted spending limit, this step can return `402 spend_limit_exceeded` even when the balance check succeeds.
4. Sending a prompt uses prepaid credit. A client may also request a title, additional reasoning or follow-up turns. [Check the requests and costs](https://darkapi.ai/console/usage) after the first reply.

If you use a terminal, this Python 3 command performs the same read-only model check. Paste your key at the hidden prompt. It prints one model ID per line.

```sh
python3 - <<'PYTHON'
import getpass, json, urllib.request

key = getpass.getpass("DarkAPI key: ")
request = urllib.request.Request(
    "https://api.darkapi.ai/v1/models",
    headers={"Authorization": "Bearer " + key},
)
with urllib.request.urlopen(request, timeout=15) as response:
    for model in json.load(response)["data"]:
        print(model["id"])
PYTHON
```

### Using Fabric

[Fabric v1.4.619](https://github.com/danielmiessler/Fabric/releases/tag/v1.4.619) includes a DarkAPI provider. Run `fabric --setup`, choose **DarkAPI** and enter your dedicated key locally. The provider sets `https://api.darkapi.ai/v1` for Chat Completions. [Check the setup and endpoint](https://darkapi.ai/guides/openai-compatible-clients.html#fabric) before sending a billable prompt.

## Open WebUI

1. Sign in as an Open WebUI administrator. In **Settings → Connections**, click **+** and select **OpenAI-Compatible (Chat Completions)**.
2. Enter `https://api.darkapi.ai/v1` as the URL, choose bearer authentication if prompted, and paste your DarkAPI key into **API Key**. Leave **Model IDs** empty for discovery.
3. Click **Verify Connection** and save. In a new chat, open the model selector and select the exact ID you checked above. If you want a smaller list, return to **Model IDs**, enter the ID, click **+** and save.
4. Send `Reply with the word ready.` Look for a reply in the conversation. [Open WebUI provider setup](https://docs.openwebui.com/getting-started/quick-start/connect-a-provider/starting-with-openai-compatible/)

## Cline in VS Code

1. Open an empty folder in VS Code. In the Cline sidebar, click the settings gear and choose **OpenAI Compatible** under **API Provider**.
2. Set **Base URL** to `https://api.darkapi.ai/v1`. Paste your DarkAPI key in **API Key** and the complete catalog ID in **Model ID**. If your Plan and Act modes use separate configurations, apply these settings to the mode you intend to use.
3. Switch to **Plan**, start a new task and ask `In one sentence, explain what a Python assertion does.` Look for an answer in the Cline panel. For subsequent coding tasks, configure the model’s context limit from its catalog entry. [Cline provider settings](https://docs.cline.bot/provider-config/openai-compatible) · [Plan and Act](https://docs.cline.bot/core-workflows/plan-and-act)

## Aider in the terminal

Start in an empty directory with Aider installed. Run this block in **Bash** on macOS or Linux. Paste a catalog ID at the first prompt and your key at the hidden prompt. The environment settings apply to this invocation.

```bash
(
  read -r -p 'DarkAPI model ID: ' model_id
  read -r -s -p 'DarkAPI key: ' darkapi_key
  printf '\n'
  OPENAI_API_BASE='https://api.darkapi.ai/v1' OPENAI_API_KEY="$darkapi_key" \
    aider --model "openai/$model_id" --chat-mode ask --no-git \
    --message 'In one sentence, explain what a Python assertion does.'
)
```

Look for the answer in the terminal. For example, entering `deepseek/deepseek-v4.1-flash` gives Aider the model argument `openai/deepseek/deepseek-v4.1-flash`. Aider uses the first `openai/` to choose its adapter. The gateway receives the original DarkAPI model ID. Aider may show a context or pricing warning for an unfamiliar ID. Use the catalog for those values. [Aider installation](https://aider.chat/docs/install.html) · [OpenAI-compatible models](https://aider.chat/docs/llms/openai-compat.html) · [Model warnings](https://aider.chat/docs/llms/warnings.html)

## If the connection fails

| What you see | What to check |
| --- | --- |
| HTTP 401 | Re-enter an active DarkAPI key. In a GUI key field, paste the key by itself. |
| HTTP 402 with `spend_limit_exceeded` on model discovery | Check whether the key’s spend limit is zero or exhausted. A key at its limit can still read `GET /v1/balance`. [Check the key’s spending limit](https://darkapi.ai/guides/openai-compatible-clients.html#key-limit) before adding funds. |
| HTTP 402 on a prompt | Check your prepaid balance and the selected model's price. |
| HTTP 404 or unknown model | The base URL ends at `/v1`. Copy the exact model ID from your key's model list and include Aider's extra prefix only in its `--model` argument. |
| A chat reply works but a Cline task fails | Check the model's listed tool support, the selected Cline mode and its context limit. |

## Verification

On December 11, 2026, we ran DarkAPI on loopback with an in-memory demo catalog and synthetic credentials. Its authenticated model list included `deepseek/deepseek-v4.1-flash`.

| Client | Local result |
| --- | --- |
| Open WebUI 0.14.0 | Its connection-verification and bearer-header functions, run in isolation, retrieved the model list from DarkAPI. The browser setup and chat interface still need an end-to-end check. [Verification source](https://github.com/open-webui/open-webui/blob/v0.14.0/backend/open_webui/routers/openai.py) |
| Cline CLI 3.0.76 | Its OpenAI-compatible provider sent a streamed chat request and printed DarkAPI’s demo response. The VS Code settings sequence comes from Cline's published guide. [Cline provider guide](https://docs.cline.bot/provider-config/openai-compatible) |
| Aider 0.86.2 | Its model adapter with LiteLLM 1.81.10 sent `deepseek/deepseek-v4.1-flash` to DarkAPI and read the demo reply. This check called the adapter directly. The interactive CLI and file edits remain untested. [Aider model adapter](https://github.com/Aider-AI/aider/blob/v0.86.2/aider/models.py) |

These client checks used local fixtures. They do not establish production authentication, live replies, tool execution or billing. [Test streaming in OpenCode](opencode/) or [rehearse a tool call in Hermes Agent](hermes/). Both examples use scripted replies and run without a real key.
