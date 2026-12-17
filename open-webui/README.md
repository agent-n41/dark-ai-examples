# Compare DarkGen image prices in Open WebUI

[darkgen_prices.py](darkgen_prices.py) compares Nano Banana 2 and Nano Banana Pro for a batch of images. It reports the estimated USD per image and the total at each supported resolution. The tool uses only the Python standard library. No DarkGen account, API key or image generation is needed.

## Add it to your own Open WebUI

1. Review the [Python source](darkgen_prices.py). [Open WebUI Workspace Tools](https://docs.openwebui.com/features/tools/) run code on your server. Use a trusted workspace with permission to create tools.
2. In **Workspace → Tools**, choose **+ → Create**. Paste the entire Python file, including the opening metadata block, into the editor. If asked for an ID, use `darkgen_prices`. Save it and leave access private.
3. In a chat with a tool-capable model, use **+ → Tools** to enable **DarkGen Nano Banana prices**. The [tool interface](https://docs.openwebui.com/reference/plugins/tools/) exposes one function, `compare_darkgen_prices(images=1)`. The optional image count is an integer from 1 through 10,000. Your chat provider may charge for model calls separately.

This example targets the regular Python tool runtime. Open WebUI’s [Tool Sandbox](https://docs.openwebui.com/features/tools/#run-workspace-tools-outside-the-server-process-tool-sandbox) restricts network imports. If your instance requires it, use the local check below and keep your security settings in place.

## Try it locally without a chat model

Run these commands from this directory with Python 3.11 or newer. The first runs the offline tests. The second reads the public catalog once.

```sh
python3 -B -m unittest -v test_darkgen_prices
python3 -B -c 'import asyncio, darkgen_prices as d; print(asyncio.run(d.Tools().compare_darkgen_prices(10)))'
```

## How to read the estimate

This example was checked on 17 December 2026 against the [DarkGen catalog](https://darkgen.ai/api/v1/models) and [Studio comparison](https://darkgen.ai/guides/nano-banana-2-vs-pro).

| Model | Size | USD per image | USD for 10 |
|---|---|---:|---:|
| Nano Banana 2 | 1K | $0.022 | $0.22 |
| Nano Banana 2 | 2K | $0.0319 | $0.319 |
| Nano Banana Pro | 1K | $0.042 | $0.42 |
| Nano Banana Pro | 2K | $0.0609 | $0.609 |
| Nano Banana Pro | 4K | $0.0924 | $0.924 |

Each call reads the current 1K `retailUnitUsd` for both enabled image models. Higher resolutions use fixed assumptions of **1.45× for 2K** and **2.20× for 4K**, which only Pro supports. Those factors can change independently of the catalog. Check the Studio estimate before generating.

The tool makes one HTTPS GET to `https://darkgen.ai/api/v1/models`. It sends no image count, chat text, files or credentials. It rejects redirects and returns no estimate if either price is unavailable or invalid. It never submits a job.

The Python interface and live prices were checked directly. Installation in a running Open WebUI instance remains unverified.
