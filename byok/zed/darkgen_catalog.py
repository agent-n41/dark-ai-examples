"""Look up image aspect ratios. Only --public enables a catalog GET."""

import argparse
import http.client
import json
import re
import sys

LIMIT = 1_048_576
SAMPLE = {"models": [
    {"id": "demo/square", "category": "image", "isEnabled": True,
     "activeProvidersCount": 1, "aspectRatios": ["1:1"]},
    {"id": "demo/wide", "category": "image", "isEnabled": True,
     "activeProvidersCount": 1, "aspectRatios": ["1:1", "16:9", "21:9"]},
]}
MODEL = re.compile(r"[A-Za-z0-9][A-Za-z0-9_.-]{0,62}/[A-Za-z0-9][A-Za-z0-9_.-]{0,95}")
RATIO = re.compile(r"[1-9][0-9]{0,3}:[1-9][0-9]{0,3}")


def unique_fields(pairs):
    result = dict(pairs)
    if len(result) != len(pairs):
        raise ValueError("Duplicate field")
    return result


def public_catalog():
    # Keep model IDs and the target ratio local. No forwarding or redirects.
    connection = http.client.HTTPSConnection("darkgen.ai", timeout=6)
    try:
        connection.request("GET", "/api/v1/models", headers={"Accept": "application/json"})
        response = connection.getresponse()
        if response.status != 200 or response.headers.get_content_type() != "application/json":
            raise ValueError("Unexpected response")
        length = response.getheader("Content-Length")
        raw = response.read(LIMIT + 1)
        if len(raw) > LIMIT or (length is not None and int(length) != len(raw)):
            raise ValueError("Unexpected response size")
        return json.loads(raw.decode("utf-8"), object_pairs_hook=unique_fields)
    finally:
        connection.close()


def image_ratios(catalog, model):
    rows = catalog.get("models") if isinstance(catalog, dict) else None
    if not isinstance(rows, list) or not all(isinstance(row, dict) for row in rows):
        raise ValueError("Invalid catalog")
    matches = [row for row in rows if row.get("id") == model]
    if len(matches) != 1:
        return None
    entry = matches[0]
    active = entry.get("activeProvidersCount")
    ratios = entry.get("aspectRatios")
    if (entry.get("category") != "image" or entry.get("isEnabled") is not True
            or type(active) is not int or active <= 0 or not isinstance(ratios, list)
            or not 1 <= len(ratios) <= 64
            or not all(isinstance(ratio, str) and RATIO.fullmatch(ratio) for ratio in ratios)):
        return None
    return ratios


def main(args=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--public", nargs="+", metavar="MODEL", help="Look up 1 to 5 exact image IDs")
    parser.add_argument("--ratio", default="21:9", help="Required aspect ratio (default 21:9)")
    options = parser.parse_args(args)
    models = options.public or ["demo/square", "demo/wide"]
    if not RATIO.fullmatch(options.ratio):
        parser.error("Use a positive ratio such as 16:9.")
    if len(models) > 5 or len(set(models)) != len(models) or not all(MODEL.fullmatch(m) for m in models):
        parser.error("Use up to five distinct provider/model IDs.")
    try:
        data = public_catalog() if options.public else SAMPLE
        print("Public DarkGen catalog" if options.public else "Offline sample")
        unknown = False
        for model in models:
            ratios = image_ratios(data, model)
            if ratios is None:
                print(f"{model}  |  No reliable image listing")
                unknown = True
                continue
            status = "listed" if options.ratio in ratios else "not listed"
            print(f"{model}  |  {options.ratio} {status}  |  {', '.join(ratios)}")
        return 1 if unknown else 0
    except (OSError, ValueError, RecursionError, http.client.HTTPException):
        print("Catalog unavailable. Try again later.", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
