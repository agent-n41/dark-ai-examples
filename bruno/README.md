# Can 1,000 product listings fit a $50 AI budget?

Estimate one description and two portrait image drafts per product. The example reserves $5 for text and $45 for images. Both checks use public model catalogs. They send no prompts or files and start no paid jobs.

## Run the two checks

Open this folder as a collection in [Bruno](https://www.usebruno.com/). Review the two YAML files, leave the environment empty, use Safe Mode and run the collection. No API key is needed. With [Bruno CLI](https://docs.usebruno.com/bru-cli/overview) installed, you can run this from the collection folder.

```sh
bru run --sandbox safe --disable-cookies
```

Look for two successful GET requests, two HTTP status checks and two passing tests. Open the console or read the CLI output for each estimate. If the catalog changes, a failed test can flag a missing model, unsupported crop, different billing unit or higher estimate. These checks do not enforce a spending limit on your account.

## Example result on 20 December 2026

| Workload | Public rates in USD | Estimate | Allowance |
| --- | --- | ---: | ---: |
| 1,000 descriptions with [Claude Sonnet 5.5](https://darkapi.ai/models/anthropic/claude-sonnet-5.5) | $0.90 input and $4.50 output per million tokens | $4.05 | $5.00 |
| 2,000 separate 1K drafts with [Nano Banana 2](https://darkgen.ai/models/google/nano-banana-2) | $0.022 per image | $44.00 | $45.00 |
| **Total** | | **$48.05** | **$50.00** |

The text check assumes one uncached call per listing with 2,000 input and 500 output tokens. It rounds each call to the nearest millionth of a dollar, with a one-millionth minimum. The image check requires 4:5 text-to-image support and uses the base 1K rate. The two allowances are independent. Money left in one does not raise the other.

The [DarkAPI catalog](https://darkapi.ai/api/v1/models) and [DarkGen catalog](https://darkgen.ai/api/v1/models) change over time. Review current rates before generating anything. Retries, extra takes, higher resolutions, funding minimums, discounts and route adjustments are outside this estimate. [Try different token counts](https://darkapi.ai/guides/token-cost.html) or [compare example crops](https://darkgen.ai/guides/nano-banana-2-vs-pro#examples).
