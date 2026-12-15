"""Preserve the public examples' no-key, no-generation boundary."""
import json
from pathlib import Path
import unittest


ROOT = Path(__file__).resolve().parents[1]
FLOW = "https://darkgen.ai/api/v1/flow/apps/product-ad-packshot-studio"


def load(path):
    return json.loads((ROOT / path).read_text(encoding="utf-8"))


class PublicImports(unittest.TestCase):
    def test_public_requests(self):
        collection = load("Dark-AI-Public.postman_collection.json")
        self.assertEqual(set(collection), {"info", "item", "auth"})
        self.assertEqual(collection["auth"], {"type": "noauth"})
        expected = ["https://darkapi.ai/api/v1/models",
                    "https://darkgen.ai/api/v1/models", FLOW]
        self.assertEqual([item["request"]["url"] for item in collection["item"]], expected)
        for item in collection["item"]:
            request = item["request"]
            self.assertEqual(set(request), {"method", "url", "description"})
            self.assertEqual(request["method"], "GET")
            self.assertEqual([event["listen"] for event in item["event"]], ["test"])
            script = "\n".join(item["event"][0]["script"]["exec"])
            self.assertIn("pm.test(", script)
            self.assertIn("pm.visualizer.set(", script)
            self.assertNotRegex(script, r"pm\.(sendRequest|environment|globals|vault|require|cookies)|<script|https?://")

    def test_guided_copy_only_adds_notes(self):
        original = load("packshot-handoff.n8n.json")
        guided = load("n8n/packshot-guided.json")
        notes = [n for n in guided["nodes"] if n["type"] == "n8n-nodes-base.stickyNote"]
        self.assertEqual([n["parameters"]["color"] for n in notes], [1, 7, 7])
        self.assertEqual([n for n in guided["nodes"] if n not in notes], original["nodes"])
        self.assertEqual(guided["connections"], original["connections"])
        self.assertIs(guided["active"], False)
        self.assertFalse(guided["pinData"])
        self.assertNotIn('"credentials"', json.dumps(guided))
        requests = [n["parameters"] for n in guided["nodes"] if n["type"].endswith(".httpRequest")]
        self.assertEqual([(r["method"], r["url"]) for r in requests], [("GET", FLOW)])
        self.assertEqual(set(requests[0]), {"method", "url", "options"})
