"""Run a real LiteLLM Proxy against a loopback-only fake DarkAPI. No account needed."""
import http.client
import json
import os
import secrets
import socket
import subprocess
import sys
import tempfile
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from importlib.metadata import version
from pathlib import Path

HOST = "127.0.0.1"
MODEL = "deepseek/deepseek-v4.1-flash"
CLIENT = "sk-local-client-" + secrets.token_hex(16)
UPSTREAM = "sk-local-upstream-" + secrets.token_hex(16)

# The fresh child has no inherited provider keys. Limit Python socket connections
# to the fake API even if a future adapter picks a different default provider.
START = """
import sys
port = int(sys.argv.pop(1))
def guard(event, args):
    if event == 'socket.getaddrinfo' and args[0] != '127.0.0.1':
        raise PermissionError('Network lookup blocked')
    if event == 'socket.connect' and args[1] != ('127.0.0.1', port):
        raise PermissionError('Non-fixture connection blocked')
sys.addaudithook(guard)
from litellm_cli.main import proxy_server
proxy_server()
"""


def check(value, problem):
    if not value:
        raise RuntimeError(problem)


class FakeDarkAPI(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def do_POST(self):
        raw = self.rfile.read(int(self.headers["Content-Length"])).decode()
        request = json.loads(raw)
        self.server.calls.append((
            self.path == "/v1/chat/completions",
            request.get("model") == MODEL,
            self.headers.get("Authorization") == "Bearer " + UPSTREAM,
            CLIENT not in str(self.headers) + raw and UPSTREAM not in raw,
            bool(request.get("stream")),
        ))
        status = self.server.status
        streaming = status == 200 and request.get("stream")
        common = dict(id="chatcmpl-fixture", model=MODEL, created=1750000000)
        if status != 200:
            code = "invalid_api_key" if status == 401 else "rate_limit_exceeded"
            body = json.dumps({"error": {"message": "Fixture rejection", "type": code, "code": code}})
        elif streaming:
            body = ""
            for word in ("local", " reply", ""):
                part = dict(common, object="chat.completion.chunk", choices=[{
                    "index": 0, "delta": {"content": word}, "finish_reason": None if word else "stop",
                }])
                body += "data: " + json.dumps(part) + "\n\n"
            body += "data: [DONE]\n\n"
        else:
            body = json.dumps(dict(common, object="chat.completion", choices=[{
                "index": 0, "message": {"role": "assistant", "content": "local reply"}, "finish_reason": "stop",
            }], usage={"prompt_tokens": 2, "completion_tokens": 2, "total_tokens": 4}))
        self.send_response(status)
        self.send_header("Content-Type", "text/event-stream" if streaming else "application/json")
        self.send_header("Content-Length", str(len(body.encode())))
        self.end_headers()
        self.wfile.write(body.encode())


def request(port, path, payload=None, key=CLIENT):
    conn = http.client.HTTPConnection(HOST, port, timeout=12)
    try:
        conn.request("GET" if payload is None else "POST", path,
                     None if payload is None else json.dumps(payload),
                     {"Authorization": "Bearer " + key, "Content-Type": "application/json"})
        reply = conn.getresponse()
        text = reply.read().decode()
        exposed = text + str(reply.headers)
        check(CLIENT not in exposed and UPSTREAM not in exposed, "Credential reflected in proxy response")
        return reply.status, text
    finally:
        conn.close()


def exercise(proxy, port, fake):
    for _ in range(250):
        check(proxy.poll() is None, "LiteLLM exited during startup")
        try:
            status, text = request(port, "/v1/models")
            if status == 200:
                break
        except ConnectionError:
            pass
        time.sleep(0.1)
    else:
        raise RuntimeError("Proxy did not become ready")
    check(any(m["id"] == "darkapi-chat" for m in json.loads(text)["data"]), "Alias missing")
    check(request(port, "/v1/models", key=UPSTREAM)[0] in (401, 403), "Proxy accepted the wrong key")
    check(not fake.calls, "Model discovery triggered inference")
    print("PASS model discovery, proxy key isolation, no inference on discovery")

    data = {"model": "darkapi-chat", "messages": [{"role": "user", "content": "local fixture"}]}
    for expected, stream in ((200, False), (200, True), (401, False), (429, False)):
        fake.status = expected
        fake.calls.clear()
        status, text = request(port, "/v1/chat/completions", dict(data, stream=stream))
        check(status == expected, f"Expected HTTP {expected}, got {status}")
        check(len(fake.calls) == 1, f"Expected one upstream request for {expected}, got {len(fake.calls)}")
        for ok, label in zip(fake.calls[0][:4], ("path", "model ID", "upstream key", "key isolation")):
            check(ok, "Wrong " + label)
        check(fake.calls[0][4] == stream, "Stream flag mismatch")
        if stream:
            lines = [line[5:].strip() for line in text.splitlines() if line.startswith("data:")]
            check(lines.pop() == "[DONE]", "Missing SSE terminator")
            parts = [c["delta"].get("content") or "" for line in lines for c in json.loads(line)["choices"]]
            check("".join(parts) == "local reply", "Stream content mismatch")
        elif status == 200:
            check(json.loads(text)["choices"][0]["message"]["content"] == "local reply", "Reply mismatch")
        else:
            check("error" in json.loads(text), "Missing error object")
        print(f"PASS HTTP {status}, stream={stream}, /v1/chat/completions, {MODEL}, one upstream request")


def main():
    print("LiteLLM", version("litellm"))
    source = Path(__file__).with_name("config.yaml").read_text()
    origin = "https://api.darkapi.ai/v1"
    check(source.count(origin) == 1, "Expected the exact DarkAPI /v1 base URL")
    with ThreadingHTTPServer((HOST, 0), FakeDarkAPI) as fake, tempfile.TemporaryDirectory() as work:
        fake.calls = []
        fake.status = 200
        threading.Thread(target=fake.serve_forever, daemon=True).start()
        with socket.socket() as sock:
            sock.bind((HOST, 0))
            port = sock.getsockname()[1]
        local = source.replace(origin, f"http://{HOST}:{fake.server_port}/v1")
        # Only the test can skip cooldown. Otherwise a 401 can produce a
        # proxy-local 429 before the next fault reaches the fake backend.
        local = local.replace("router_settings:\n", "router_settings:\n  disable_cooldowns: true\n")
        Path(work, "config.yaml").write_text(local)
        env = dict(PATH=os.defpath, HOME=work, TMPDIR=work, LITELLM_MASTER_KEY=CLIENT,
                   DARKAPI_KEY=UPSTREAM, LITELLM_LOCAL_MODEL_COST_MAP="True",
                   LITELLM_OFFLINE_MODE="true", LITELLM_TELEMETRY_DISABLED="true",
                   PYTHON_DOTENV_DISABLED="1", DO_NOT_TRACK="1")
        command = [sys.executable, "-IB", "-c", START, str(fake.server_port), "--config", "config.yaml",
                   "--host", HOST, "--port", str(port), "--num_workers", "1"]
        with tempfile.TemporaryFile() as logs:
            proxy = subprocess.Popen(command, cwd=work, env=env, stdout=logs, stderr=logs)
            try:
                exercise(proxy, port, fake)
            finally:
                proxy.terminate()
                try:
                    proxy.wait(timeout=5)
                except subprocess.TimeoutExpired:
                    proxy.kill()
                    proxy.wait()
                fake.shutdown()


if __name__ == "__main__":
    main()
