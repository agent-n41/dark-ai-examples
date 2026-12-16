# Use DarkAPI with Cherry Studio or NextChat

Both clients can send the same model ID to `https://api.darkapi.ai/v1/chat/completions`. The settings differ because NextChat adds the version path itself.

| Setting | Cherry Studio | NextChat |
| --- | --- | --- |
| Connection | Custom provider → OpenAI | Custom Endpoint → OpenAI |
| URL to enter | `https://api.darkapi.ai/v1` | `https://api.darkapi.ai` |
| Model field | `deepseek/deepseek-v4.1-flash` | `+deepseek/deepseek-v4.1-flash@OpenAI` |

Use an installation you trust. A custom endpoint lets the client send your key and messages to the configured host. Check the hostname before entering a dedicated key with a spending limit. Model validation, chat and automatic title generation can consume balance.

## Cherry Studio

1. Open **Settings → Model Provider → Add Provider**. Name the provider **DarkAPI**.
2. Enter `https://api.darkapi.ai/v1` in **OpenAI**. Leave the separate OpenAI Responses field blank. The chat preview should end in `/v1/chat/completions`.
3. Enter your DarkAPI key, save the provider and enable it. Add a model manually with **+** and paste `deepseek/deepseek-v4.1-flash`. Keep the slash in the ID.
4. Select this provider and model in a new chat. [Check current model availability and pricing](https://darkapi.ai/models?utm_source=github&utm_medium=guide&utm_campaign=client_setup_2612&utm_content=cherry_models) before sending a short text prompt.

## NextChat

1. In **Settings**, enable **Custom Endpoint** and set **Model Provider** to **OpenAI**.
2. In **OpenAI Endpoint**, paste `https://api.darkapi.ai`. Enter your dedicated DarkAPI key in **OpenAI API Key**.
3. Add `+deepseek/deepseek-v4.1-flash@OpenAI` to **Custom Models**. Separate it from existing entries with a comma. The suffix selects the client adapter. The request body should contain only `deepseek/deepseek-v4.1-flash` as the model.
4. Select that model in a fresh chat. Check any separate title or summary model before using the client. A restricted key can reject those extra requests. [Review the gateway setup](https://darkapi.ai/docs?utm_source=github&utm_medium=guide&utm_campaign=client_setup_2612&utm_content=nextchat_docs).

## Check a connection

| Symptom | First check |
| --- | --- |
| The path contains `/v1/v1/` | In NextChat, remove the trailing `/v1` from the endpoint. |
| The model is absent or access is denied | [List the models visible to your key](../client-setup.md#choose-a-model-before-the-first-prompt). Use the exact ID returned. |
| A chat works but an extra request fails | Check the model configured for the extra task, such as a title. Keep the key restricted to the models you intend to use. |

For a no-key capabilities check, [try the manual n8n workflow](../n8n/). It never sends a prompt.

### Verification scope

We exercised the [NextChat v2.16.1](https://github.com/ChatGPTNextWeb/NextChat/blob/v2.16.1/app/client/platforms/openai.ts) model parser, authentication and nonstreaming chat method. For [Cherry Studio v2.2.8](https://github.com/CherryHQ/cherry-studio/blob/v2.2.8/src/main/ai/provider/config.ts) we tested URL and model resolution with the release's OpenAI-compatible SDK using regular and streamed text. Tests used local settings, a temporary key, a local DarkAPI gateway and simulated model replies. Desktop windows, hosted instances and paid providers were outside this check.
