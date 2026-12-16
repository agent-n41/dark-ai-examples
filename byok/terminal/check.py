"""Run Pi or LLM against synthetic Chat Completions replies on loopback."""
import json
import os
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import shutil
import subprocess
import tempfile
import threading
import unittest

HERE = Path(__file__).resolve().parent
BASE = "https://api.darkapi.ai/v1"
MODEL = "deepseek/deepseek-v4.1-flash"
KEY = "local-fixture-only"
PROMPT = "Write a short changelog entry for a fix to CSV export."
REPLY = "Fixed CSV export."


class Gateway(BaseHTTPRequestHandler):
    def log_message(self, *_):
        pass

    def do_POST(self):
        body = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        self.server.calls.append((self.path, self.headers.get("Authorization"), body))
        reply = {"id": "chatcmpl-demo", "created": 1, "model": MODEL}
        self.send_response(200)
        if body.get("stream"):
            self.send_header("Content-Type", "text/event-stream")
            self.end_headers()
            for delta, reason in [({"role": "assistant", "content": "Fixed "}, None),
                                  ({"content": "CSV export."}, None), ({}, "stop")]:
                choice = {"index": 0, "delta": delta, "finish_reason": reason}
                chunk = dict(reply, object="chat.completion.chunk", choices=[choice])
                self.wfile.write(("data: " + json.dumps(chunk) + "\n\n").encode())
            self.wfile.write(b"data: [DONE]\n\n")
        else:
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            message = {"role": "assistant", "content": REPLY}
            choice = {"index": 0, "message": message, "finish_reason": "stop"}
            self.wfile.write(json.dumps(dict(reply, object="chat.completion", choices=[choice])).encode())


class LocalClient(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.env = {
            "PATH": os.environ["PATH"], "HOME": temp.name, "TMPDIR": temp.name,
            "LLM_USER_PATH": temp.name, "LLM_LOAD_PLUGINS": "", "PI_OFFLINE": "1",
            "PYTHONDONTWRITEBYTECODE": "1", "NO_COLOR": "1",
        }
        self.server = ThreadingHTTPServer(("127.0.0.1", 0), Gateway)
        self.server.calls = []
        self.addCleanup(self.server.server_close)
        thread = threading.Thread(target=self.server.serve_forever, args=(0.05,), daemon=True)
        thread.start()
        self.addCleanup(thread.join)
        self.addCleanup(self.server.shutdown)

    def cli(self, *args):
        self.assertIsNotNone(shutil.which(args[0]), f"Install {args[0]} first. See README.md.")
        return subprocess.run(args, cwd=self.root, env=self.env, stdin=subprocess.DEVNULL,
                              capture_output=True, text=True, timeout=30)

    def configure(self, filename):
        source = HERE / filename
        self.assertTrue(source.is_file(), f"Missing client configuration: {filename}")
        template = source.read_text(encoding="utf-8")
        self.assertEqual(template.count(BASE), 1)
        local = f"http://127.0.0.1:{self.server.server_port}/v1"
        (self.root / filename).write_text(template.replace(BASE, local), encoding="utf-8")

    def check_reply(self, result, streaming):
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout.strip(), REPLY)
        self.assertEqual(len(self.server.calls), 1)
        path, authorization, body = self.server.calls[0]
        self.assertEqual(path, "/v1/chat/completions")
        self.assertEqual(authorization, "Bearer " + KEY)
        self.assertEqual(body["model"], MODEL)
        self.assertEqual(body["max_tokens"], 128)
        self.assertIs(body.get("stream", False), streaming)
        self.assertFalse(body.get("tools"))
        self.assertEqual(body["messages"][-1]["role"], "user")
        self.assertIn(PROMPT, str(body["messages"][-1]["content"]))


class Pi(LocalClient):
    def test_stream(self):
        self.configure("models.json")
        self.env["DARKAPI_KEY"] = KEY
        flags = ["pi", "--agent-dir", str(self.root), "--offline", "--no-approve", "--no-extensions"]
        listing = self.cli(*flags, "--list-models", "darkapi")
        self.assertIn(MODEL, listing.stdout, listing.stderr)
        self.assertEqual(self.server.calls, [])
        result = self.cli(*flags, "--no-session", "--no-tools", "--no-skills", "--no-context-files",
                          "--provider", "darkapi", "--model", MODEL, "--print", PROMPT)
        self.check_reply(result, True)


class LLM(LocalClient):
    def prompt(self, *options):
        return self.cli("llm", "-m", "darkapi-flash", "--no-log", "-o", "max_tokens", "128",
                        *options, PROMPT)

    def setUp(self):
        super().setUp()
        self.configure("extra-openai-models.yaml")

    def test_stream(self):
        key = self.cli("llm", "keys", "set", "darkapi", "--value", KEY)
        self.assertEqual(key.returncode, 0, key.stderr)
        self.check_reply(self.prompt(), True)

    def test_plain_reply(self):
        (self.root / "keys.json").write_text(json.dumps({"darkapi": KEY}))
        self.check_reply(self.prompt("--no-stream"), False)

    def test_missing_key_stops_before_request(self):
        self.env["OPENAI_API_KEY"] = "other-fixture-key"
        result = self.prompt()
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("darkapi", result.stderr.lower())
        self.assertEqual(self.server.calls, [])


if __name__ == "__main__":
    unittest.main(verbosity=2)
