-- Add this function under adapters.http.darkapi in your CodeCompanion setup.
return function()
  local model = "deepseek/deepseek-v4.1-flash"
  return require("codecompanion.adapters").extend("openai_compatible", {
    name = "darkapi",
    formatted_name = "DarkAPI",
    env = {
      url = "https://api.darkapi.ai",
      chat_url = "/v1/chat/completions",
      api_key = function()
        local key = vim.env.DARKAPI_KEY or ""
        assert(key ~= "" and not key:find("%s"), "Set DARKAPI_KEY to the raw token without a Bearer prefix")
        return key
      end,
    },
    schema = { model = { default = model, choices = { model } } },
    opts = { stream = true, tools = false, vision = false },
    parameters = { max_tokens = 256 },
    raw = { "--retry", "0", "--no-location" },
  })
end
