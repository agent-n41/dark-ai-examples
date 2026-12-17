"""Plan a product shot in ComfyUI. No authentication or rendering."""

from http.client import HTTPSConnection, HTTPException
import json
import re

FLOW = "product-ad-packshot-studio"
STUDIO_URL = f"https://darkgen.ai/app/{FLOW}"
FLOW_FIELDS = {"Product Brief": "textarea", "Exclude Artifacts": "textarea", "Packshot Seed": "number"}
MAX_RESPONSE = 65536
MAX_SEED = 2147483647
SECRET = re.compile(r"dg_live_|\bbearer\s+\S+|\bapi[-_ ]?key\s*[:=]", re.I)
SETS = {
    "Warm limestone": (
        "Set it on pale limestone. Rake soft afternoon light across the stone "
        "and bounce a warm fill into the shadows."
    ),
    "Dark slate": (
        "Place it on honed slate against charcoal. Trace its silhouette with a narrow "
        "rim light and lift the front detail with a white card."
    ),
    "White sweep": (
        "Stand it on a seamless white sweep. Use a broad overhead softbox and "
        "leave a short contact shadow under the base."
    ),
}
FRAMING = {
    "Right": "Keep the product fully visible on the left and leave the right third clear for copy.",
    "Left": "Keep the product fully visible on the right and leave the left third clear for copy.",
    "Center product": "Keep the full product centered with even margins on all sides.",
}


def _text(value):
    if not isinstance(value, str) or len(value) > 500:
        raise ValueError("Use up to 500 characters per text field.")
    if SECRET.search(value):
        raise ValueError("Remove credentials from your workflow.")
    return " ".join(value.split())


def _studio_estimate():
    """Fetch only anonymous public metadata. No input from the graph goes on the wire."""
    unavailable = "Studio Flow estimate unavailable."
    try:
        connection = HTTPSConnection("darkgen.ai", timeout=5)
        try:
            connection.request("GET", f"/api/v1/flow/apps/{FLOW}", headers={"Accept": "application/json"})
            with connection.getresponse() as response:
                if response.status != 200 or response.headers.get_content_type() != "application/json":
                    return unavailable
                raw = response.read(MAX_RESPONSE + 1)
        finally:
            connection.close()
        if len(raw) > MAX_RESPONSE:
            return unavailable
        app = json.loads(raw)["app"]
        if app["slug"] != FLOW or app["isEnabled"] is not True:
            return unavailable
        if not isinstance(app["inputs"], list) or len(app["inputs"]) != len(FLOW_FIELDS):
            return unavailable
        if {field["label"]: field["fieldType"] for field in app["inputs"]} != FLOW_FIELDS:
            return unavailable
        usd = app["estCostUsd"]
        # A failed server-side estimate can be represented as zero.
        if type(usd) not in (int, float) or not 0.000001 <= usd <= 100_000_000:
            return unavailable
        return f"Studio Flow estimate per run · ${usd:.6f}"
    except (HTTPException, OSError, ValueError, KeyError, TypeError, RecursionError):
        return unavailable


class DarkGenPackshot:
    CATEGORY = "DarkGen"
    DESCRIPTION = "Compose local prompts, a Studio brief and a dry-run request for one image."
    FUNCTION = "prepare"
    RETURN_TYPES = ("STRING", "STRING", "INT", "STRING", "STRING")
    RETURN_NAMES = ("positive", "negative", "seed", "studio_note", "image_dry_run_json")

    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "product": ("STRING", {
                    "default": "frosted amber pump bottle with a black collar",
                    "multiline": True,
                }),
                "set_design": (list(SETS),),
                "copy_space": (list(FRAMING),),
                "exclude": ("STRING", {
                    "default": "Extra products, fake lettering, watermarks, clipped edges, harsh glare.",
                    "multiline": True,
                }),
                "shot_seed": ("INT", {"default": 202602, "min": 0, "max": MAX_SEED}),
                "lookup_studio_estimate": ("BOOLEAN", {
                    "default": False,
                    "tooltip": "Read the public Flow price from darkgen.ai. No brief or key is sent.",
                }),
            }
        }

    def prepare(self, product, set_design, copy_space, exclude, shot_seed, lookup_studio_estimate):
        product = _text(product).rstrip(". ")
        if not product:
            raise ValueError("Describe one product, including its material and finish.")
        exclude = _text(exclude)
        if type(shot_seed) is not int or not 0 <= shot_seed <= MAX_SEED:
            raise ValueError(f"Choose an integer seed from 0 to {MAX_SEED}.")
        if set_design not in SETS or copy_space not in FRAMING:
            raise ValueError("Choose the set and copy space from the menus.")
        if type(lookup_studio_estimate) is not bool:
            raise ValueError("Use the switch to enable or disable the public price lookup.")
        prompt = f"Square product photograph of one {product}. {SETS[set_design]} {FRAMING[copy_space]}"
        price = _studio_estimate() if lookup_studio_estimate else "Offline · Studio estimate not requested."
        note = (
            f"ComfyUI draft · $0\n{price}\n"
            f"{STUDIO_URL}\nCheck the paid Flow estimate in Studio before running.\n\n"
            f"Product Brief\n{prompt}\n\n"
            f"Exclude Artifacts\n{exclude}\n\n"
            f"Packshot Seed\n{shot_seed}"
        )
        image = {
            "dry_run": True,
            "model": "google/imagen-4-ultra",
            "aspect_ratio": "1:1",
            "resolution": "2K",
            "n": 1,
            "seed": shot_seed,
            "prompt": prompt,
            "negative_prompt": exclude,
        }
        return prompt, exclude, shot_seed, note, json.dumps(image, indent=2, ensure_ascii=False)


NODE_CLASS_MAPPINGS = {"DarkGenPackshot": DarkGenPackshot}
NODE_DISPLAY_NAME_MAPPINGS = {"DarkGenPackshot": "DarkGen Packshot Planner"}
__all__ = ["NODE_CLASS_MAPPINGS", "NODE_DISPLAY_NAME_MAPPINGS"]
