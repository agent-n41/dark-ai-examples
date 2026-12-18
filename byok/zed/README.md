# Check DarkGen image sizes and set up DarkAPI chat in Zed

Need a 21:9 banner? Compare two image models from Zed’s task picker before opening Studio. This works independently of chat. The demo runs offline with fictional models. The public lookup needs no key and cannot submit a generation.

## Try the offline task

Open this repository’s root in Zed. The examples use Python 3.10+ and its standard library.

1. Review [the helper](darkgen_catalog.py) and [the two tasks](tasks.example.json). Copy the two entries into this project’s `.zed/tasks.json` array. Preserve any existing tasks. If you have no task file, copy the example as the entire file.
2. Run `task: spawn` from the command palette and select **DarkGen · Demo with offline image models**.
3. Check that the wide model lists the requested ratio.

```text
Offline sample
demo/square  |  21:9 not listed  |  1:1
demo/wide  |  21:9 listed  |  1:1, 16:9, 21:9
```

If your Python command differs, update `command` in the task entries. Each task runs from the project root without saving open buffers.

## Compare two real models

Select **DarkGen · Check 21:9 in the public catalog**. The helper fetches the [public model catalog](https://darkgen.ai/api/v1/models) once. It checks the IDs and ratio locally. No selected text, filenames, account data or credentials go into the request.

To compare another ratio, run the helper from the repository root.

```sh
python3 -I -S -B byok/zed/darkgen_catalog.py --public google/nano-banana-2 google/nano-banana-pro --ratio 16:9
```

Use one to five exact image IDs from [DarkGen models](https://darkgen.ai/models?utm_source=github&utm_medium=examples&utm_campaign=studio_mcp&utm_content=zed_ratios). **Listed** means the public catalog includes that ratio. Check your own settings in Studio before rendering. If a listing is missing, ambiguous or disabled, the helper reports uncertainty and exits with an error.

The [DarkGen MCP connector](https://github.com/agent-n41/darkgen-mcp) also supports account operations. This narrow lookup uses [manual Zed tasks](https://zed.dev/docs/tasks) so it needs no authenticated connector.

## Optional paid DarkAPI chat

**Stop here to keep the walkthrough free.** Sending chat can incur charges, including input and any additional requests the editor makes.

1. Merge [the provider entry](settings.example.json) into your Zed **user** settings under `language_models.openai_compatible`. Keep your other providers and defaults. The provider name is `darkapi`. The base URL is `https://api.darkapi.ai/v1`. Zed appends `/chat/completions`.
2. Run `agent: open settings`. Under LLM Providers, enter a dedicated, limited DarkAPI key for this provider. Keep keys out of project files and chat. Check whether Zed already has credentials for this endpoint or inherits `DARKAPI_API_KEY` before connecting.
3. Open an empty project and start a fresh Zed Agent thread. Choose the [Minimal profile](https://zed.dev/docs/ai/agent-profiles) and **DarkAPI · DeepSeek V4.1 Flash**. Review any attached context and avoid private files. For an optional paid check, send a short synthetic prompt such as “Give one two-word title for a panoramic photograph.”

The preset disables tool and image capabilities and requests at most 512 output tokens per completion. The 256,000-token setting describes the context window. Neither value sets a dollar budget. Check [current rates](https://darkapi.ai/models?utm_source=github&utm_medium=examples&utm_campaign=first_connection&utm_content=zed_chat) first. If you see a model error, confirm the full ID `deepseek/deepseek-v4.1-flash` and your key’s model access. The [public catalog](https://darkapi.ai/api/v1/models) is for browsing. The gateway’s `GET https://api.darkapi.ai/v1/models` requires authentication.

## Verification

Run `python3 -I -S -B byok/zed/test_zed.py` from the repository root for offline tests. The checks use synthetic responses. The settings were reviewed against [Zed’s provider guide](https://zed.dev/docs/ai/use-api-access#openai-compatible) and [Zed 1.33.0’s request builder](https://github.com/zed-industries/zed/blob/3b41dc26161f439597e42a189131869c46775d8c/crates/open_ai/src/open_ai.rs#L1164-L1184). An installed-editor session and paid chat remain untested.
