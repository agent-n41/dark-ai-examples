---
name: darkapi-batch-cost
description: Estimate a DarkAPI text batch offline, compare two reply lengths or check whether a workload fits a model’s input and output limits.
---

# DarkAPI batch cost

Use the [bundled calculator](scripts/estimate.py) with Python 3. It reads a [14 December 2026 UTC snapshot](references/rates-2026-12-14.csv) of the [DarkAPI catalog](https://darkapi.ai/api/v1/models). No API key, prompt text or network access is needed.

Use the exact model ID, request count, average input tokens per request and one or two expected output lengths. Include repeated instructions and history in the input. If the user gives a reply cap, label the result as a maximum for that assumed input. If counts are missing, ask for them or label any requested example clearly.

Run these commands from the directory containing this file. Use `--list` to resolve the model ID. If multiple models match, ask which one to use.

```sh
python3 -I scripts/estimate.py --list
python3 -I scripts/estimate.py --model deepseek/deepseek-v4.1-flash \
  --requests 1000 --input 10000 --output 2000 5000
```

Report the snapshot date, model, rates per million tokens and total USD for each reply length in order. The signed change is the second total minus the first. This example goes from $2.16 to $3.60, an increase of $1.44. Retain enough decimals for tiny workloads.

The estimate covers standard uncached text tokens. Cache pricing, extra billed tokens, discounts and other services can change the bill. If the script rejects a workload, explain the failing limit and keep the requested counts intact. Average lengths can hide an oversized individual request.
