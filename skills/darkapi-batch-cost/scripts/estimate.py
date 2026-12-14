"""Estimate standard uncached text costs from the bundled DarkAPI price table."""

import argparse
import csv
from decimal import Decimal
import json
from pathlib import Path


AS_OF = "2026-12-14"
RATES = Path(__file__).resolve().parents[1] / "references" / f"rates-{AS_OF}.csv"


def count(value):
    if not (value.isascii() and value.isdecimal() and len(value) <= 10):
        raise argparse.ArgumentTypeError("Use a nonnegative whole number of up to 10 digits.")
    return int(value)


def usd(amount):
    """Keep subcent costs visible and show at least two decimal places."""
    whole, _, fraction = format(amount, "f").partition(".")
    return whole + "." + fraction.rstrip("0").ljust(2, "0")


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--list", action="store_true", help="Show available model IDs")
    mode.add_argument("--model", help="Exact model ID from --list")
    parser.add_argument("--requests", type=count, help="Number of requests in this batch")
    parser.add_argument("--input", type=count, help="Input tokens per request")
    parser.add_argument("--output", type=count, nargs="+", help="One or two reply lengths in tokens")
    args = parser.parse_args()

    with RATES.open(encoding="utf-8", newline="") as data:
        models = {row["model"]: row for row in csv.DictReader(data)}
    if args.list:
        if any(value is not None for value in (args.requests, args.input, args.output)):
            parser.error("Use --list alone to show model IDs.")
        print(json.dumps({"rates_as_of_utc": AS_OF, "models": sorted(models)}, indent=2))
        return

    if args.model not in models:
        parser.error("Unknown model ID. Use --list to see the offline catalog.")
    if not args.requests or args.requests > 1_000_000_000:
        parser.error("Set --requests to a whole number from 1 to 1000000000.")
    if not args.input:
        parser.error("Set --input to a positive number of tokens per request.")
    if not args.output or len(args.output) > 2:
        parser.error("Provide one or two reply lengths with --output.")

    row = models[args.model]
    limit = int(row["context_tokens"])
    maximum = int(row["max_output_tokens"])
    if max(args.output) > maximum:
        parser.error(f"Each reply must fit within {maximum} output tokens.")
    if args.input + max(args.output) > limit:
        parser.error(f"Input plus each reply must fit within {limit} total tokens.")

    input_cost = args.input * Decimal(row["input_usd_per_million"])
    output_rate = Decimal(row["output_usd_per_million"])
    totals = [
        args.requests * (input_cost + tokens * output_rate) / 1_000_000
        for tokens in args.output
    ]
    result = {
        "rates_as_of_utc": AS_OF,
        "pricing": "Standard uncached text tokens only",
        "model": args.model,
        "input_usd_per_million": row["input_usd_per_million"],
        "output_usd_per_million": row["output_usd_per_million"],
        "context_tokens": limit,
        "max_output_tokens": maximum,
        "requests": args.requests,
        "input_tokens_per_request": args.input,
        "output_tokens_per_reply": args.output,
        "totals_usd": [usd(amount) for amount in totals],
    }
    if len(totals) == 2:
        result["change_usd"] = usd(totals[1] - totals[0])
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
