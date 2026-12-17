"""Run the real LangChain client against a loopback server and generated keys."""
import json
import os
import sys
import threading
import unittest
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from uuid import uuid4

os.environ.clear()
os.environ["OPENAI_API_KEY"] = "unused-" + uuid4().hex


def local_only(event, args):
    if event == "socket.connect" and args[1][0] != "127.0.0.1":
        raise RuntimeError("Preflight blocked a nonlocal connection")


sys.addaudithook(local_only)
sys.path.insert(0, str(Path(__file__).resolve().parent))
import order
from openai import AuthenticationError


class Gateway(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def do_POST(self):
        raw = self.rfile.read(int(self.headers["Content-Length"]))
        correct_key = self.headers.get("Authorization") == "Bearer " + self.server.key
        clean = all(k.encode() not in raw for k in (self.server.key, os.environ["OPENAI_API_KEY"]))
        self.server.calls.append((self.path, correct_key, clean, json.loads(raw)))
        result = self.server.response
        self.send_response(401 if "error" in result else 200)
        self.send_header("Content-Type", "application/json")
        self.end_headers()
        self.wfile.write(json.dumps(result).encode())


def completion(*calls):
    return {"id": "chatcmpl-demo", "created": 1750000000, "object": "chat.completion",
            "model": "deepseek/deepseek-v4.1-flash", "choices": [{
                "index": 0, "finish_reason": "tool_calls" if calls else "stop",
                "message": {"role": "assistant", "content": None if calls else "unsure",
                            "tool_calls": [{"id": f"call_{i}", "type": "function",
                                "function": {"name": name, "arguments": json.dumps(args)}}
                                for i, (name, args) in enumerate(calls)]}}]}


class Check(unittest.TestCase):
    def setUp(self):
        self.gateway = HTTPServer(("127.0.0.1", 0), Gateway)
        self.addCleanup(self.gateway.server_close)
        self.gateway.calls = []
        self.gateway.key = os.environ["DARKAPI_KEY"] = "local-" + uuid4().hex
        self.gateway.response = completion(("OrderLine", {"sku": "AB-102", "units": 4}))
        self.assertEqual(order.BASE_URL, "https://api.darkapi.ai/v1")
        self.addCleanup(setattr, order, "BASE_URL", order.BASE_URL)
        order.BASE_URL = f"http://127.0.0.1:{self.gateway.server_port}/v1"
        threading.Thread(target=self.gateway.serve_forever, args=(0.02,), daemon=True).start()
        self.addCleanup(self.gateway.shutdown)

    def test_extracts_one_line_over_chat_completions(self):
        line = order.extract_order("Please send four of AB-102.")
        self.assertEqual(line.model_dump(), {"sku": "AB-102", "units": 4})
        (path, key, clean, body), = self.gateway.calls
        self.assertEqual((path, key, clean), ("/v1/chat/completions", True, True))
        self.assertEqual(body["model"], "deepseek/deepseek-v4.1-flash")
        self.assertEqual(body["tools"][0]["function"]["name"], "OrderLine")
        self.assertIn("four of AB-102", body["messages"][-1]["content"])
        self.assertEqual(body["max_completion_tokens"], 256)

    def test_rejects_missing_key_before_network(self):
        del os.environ["DARKAPI_KEY"]
        with self.assertRaises(ValueError):
            order.extract_order("Please send four of AB-102.")
        self.assertEqual(self.gateway.calls, [])

    def test_rejects_untrusted_output(self):
        valid = ("OrderLine", {"sku": "AB-102", "units": 4})
        for calls in [(), (valid, valid), (("Delete", valid[1]),),
                      (("OrderLine", {"sku": "AB-102", "units": 0}),),
                      (("OrderLine", {"sku": "AB-102", "units": "4"}),),
                      (("OrderLine", {"sku": "AB-102", "units": 4, "price": 0}),)]:
            self.gateway.response = completion(*calls)
            with self.subTest(calls=calls), self.assertRaises(ValueError):
                order.extract_order("Please send four of AB-102.")
        self.assertEqual(len(self.gateway.calls), 6)

    def test_401_stops_after_one_request(self):
        self.gateway.response = {"error": {"message": "Fixture rejection", "type": "authentication_error"}}
        with self.assertRaises(AuthenticationError):
            order.extract_order("Please send four of AB-102.")
        self.assertEqual(len(self.gateway.calls), 1)


if __name__ == "__main__":
    unittest.main(verbosity=2)
