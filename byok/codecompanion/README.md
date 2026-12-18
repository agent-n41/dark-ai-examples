# Use DarkAPI chat in CodeCompanion.nvim

Open an optional text chat in Neovim without changing the default adapter for your other work. [darkapi.lua](darkapi.lua) selects `deepseek/deepseek-v4.1-flash`, streams replies and requests up to 256 output tokens per turn. Tools and vision are off.

This is a DarkAPI example, prepared with AI assistance. It extends [CodeCompanion’s compatibility template](https://github.com/olimorris/codecompanion.nvim/blob/v20.6.0/doc/guides/openai-compatible-providers.md). DarkAPI maintains the recipe independently.

## Open a chat without sending a prompt

1. Start with a working [CodeCompanion setup](https://github.com/olimorris/codecompanion.nvim/tree/v20.6.0). Run `:checkhealth codecompanion` if needed.
2. Save [darkapi.lua](darkapi.lua) as `lua/darkapi.lua` inside your Neovim config directory. Run `:echo stdpath('config')` to find it.
3. Add `darkapi = require("darkapi")` to your existing `adapters.http` table. A minimal setup looks like this.

```lua
require("codecompanion").setup({
  adapters = {
    http = {
      darkapi = require("darkapi"),
    },
  },
})
```

4. Restart Neovim in an empty working directory. With no visual selection, run the [chat command](https://github.com/olimorris/codecompanion.nvim/blob/v20.6.0/doc/commands.md).

```vim
:CodeCompanionChat adapter=darkapi
```

Stop at the empty chat for a keyless check. The recipe sets both the model default and the available choices so opening a chat does not need a model lookup. Existing plugins, project rules and background actions can add context or make their own calls. Review those settings before sending private code.

## Optional paid turn

Supply a dedicated, spend-limited key through `DARKAPI_KEY` in Neovim’s environment. Use the raw token. Keep it out of Lua, chat history and shared logs. Restart Neovim if you changed its parent environment. Check [current rates](https://darkapi.ai/models) first. The output cap leaves input and chat history billable.

For a small synthetic example, type `Summarize in five words: corrected CSV export.` and use your configured Send action. In the default mappings, Ctrl-S sends the message.

## Troubleshooting

- The template joins `https://api.darkapi.ai` and `/v1/chat/completions`. Adding `/v1` to the host would duplicate the path.
- A missing key, whitespace or a pasted `Bearer ` prefix stops the request locally. For HTTP 401, verify the key privately. For HTTP 402, check available balance and the key’s spend limit.
- This adapter disables curl retries and redirects. After an interrupted reply, check request history before sending again.
- For a different model, edit the single `model` variable. Keep its full provider prefix. Check the [current price](https://darkapi.ai/models?utm_source=github&utm_medium=guide&utm_campaign=client_setup_2612&utm_content=codecompanion_models) and confirm access before sending.

Tested in a clean Neovim 0.13.0 chat with CodeCompanion v20.6.0 and synthetic replies on loopback. The check covered the route, authorization, token limit, streamed text, token usage, invalid local keys, redirect and error handling. No live inference was run.
