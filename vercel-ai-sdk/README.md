# Turn a product note into a photo brief with the Vercel AI SDK

[brief.mjs](brief.mjs) turns a note like “White ceramic mug, early light” into one short photography brief. DarkAPI streams the text. The function returns it only after a normal stop, so an incomplete answer stays out of the design workflow. It never requests an image.

## Try it without an account

Use Node.js 22 or newer. From this directory install the pinned packages, then run the offline tests.

```sh
npm ci --ignore-scripts --no-audit --no-fund
npm test
```

Installation uses npm. The tests use the real SDK with a simulated response in memory. They need no key or model access. The first test assembles two text chunks and checks the exact request URL, authorization header and model ID. The others cover rejected requests, an incomplete stream and missing inputs.

## Why this configuration works

Use the [OpenAI-compatible provider](https://ai-sdk.dev/providers/openai-compatible-providers) with `baseURL` set to `https://api.darkapi.ai/v1`. Its chat model adds `/chat/completions`. Pass the entire provider-prefixed ID to `chatModel`. A bare model string passed directly to the SDK can select a different gateway.

## Optional paid request

**Calling the function with a real key can spend balance.** Check [DarkAPI pricing](https://darkapi.ai/models?utm_source=github&utm_medium=guide&utm_campaign=client_setup_2612&utm_content=vercel_sdk_models) and verify that the example model is available for your key. Use a dedicated spend-limited key. Set `DARKAPI_KEY` privately in your server environment. Keep it out of browser bundles, notebooks and committed files.

Save the following as a separate server-side module next to `brief.mjs` only if you intend to run it.

```js
import { writeBrief } from './brief.mjs';

const brief = await writeBrief('A white stoneware mug, early light.', process.env.DARKAPI_KEY);
console.log(brief);
```

The example requests up to 160 output tokens. It disables SDK retries and rejects redirects. A timeout or interrupted stream may occur after a provider has started work. Check [usage](https://darkapi.ai/console/usage) before trying again.

For a zero-cost next step, use the framing and lighting ideas in the [DarkGen product brief builder](https://darkgen.ai/guides/packshot-brief.html?utm_source=github&utm_medium=examples&utm_campaign=packshot&utm_content=vercel_sdk_brief). Rendering in Studio is a separate paid action.
