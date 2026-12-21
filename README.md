# Dark AI examples

Find a model for your project, connect a client, or test a workflow locally.

**Start without a key.** [Preview the Python notebook](find-models.ipynb) or [open it in Colab](https://colab.research.google.com/github/agent-n41/dark-ai-examples/blob/main/find-models.ipynb). The notebook checks both services and filters their public catalogs. Try finding a vision model with tool calling and an image editor that supports a 4:5 crop. Change the crop to 1:1 and compare the IDs. No inference runs. Colab may ask you to sign in.

| Task | Example |
| --- | --- |
| Translate a single text request between Chat Completions, Responses and Messages | [Offline JSON converter](#convert-a-text-request) |
| Choose the built-in DarkAPI provider in Fabric | [Fabric v1.4.619 setup](https://darkapi.ai/guides/openai-compatible-clients.html#fabric) · [Release notes](https://github.com/danielmiessler/Fabric/releases/tag/v1.4.619) |
| Rehearse a streamed tool call and a rejected key | [Hermes Agent with DarkAPI](hermes/) |
| Search three DarkGen guides with one embedding batch | [DarkAPI with LlamaIndex](llamaindex/) |
| Stream a product brief and handle an interrupted reply | [DarkAPI with the Vercel AI SDK](vercel-ai-sdk/) |
| Plan a product photo without a checkpoint | [ComfyUI planner and workflow](comfyui-darkgen/) |
| Compare image prices for your next batch | [Open WebUI price tool](open-webui/) · [See the two Studio renders](https://darkgen.ai/guides/nano-banana-2-vs-pro?utm_source=github&utm_medium=examples&utm_campaign=nano_compare&utm_content=price_tool#examples) |
| Read a simulated stream and catch a rejected key | [OpenCode and Python](opencode/) |
| Test routing, streaming and key isolation locally | [DarkAPI with LiteLLM Proxy](litellm-proxy/) |
| Set up per-user keys and test chat locally | [DarkAPI with LibreChat](librechat/) |
| Score two support tickets without a grading model | [DarkAPI with Promptfoo](promptfoo/) |
| Validate a proposed order line before taking action | [DarkAPI with LangChain](langchain/) |
| Check whether 1,000 descriptions and 2,000 image drafts fit $50 | [Bruno budget checks](bruno/) · [Fetch in Bruno](https://fetch.usebruno.com?url=https://github.com/agent-n41/dark-ai-examples.git) · [Download ZIP](https://darkapi.ai/downloads/Dark-AI-Bruno.zip) |
| Browse the OpenAPI files without signing in | [DarkAPI in Redoc](https://redocly.github.io/redoc/?url=https%3A%2F%2Fdarkapi.ai%2Fopenapi.json&nocors) · [DarkGen in Redoc](https://redocly.github.io/redoc/?url=https%3A%2F%2Fdarkgen.ai%2Fopenapi.json&nocors) |
| Find a model or check a Studio estimate without a key | [Postman walkthrough](#compare-models-in-postman) |
| Check a hosted API connection | [Postman collection](#check-an-api-connection) |
| Bring your own key | [Dify chat and embeddings](byok/#dify) · [LiteLLM chat](byok/#litellm) · [OpenClaw provider](byok/#openclaw) |
| Try a terminal client without a key | [Pi and Simon Willison’s LLM](byok/terminal/) |
| Set up a desktop chat client | [Cherry Studio](byok/desktop.md#cherry-studio) · [NextChat](byok/desktop.md#nextchat) |
| Set up chat in an editor or check image sizes offline | [CodeCompanion for Neovim](byok/codecompanion/) · [Zed chat and image ratios](byok/zed/) |
| Audit a CSV of AI workloads against budgets and approved backups | [n8n form and sample report](n8n/workload-audit/) |
| Prepare product shoots and flag missing approvals | [DarkGen shot list and printable review cards](n8n/packshot-review/) |
| Check vision, tools and token limits before a request | [Manual n8n workflow](n8n/) |
| Import a keyless desktop preset or add a custom endpoint | [Chatbox and Jan](byok/additional/) |
| Set up editor chat or troubleshoot a custom endpoint | [Continue and SillyTavern](byok/continue-sillytavern/) |
| Configure a client | [Page Assist](page-assist.md) · [Open WebUI](client-setup.md#open-webui) · [Cline](client-setup.md#cline-in-vs-code) · [Aider](client-setup.md#aider-in-the-terminal) |
| Estimate a batch | [Interactive token calculator](https://darkapi.ai/guides/token-cost.html?utm_source=github&utm_medium=examples&utm_campaign=batch_cost) |
| Budget a search index | [Compare three embedding models for 100,000 documents](https://darkapi.ai/guides/embedding-costs) |
| Estimate transcription cost | [Price a 30-minute interview with Whisper](https://darkapi.ai/models/openai/whisper-large-v3-turbo) |
| Compare model costs offline | [Downloadable calculator](#compare-two-reply-lengths) |
| Give a coding assistant an offline task | [Budget a batch or plan a product gallery](#try-an-offline-skill) |
| Check three product briefs for extraction errors | [Offline scoring script](brief-check/) |
| Plan a product gallery | [Six-shot CSV](darkgen-shot-list.csv) · [Brief builder and n8n](#prepare-a-product-photo-without-generating-one) |
| Keep two branches open | [Git worktree lab](#try-two-independent-edits) |
| Request a media quote from an assistant | [DarkGen Studio MCP](https://github.com/agent-n41/darkgen-mcp#first-session) |

## Convert a text request

[Download the converter](https://raw.githubusercontent.com/agent-n41/dark-ai-examples/main/request-converter.html) and save it as `request-converter.html`. Open the saved file in your browser. Select **Responses** to put the prompt in `input`, or **Messages** to put the instruction in `system`. **Copy JSON** copies only the request body.

The converter accepts one text prompt, an optional system instruction, a model identifier and an explicit token limit from 1 to 32,768. Input is limited to 64,000 characters. Use sample data and leave out keys and private content. Requests with extra fields, tool calls, attachments or multiple turns require manual conversion.

No model is called. Sending the result to a live endpoint costs money. Check the [API documentation](https://darkapi.ai/docs) and [estimate the cost](https://darkapi.ai/guides/token-cost.html) first. Model capabilities and output limits vary.

## Try an offline skill

| Skill | Example request |
| --- | --- |
| [DarkAPI batch cost](skills/darkapi-batch-cost/SKILL.md) | Compare 2,000 and 5,000 token replies on DeepSeek V4.1 Flash for 1,000 requests with 10,000 input tokens each. |
| [DarkGen shot list](skills/darkgen-shot-list/SKILL.md) | Plan a square shop photo and a wide banner for one smoked glass bottle with a silver cap. Keep the lighting fixed and leave the left half of the banner clear for a headline. |

**Preview without installing a skill.** From a clone of this repository, run the following command with Node.js 22.20+ on macOS or Linux. The first run may download the [Skills CLI](https://github.com/vercel-labs/skills/blob/main/docs/commands.md#skills-add).

```sh
DISABLE_TELEMETRY=1 npx skills@1.12.1 add . --list
```

Look for `darkapi-batch-cost` and `darkgen-shot-list`. This checks the local files even when directory search has no results. You can also [run the calculator](#compare-two-reply-lengths) or [open the six-shot CSV](skills/darkgen-shot-list/references/darkgen-shot-list.csv) directly.

**Optional install.** Review the files, then choose one command in your project. These examples disable installer telemetry.

```sh
DISABLE_TELEMETRY=1 npx skills add agent-n41/dark-ai-examples --skill darkapi-batch-cost
DISABLE_TELEMETRY=1 npx skills add agent-n41/dark-ai-examples --skill darkgen-shot-list
```

Alternatively, from a clone, run `copilot --disable-client-telemetry --plugin-dir . skill list` to check both skills. Omit `skill list` to load them for one session. The skills use local files and need no DarkAPI or DarkGen key. Your coding assistant may have its own usage fees.

If you want to try a result in a browser, [compare a token budget](https://darkapi.ai/guides/token-cost.html?utm_source=github&utm_medium=skill&utm_campaign=batch_cost) or [edit a product brief](https://darkgen.ai/guides/packshot-brief.html?utm_source=github&utm_medium=skill&utm_campaign=packshot). Both guides work without an account. Generating an image in Studio is a separate paid step.

## Compare two reply lengths

Open the [live calculator](https://darkapi.ai/guides/token-cost.html?utm_source=github&utm_medium=examples&utm_campaign=batch_cost) or download [batch-cost.html](batch-cost.html) and open it locally. Neither path requires a key. The offline version uses a snapshot from 14 December 2026.

Try 1,000 requests with 10,000 input tokens each. At $0.12 per million input tokens and $0.48 per million output tokens, replies of 2,000 tokens cost $2.16 for the batch. Increase them to 5,000 and the total becomes $3.60. Change the workload to match your own use. Check current prices before budgeting.

To reproduce the $1.44 difference without an assistant, run Python 3 from the repository root.

```sh
python3 -I skills/darkapi-batch-cost/scripts/estimate.py \
  --model deepseek/deepseek-v4.1-flash --requests 1000 --input 10000 --output 2000 5000
```

Use `--list` alone to see all 27 model IDs. Run `python3 -B -m unittest discover -s tests` to check the costs, input limits and shot list.

## Compare models in Postman

[Download the public collection](https://raw.githubusercontent.com/agent-n41/dark-ai-examples/main/Dark-AI-Public.postman_collection.json) or [review the JSON](Dark-AI-Public.postman_collection.json). Import it into Postman with no environment selected.

You can inspect the saved responses before sending anything. Each example uses selected public fields captured on December 20, 2026.

| Example | What to check |
| --- | --- |
| Mistral Large 4 and Claude Sonnet 5.5 | For 10,000 input and 2,000 output tokens, multiply the two per-million rates by 0.01 and 0.002 respectively, then add. At the saved rates, Mistral costs $0.00928 and Sonnet costs $0.018 before cache discounts. |
| FLUX.3 Klein and Nano Banana 2 | Both list `4:5` and `i2i`. Only Klein lists `inpaint` in this pair. |
| Product Ad Packshot Studio | The example lists the three field labels and a $0.2223 estimate for the whole workflow. Check the current quote before running it. |

For a current comparison, send each public request and open its visualization.

1. **Compare vision models.** See what 10,000 input and 2,000 output tokens would cost before cache discounts. The list requires vision, tool calling, a 128k context window and room for 4,096 output tokens.
2. **Find a portrait editor.** See which image editors list a 4:5 crop and which also support inpainting.
3. **Check a product photo estimate.** See the published estimate and three form fields for one Studio run. This Flow has its own settings, independent of the model lists.

All three requests are public GETs. They send no prompts or files and start no paid jobs. Check [DarkAPI rates](https://darkapi.ai/models?utm_source=github&utm_medium=examples&utm_campaign=first_connection&utm_content=postman_rates) or [DarkGen models](https://darkgen.ai/models?utm_source=github&utm_medium=examples&utm_campaign=studio_mcp&utm_content=postman_editors) before using a model with your account.

## Check an API connection

[Import the Postman collection](DarkAPI-First-Connection.postman_collection.json) and run its three GET requests in order. With no environment selected, expect HTTP 200 on health and HTTP 401 on models and balance. The latter two require authentication. The collection contains synthetic responses for comparison.

For an account check, use a dedicated DarkAPI key with a spending limit. You can restrict **Allowed Models** to the model you need. Set the key as the local Postman environment value for `darkapi_read_key` and leave the shared value blank. The collection only sends GET requests. The variable name does not make the key read-only.

Run **Read account balance** first. A successful response with a zero balance confirms authentication. You can also use **Copy Command** on the cURL tab when you create a key. Paste the key only at the hidden terminal prompt.

Then run **List available models** and look for the model ID your application expects. If you see [`402 spend_limit_exceeded`](https://darkapi.ai/guides/openai-compatible-clients.html#key-limit), check whether the key’s limit is zero or exhausted. **Read account balance** can still work in either case.

See the [client setup guide](client-setup.md) for Open WebUI, Cline and Aider. Sending a model prompt can incur a charge.

[Watch the 40-second local demonstration](https://darkapi.ai/downloads/darkapi-first-request.mp4) · [Read the API documentation](https://darkapi.ai/docs?utm_source=github&utm_medium=examples&utm_campaign=first_connection)

## Prepare a product photo without generating one

Try the [six-shot example](darkgen-shot-list.csv). The grid photo needs a clean outline, while the banner needs space for a headline. Use the same subject for both and compare what changes in the framing.

1. Open the [brief builder](https://darkgen.ai/guides/packshot-brief.html?utm_source=github&utm_medium=examples&utm_campaign=packshot). Describe a product, select a light and reserve room for a headline. For an example from the CSV, choose **Freeform** and paste the brief, exclusions and seed into their matching fields.
2. In n8n, import the [guided workflow](n8n/packshot-guided.json) or the [same workflow without notes](packshot-handoff.n8n.json). Open **Write your brief**, edit the three fields and run it manually.
3. Check **Copy into Studio** for your brief, exclusions, seed and the public Flow estimate. The workflow reads the published estimate and does not send the brief to the generation service.
4. If you choose to use Studio, paste the fields and check its current estimate before deciding whether to pay for a run.

[Watch the 22-second walkthrough](https://darkgen.ai/guides/packshot-brief/mobile-demo.mp4) · [Open the Studio form](https://darkgen.ai/app/product-ad-packshot-studio?utm_source=github&utm_medium=examples&utm_campaign=packshot&utm_content=studio_form)

## Try two independent edits

Read [worktree-lab.sh](worktree-lab.sh) and run `sh worktree-lab.sh` from the directory containing the file. The exercise requires a POSIX shell and Git 2.28 or later. It creates a temporary repository, makes a different edit on each branch and removes the demo on exit.

Look for `search.txt` on `fix/search`, `guide.txt` on `docs/guide` and a clean `main` branch. The [macOS worktree guide](https://darkapi.ai/guides/parallel-worktrees.html?utm_source=github&utm_medium=examples&utm_campaign=worktree_lab) explains how to set up permanent folders in your own project.

## Link an existing account to Telegram

Start in the website settings of the account you already use. [Follow the linking guide](https://darkapi.ai/guides/telegram-linking.html?utm_source=github&utm_medium=examples&utm_campaign=link_telegram) for each product and check both statuses. Keep one-time links out of screenshots and issues. [Open Web ID](https://t.me/darkgenai?start=link__s_github_c_webid) to check your next step in the bot.
