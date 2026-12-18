# Connect Continue or SillyTavern to DarkAPI

Use `https://api.darkapi.ai/v1` for both clients. **End the URL at `v1`.** In SillyTavern 1.19.1, a trailing slash can let the model list load but send chat to `/v1//chat/completions`.

| Setting | Value |
| --- | --- |
| API type | OpenAI-compatible Chat Completions |
| Example text model | `deepseek/deepseek-v4.1-flash` |
| Credential | A dedicated [DarkAPI key](https://darkapi.ai/console/keys) with a spend limit and one allowed model |

[Check the model ID your key can use](../../client-setup.md#choose-a-model-before-the-first-prompt). Keep the provider prefix and slash. If you choose a different ID, update the model field in your client.

**A chat or Test Message can spend balance.** To stay offline, inspect the settings without adding a key. For a live test, [review pricing](https://darkapi.ai/models?utm_source=github&utm_medium=guide&utm_campaign=client_setup_2612&utm_content=continue_st_models), use a trusted installation and start with an empty chat. Context from files or conversation history can be sent with the prompt.

## Continue

1. Open [continue.yaml](continue.yaml). For a new local configuration, copy its contents into `~/.continue/config.yaml`. If you already have a configuration, append only the list item starting with `- name: DarkAPI DeepSeek Flash` under your existing `models:`.
2. Keep the secret reference in the YAML. Set `DARKAPI_API_KEY` in your private `~/.continue/.env`. Check for a workspace override if Continue uses an unexpected key. Keep secrets out of the repository.
3. Choose **DarkAPI DeepSeek Flash** in Chat. The preset requests the chat role only. Stop before sending a message to avoid a paid prompt.

[Continue provider settings](https://docs.continue.dev/customize/model-providers/top-level/openai) · [Local configuration and secrets](https://docs.continue.dev/guides/configuring-models-rules-tools)

## SillyTavern

1. Under **API Connections**, select **Chat Completion** and **Custom (OpenAI-compatible)**.
2. Set **Custom Endpoint (Base URL)** to `https://api.darkapi.ai/v1`. Leave **Prompt Post-Processing** on **None**. The client adds `/chat/completions`.
3. Enter a key in **Custom API Key**. DarkAPI requires it even if the form says optional. Choose **Connect** and find the full model ID in **Available Models**.
4. If the list is empty or the status says **Status check bypassed**, verify the key and its model and spending limits before continuing. A zero or exhausted spending limit can block model discovery.
5. **Test Message sends a prompt.** For a connection-only check, stop here. After a deliberate paid test, [check usage](https://darkapi.ai/console/usage) before repeating it.

[Custom endpoint instructions](https://docs.sillytavern.app/usage/api-connections/openai/) · [Provider guidance](https://docs.sillytavern.app/for-contributors/provider-integrations/)

## What was tested

Local tests used Continue’s `@continuedev/config-yaml` 1.42.0 and `@continuedev/openai-adapters` 1.37.0, plus [SillyTavern 1.19.1](https://github.com/SillyTavern/SillyTavern/releases/tag/1.19.1) server handlers. A simulated gateway checked model discovery, normal and streamed replies, rejected keys and insufficient balance. The desktop interfaces and live inference were outside this test.
