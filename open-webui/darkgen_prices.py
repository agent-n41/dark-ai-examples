"""
title: DarkGen Nano Banana prices
description: Compare estimated USD per image and batch totals for Nano Banana 2 and Pro using public DarkGen prices.
version: 1.0.0
"""

import asyncio
import http.client
import json
from decimal import Decimal, DecimalException


# Studio multipliers checked against https://darkgen.ai/guides/nano-banana-2-vs-pro
_MODELS = (
    ("google/nano-banana-2", "Nano Banana 2", "2K"),
    ("google/nano-banana-pro", "Nano Banana Pro", "4K"),
)
_FACTORS = {"1K": Decimal("1"), "2K": Decimal("1.45"), "4K": Decimal("2.20")}
_MAX_BYTES = 1_048_576


def _unique_fields(pairs):
    fields = dict(pairs)
    if len(fields) != len(pairs):
        raise ValueError
    return fields


def _catalog():
    # A direct HTTPS request with default certificate checks. No redirect handling.
    connection = http.client.HTTPSConnection("darkgen.ai", timeout=6)
    try:
        connection.request("GET", "/api/v1/models", headers={"Accept": "application/json"})
        with connection.getresponse() as response:
            if response.status != 200 or response.headers.get_content_type() != "application/json":
                raise ValueError
            length = response.getheader("Content-Length")
            body = response.read(_MAX_BYTES + 1)
            if len(body) > _MAX_BYTES or (length is not None and int(length) != len(body)):
                raise ValueError
    finally:
        connection.close()
    data = json.loads(body, parse_float=Decimal, parse_int=Decimal, object_pairs_hook=_unique_fields)
    if not isinstance(data, dict) or not isinstance(data.get("models"), list):
        raise ValueError
    return data["models"]


def _price(models, model_id, size):
    # Require exactly one enabled row for each known ID. Ignore remote display text.
    row, = [m for m in models if isinstance(m, dict) and m.get("id") == model_id]
    price = row.get("retailUnitUsd")
    if (row.get("isEnabled") is not True or row.get("billingUnit") != "per_image"
            or row.get("category") != "image" or row.get("maxResolution") != size
            or not isinstance(price, Decimal) or not price.is_finite()
            or price.as_tuple().exponent < -6 or not 0 < price < 1_000_000):
        raise ValueError
    return price


def _usd(amount):
    return "$" + format(amount.normalize(), "f")


class Tools:
    async def compare_darkgen_prices(self, images: int = 1) -> str:
        """
        Compare estimated DarkGen prices for Nano Banana 2 and Pro at supported resolutions. Only reads public pricing.
        :param images: Number of images to budget for, a whole number from 1 to 10000.
        """
        if type(images) is not int or not 1 <= images <= 10_000:
            return "Choose a whole number of images from 1 to 10000."

        try:
            models = await asyncio.to_thread(_catalog)
            rows = [
                "DarkGen Studio estimates in USD",
                "",
                f"| Model | Size | Per image | Total for {images} |",
                "|---|---|---:|---:|",
            ]
            for model_id, name, maximum in _MODELS:
                base = _price(models, model_id, maximum)
                for size, factor in _FACTORS.items():
                    unit = base * factor
                    rows.append(f"| {name} | {size} | {_usd(unit)} | {_usd(unit * images)} |")
                    if size == maximum:
                        break
        except (OSError, http.client.HTTPException, ValueError, DecimalException, RecursionError):
            return "DarkGen prices unavailable. Check the public catalog and try again."
        rows.extend([
            "",
            "Public 1K prices from https://darkgen.ai/api/v1/models. "
            "Assumes 2K ×1.45 and 4K ×2.20 (Pro only). "
            "Confirm the current estimate in Studio before generating.",
        ])
        return "\n".join(rows)
