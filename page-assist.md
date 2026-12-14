# Use DarkAPI as a custom chat provider in Page Assist

In Page Assist, use the **Custom** provider with the DarkAPI base URL. Enter `https://api.darkapi.ai/v1` once and let the extension append the path for each request.

On 15 December 2026, we tested the [Page Assist discovery helper](https://github.com/n4ze3m/page-assist/blob/3731c4669d50680cee9027eb83d273172b48eb31/src/libs/openai.ts#L80-L159) and [chat adapter](https://github.com/n4ze3m/page-assist/blob/3731c4669d50680cee9027eb83d273172b48eb31/src/models/CustomChatOpenAI.ts#L931-L968) offline with simulated responses. This check did not cover the browser interface or a live conversation with DarkAPI.

## Set up one text model

1. Open **Settings** in Page Assist. Following its [provider guide](https://docs.pageassist.xyz/providers/openai), choose **OpenAI Compatible API**, then **Add Provider** and **Custom**.
2. Enter these values and choose **Save**.

   | Field | Value |
   |---|---|
   | Provider Name | DarkAPI |
   | Base URL | `https://api.darkapi.ai/v1` |
   | API Key | A dedicated DarkAPI key. Paste the key alone. Page Assist adds the Bearer prefix. |

3. In **Model List**, choose **Chat Model**. Select one text model from the returned list and save it. For example, look for `deepseek/deepseek-v4.1-flash` if it is available. Skip embedding and transcription models. To reopen the list, use **Add Models to Provider** on the DarkAPI row.
4. Start a new chat and select the saved model. Leave website context, attached files, tools and web search off for the first check.

**Cost and privacy.** A live chat sends content to a remote service and can incur charges. Check [model pricing](https://darkapi.ai/models?utm_source=github&utm_medium=guide&utm_campaign=pageassist) and your account limits first. Only enter a key in an extension you trust. Keep keys and private page content out of prompts, screenshots and issue reports.

## Check the connection

For an optional live test, send `Reply with only the word APRICOT.` A short text reply checks the chat path. A visible model list alone checks discovery. The [DarkAPI specification](https://darkapi.ai/openapi.json) documents both routes.

| Symptom | What to check |
|---|---|
| No models appear | Clear the search filter. Check the base URL for an extra slash or pasted endpoint. Page Assist requests `GET /v1/models` and can show an empty list after a timeout or an HTTP error. |
| Authentication fails with 401 | Check that the key belongs to DarkAPI, is still valid and appears once in **API Key**. Remove any duplicate Authorization header. |
| A model appears but chat fails | Check that the chosen ID supports text chat. Page Assist sends `POST /v1/chat/completions`. A 402 indicates insufficient prepaid balance. Stop and review usage before retrying. |
| The answer is blank or declined | A refusal can arrive without ordinary message text. Respect the refusal. A blank message alone is inconclusive. Check the status and usage before deciding whether another request is appropriate. Avoid automatic retries. |

If you need help, share the extension version, model ID, route, timestamp and status code. Omit request headers, chat history and page contents.
