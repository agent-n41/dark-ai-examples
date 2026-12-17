# DarkGen Packshot Planner for ComfyUI

Turn one product description into a square product photo brief. Choose a surface, position the product and leave room for an ad headline. The example runs offline and costs **$0 in DarkGen charges**. It prepares text. No checkpoint, API key or extra Python package is required.

## Try a shot

1. Copy the whole `comfyui-darkgen` folder into your ComfyUI `custom_nodes` directory. Check that `custom_nodes/comfyui-darkgen/__init__.py` exists. Restart ComfyUI.
2. Open [examples/product-shot.json](examples/product-shot.json) in ComfyUI. It includes the planner and two built-in **Preview as Text** nodes. You can also search for **DarkGen Packshot Planner** and connect `studio_note` to **Preview as Text** yourself.
3. Queue once with the defaults. The first preview should place an amber pump bottle on pale limestone, leave the right third empty and show seed `202602`. The second shows a JSON draft for developers.
4. Try `brushed steel travel mug with a charcoal lid`, **Dark slate** and **Left**. Queue again. Look for rim lighting and space on the left. Each text field accepts up to 500 characters.

## Use the result

- **Stay local.** Connect `positive` and `negative` to the text inputs of your own prompt encoders. Connect `seed` to a sampler that accepts an integer. The bundled graph only previews text.
- **Open Studio.** Copy the three values under **Product Brief**, **Exclude Artifacts** and **Packshot Seed** from `studio_note` into [Product Ad Packshot Studio](https://darkgen.ai/app/product-ad-packshot-studio). Review the estimate there. Choose **Run Flow App** only if you intend to pay for that run.
- **Inspect the image API draft.** `image_dry_run_json` contains a [DarkGen API](https://darkgen.ai/docs) request body for `POST /v1/images/generations`. It sets `dry_run` to `true` for one square 2K image. The node never submits it. A separate authenticated client can check `dryRun` and `estCostUsd` for that single operation. Keep credentials outside ComfyUI.

## Price and privacy

Leave `lookup_studio_estimate` off to work offline. Turning it on lets ComfyUI read [public Flow metadata](https://darkgen.ai/api/v1/flow/apps/product-ad-packshot-studio) with a fixed HTTPS GET. The server sees the connection IP. No product, seed, exclusions, account credentials or images are sent. The node ignores redirects and limits responses to 64 KiB.

The optional figure covers a complete Studio Flow, including downstream processing. It can differ from a single image estimate. ComfyUI may reuse a previous result. If the lookup fails, the fields change or the price is zero, the draft remains available with the estimate marked unavailable. Check Studio before spending.

Workflow files and queue history can retain widget values. Keep secrets out of all fields. Check the lookup switch in shared workflows. This node cannot start a render or download a result.

## Verify offline

From this folder, run `python3 -B -m unittest discover -s tests -v`. The suite uses synthetic fixtures and a local socket pair to inspect HTTP requests. It exercises graph connections, repeat queues, input validation, price failures and dry-run JSON.

The example uses [ComfyUI workflow JSON v1.0](https://docs.comfy.org/specs/workflow_json) and the [Python custom node interface](https://docs.comfy.org/custom-nodes/backend/server_overview). If a preview is missing, check for the built-in [PreviewAny node](https://github.com/Comfy-Org/ComfyUI/blob/a9d0f809a72b3987c2eb14592d2d8911493578fa/comfy_extras/nodes_preview_any.py).
