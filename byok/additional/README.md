# DarkAPI text chat in Chatbox and Jan

Use the same model in both desktop apps. The URL fields differ.

| Client | Field | Value |
| --- | --- | --- |
| Chatbox | API Host | `https://api.darkapi.ai` |
| Chatbox | API Path | `/v1/chat/completions` |
| Jan | Base URL | `https://api.darkapi.ai/v1` |
| Both | Model ID | `deepseek/deepseek-v4.1-flash` |

**To keep setup free, inspect the file and settings before entering any key.** Client validation, title generation and chat can spend balance. For a live connection, check [current prices](https://darkapi.ai/models?utm_source=github&utm_medium=guide&utm_campaign=client_setup_2612&utm_content=chatbox_jan_models), use a dedicated [DarkAPI key](https://darkapi.ai/console/keys) with a small spending limit and allow only the model you plan to use. Keep the key out of shared files and chats.

## Chatbox desktop

1. Inspect [chatbox-darkapi.json](chatbox-darkapi.json). It contains one text model and no credential. Copy just the JSON.
2. Open **Settings → Providers → Import from Clipboard**. If your version uses different labels, open the model provider settings, add an OpenAI-compatible provider named **DarkAPI** and enter the two Chatbox fields above. Add the full model ID.
3. Confirm the host and path before entering your key in Chatbox. If DarkAPI is already configured, review the existing entry first. For a live test, start with an empty chat. Treat **Check** as a potentially billable action.

[Chatbox import format](https://docs.chatboxai.app/en/guides/providers/import-config) · [Manual setup](https://docs.chatboxai.app/en/guides/providers) · [Clipboard import steps](https://github.com/chatboxai/chatbox/blob/main/test/cases/provider-config-import-manual-test.md)

## Jan desktop

1. Open **Settings → Model Providers → Add Provider**. Name it **DarkAPI** and select **OpenAI-compatible**.
2. Enter the Jan base URL above. Jan requires a key to create the provider. When ready to connect, enter your dedicated key and choose **Create**.
3. Jan looks up models on save. Select the full model ID. If it is absent, confirm key access first. To add a known available ID manually, select **+** in the provider’s **Models** section. Leave extra capabilities off for plain text.

[Jan custom endpoints](https://docs.jan.ai/desktop/remote-models/custom-endpoint)

## Check the connection

- A doubled `/v1/v1/` in a request usually means the API version appears twice. Both apps should send text chat to `POST https://api.darkapi.ai/v1/chat/completions`.
- The [public catalog](https://darkapi.ai/api/v1/models) lists models for browsing. The gateway’s `GET https://api.darkapi.ai/v1/models` needs a key and reflects its permissions. A successful lookup alone cannot confirm paid chat.
- If a request fails, check your key’s model scope, spending limit and [usage](https://darkapi.ai/console/usage) before retrying.

**Verification scope.** The keyless JSON, example text model and URL paths were checked offline against a December 17, 2026 catalog snapshot and local DarkAPI route definitions. We did not open either app or send a live request. Model availability can change.
