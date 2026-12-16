"""Offline checks for the BYOK examples. No SDK, key or network needed."""
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
from unittest.mock import patch
import json
import os
import runpy
import sys
import types
import unittest

ROOT = Path(__file__).resolve().parents[1] / "byok"
SCRIPT = ROOT / "litellm_chat.py"
BASE = "https://api.darkapi.ai/v1"
MODEL = "deepseek/deepseek-v4.1-flash"


def invoke(args, reply, env=None):
    sdk = types.SimpleNamespace(completion=reply)
    with patch.dict(os.environ, env or {}, clear=True), patch.dict(
        sys.modules, {"litellm": sdk}
    ), patch.object(sys, "argv", [str(SCRIPT), *args]), redirect_stdout(StringIO()) as out:
        runpy.run_path(str(SCRIPT), run_name="__main__")
        return out.getvalue()


class ByokTest(unittest.TestCase):
    def test_preview_with_key_stays_offline(self):
        text = invoke([], None, {"DARKAPI_KEY": "fixture-only"})
        self.assertIn(BASE, text)
        self.assertIn("openai/" + MODEL, text)
        self.assertNotIn("fixture-only", text)

    def test_stream_flag_alone_never_sends(self):
        self.assertIn("--send", invoke(["--stream"], None))

    def test_no_key(self):
        with self.assertRaisesRegex(SystemExit, "DARKAPI_KEY"):
            invoke(["--send"], None)

    def test_explicit_chat(self):
        def answer(**kw):
            self.assertEqual(kw["model"], "openai/" + MODEL)
            self.assertEqual(kw["api_base"], BASE)
            self.assertEqual(kw["api_key"], "fixture-only")
            self.assertEqual(kw["num_retries"], 0)
            self.assertFalse(kw["stream"])
            ns = types.SimpleNamespace
            return ns(choices=[ns(message=ns(content="Pong"))])

        self.assertEqual(invoke(["--send"], answer, {"DARKAPI_KEY": "fixture-only"}), "Pong\n")

    def test_stream(self):
        ns = types.SimpleNamespace

        def stream(**kw):
            self.assertTrue(kw["stream"])
            for part in [None, "Po", "ng"]:
                yield ns(choices=[ns(delta=ns(content=part))])
            yield ns(choices=[])

        output = invoke(["--send", "--stream"], stream, {"DARKAPI_KEY": "fixture-only"})
        self.assertEqual(output, "Pong\n")

    def test_openclaw_provider_only(self):
        config = json.loads((ROOT / "openclaw.json").read_text())
        self.assertEqual(set(config), {"models"})
        self.assertEqual(config["models"]["mode"], "merge")
        provider = config["models"]["providers"]["darkapi"]
        self.assertEqual(provider["baseUrl"], BASE)
        self.assertEqual(provider["apiKey"], "${DARKAPI_KEY}")
        self.assertEqual(provider["api"], "openai-completions")
        self.assertEqual(provider["models"][0]["id"], MODEL)
