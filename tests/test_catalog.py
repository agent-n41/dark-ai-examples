"""Check the notebook against small, offline catalogs."""
from contextlib import redirect_stdout
from io import BytesIO, StringIO
import json
from pathlib import Path
import unittest
from unittest.mock import patch


ROOT = Path(__file__).resolve().parents[1]
NOTEBOOK = ROOT / "find-models.ipynb"
CHAT = dict(id="lab/vision", category="text", isEnabled=True, supportsVision=True,
            supportsTools=True, contextWindow=128_000, gatewayMaxOutputTokens=4096,
            activeProvidersCount=1)
IMAGE = dict(id="lab/studio", category="image", isEnabled=True, aspectRatios=["4:5"],
             capabilities=["i2i"], activeProvidersCount=1)


def run_notebook(chat, images, healthy=True):
    expected = {
        "https://api.darkapi.ai/health": {"ok": healthy},
        "https://api.darkgen.ai/health": {"ok": True},
        "https://darkapi.ai/api/v1/models": {"models": chat},
        "https://darkgen.ai/api/v1/models": {"models": images},
    }
    seen = []

    def get(url, *, timeout):
        if url not in expected or url in seen or not 0 < timeout <= 30:
            raise AssertionError("Expected one public GET per URL and a bounded timeout")
        seen.append(url)
        return BytesIO(json.dumps(expected[url]).encode())

    notebook = json.loads(NOTEBOOK.read_text(encoding="utf-8"))
    namespace = {}
    output = StringIO()
    with patch("urllib.request.urlopen", get), redirect_stdout(output):
        for cell in notebook["cells"]:
            if cell["cell_type"] == "code":
                exec(compile("".join(cell["source"]), "find-models.ipynb", "exec"), namespace)
    if set(seen) != set(expected):
        raise AssertionError("Missing connectivity or catalog check")
    return output.getvalue()


class CatalogTest(unittest.TestCase):
    def test_selects_vision_tool_and_edit_models(self):
        chat = [CHAT, dict(CHAT, id="lab/no-vision", supportsVision=False),
                dict(CHAT, id="lab/plain", supportsTools=False),
                dict(CHAT, id="lab/small", contextWindow=127_999),
                dict(CHAT, id="lab/short", gatewayMaxOutputTokens=4095),
                dict(CHAT, id="lab/embedding", category="embedding"),
                dict(CHAT, id="lab/gone", activeProvidersCount=0)]
        images = [IMAGE, dict(IMAGE, id="lab/square", aspectRatios=["1:1"]),
                  dict(IMAGE, id="lab/disabled", isEnabled=False),
                  dict(IMAGE, id="lab/text-only", capabilities=["t2i"])]
        text = run_notebook(chat, images)
        self.assertIn(CHAT["id"], text)
        self.assertIn(IMAGE["id"], text)
        for row in chat[1:] + images[1:]:
            self.assertNotIn(row["id"], text)

    def test_empty_shortlist_never_relaxes_filters(self):
        output = run_notebook([{}, {"category": "audio"}], [dict(IMAGE, capabilities=None)])
        self.assertEqual(output.count("No matches"), 2)

    def test_health_failure_stops_the_check(self):
        with self.assertRaisesRegex(RuntimeError, "DarkAPI"):
            run_notebook([CHAT], [IMAGE], healthy=False)

    def test_postman_key_instructions(self):
        readme = (ROOT / "README.md").read_text(encoding="utf-8")
        self.assertNotIn("a read-scoped key", readme)
        self.assertIn("spend_limit_exceeded", readme)
        collection = json.loads((ROOT / "DarkAPI-First-Connection.postman_collection.json").read_text())
        self.assertEqual([x["request"]["method"] for x in collection["item"]], ["GET"] * 3)
        self.assertFalse(any(x.get("value") for x in collection["variable"]))
