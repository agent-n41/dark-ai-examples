"""Offline checks for the Zed snippets. No provider, editor, or key is required."""

import contextlib
import importlib.util
import io
import json
from pathlib import Path
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parent
SPEC = importlib.util.spec_from_file_location("catalog", ROOT / "darkgen_catalog.py")
catalog = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(catalog)


class ZedExamples(unittest.TestCase):
    def setUp(self):
        mocked = patch.object(catalog.http.client, "HTTPSConnection")
        self.addCleanup(mocked.stop)
        self.connect = mocked.start()
        self.session = self.connect.return_value
        self.response = self.session.getresponse.return_value
        self.response.status = 200
        self.response.getheader.return_value = None
        self.response.headers.get_content_type.return_value = "application/json"
        self.response.read.return_value = json.dumps(catalog.SAMPLE).encode()

    def run_lookup(self, *args):
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf), contextlib.redirect_stderr(buf):
            status = catalog.main(list(args))
        return status, buf.getvalue()

    def test_chat_settings(self):
        data = json.loads((ROOT / "settings.example.json").read_text())
        self.assertEqual(list(data), ["language_models"])
        provider = data["language_models"]["openai_compatible"]["darkapi"]
        self.assertEqual(set(provider), {"api_url", "available_models"})
        self.assertEqual(provider["api_url"] + "/chat/completions",
                         "https://api.darkapi.ai/v1/chat/completions")
        model, = provider["available_models"]
        self.assertEqual(model["name"], "deepseek/deepseek-v4.1-flash")
        self.assertEqual((model["max_tokens"], model["max_output_tokens"]), (256000, 512))
        self.assertEqual(model["capabilities"], {
            "tools": False, "images": False, "parallel_tool_calls": False,
            "prompt_cache_key": False, "chat_completions": True,
            "max_tokens_parameter": True, "interleaved_reasoning": False,
        })

    def test_manual_tasks(self):
        tasks = json.loads((ROOT / "tasks.example.json").read_text())
        self.assertEqual(len(tasks), 2)
        for task in tasks:
            self.assertEqual(set(task), {"command", "args", "label", "save"})
            self.assertEqual(task["save"], "none")
            self.assertEqual(task["command"], "python3")
            self.assertEqual(task["args"][:4], ["-I", "-S", "-B", "byok/zed/darkgen_catalog.py"])
            self.assertNotIn("$", json.dumps(task))
        self.assertEqual(tasks[0]["args"][4:], [])
        self.assertEqual(tasks[1]["args"][4:], ["--public", "google/nano-banana-2",
                                              "google/nano-banana-pro"])

    def test_offline_by_default(self):
        result, output = self.run_lookup()
        self.assertEqual(result, 0)
        self.assertIn("Offline sample", output)
        self.assertIn("demo/wide", output)
        self.connect.assert_not_called()

    def test_fixed_get_and_local_filter(self):
        result, output = self.run_lookup("--public", "demo/wide", "--ratio", "21:9")
        self.assertEqual(result, 0)
        self.assertIn("21:9 listed", output)
        self.assertNotIn("demo/square", output)
        self.connect.assert_called_once_with("darkgen.ai", timeout=6)
        self.session.request.assert_called_once_with(
            "GET", "/api/v1/models", headers={"Accept": "application/json"})
        self.session.close.assert_called_once()

    def test_unknown_does_not_guess(self):
        result, output = self.run_lookup("--public", "demo/missing")
        self.assertNotEqual(result, 0)
        self.assertNotIn("21:9 listed", output)

    def test_block_bad_inputs(self):
        for args in (["--public", "https://example.invalid/x"], ["--public", "demo/x?foo=1"],
                     ["--ratio", "0:1"], ["--public", "demo/wide", "demo/wide"]):
            with self.subTest(args=args), self.assertRaises(SystemExit):
                self.run_lookup(*args)
        self.connect.assert_not_called()

    def test_reject_unsafe_http(self):
        for code, mime in [(301, "application/json"), (503, "application/json"), (200, "text/html")]:
            self.response.status = code
            self.response.headers.get_content_type.return_value = mime
            self.assertNotEqual(self.run_lookup("--public", "demo/wide")[0], 0)
        self.response.read.assert_not_called()
        self.assertEqual(self.session.request.call_count, 3)

    def test_timeout_and_incomplete_body(self):
        self.response.getheader.return_value = "123456"
        self.assertNotEqual(self.run_lookup("--public", "demo/wide")[0], 0)
        self.response.read.side_effect = TimeoutError("fixture")
        self.assertNotEqual(self.run_lookup("--public", "demo/wide")[0], 0)
        self.assertEqual(self.session.close.call_count, 2)

    def test_bad_catalog(self):
        model = catalog.SAMPLE["models"][1]
        bad = [b'{"models":[],"models":[]}', b"{", b'{"models":[null]}',
               b'x' * (catalog.LIMIT + 1), json.dumps({"models": [model, model]}).encode()]
        for field, value in [("isEnabled", False), ("activeProvidersCount", 0),
                             ("activeProvidersCount", True), ("aspectRatios", ["21:9\x1b[31m"]),
                             ("aspectRatios", None), ("category", "video")]:
            bad.append(json.dumps({"models": [{**model, field: value}]}).encode())
        for data in bad:
            self.response.read.return_value = data
            status, text = self.run_lookup("--public", "demo/wide")
            self.assertNotEqual(status, 0)
            self.assertNotIn("21:9 listed", text)
            self.assertNotIn("\x1b", text)


if __name__ == "__main__":
    unittest.main()
