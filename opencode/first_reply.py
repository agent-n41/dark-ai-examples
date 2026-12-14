"""Read a simulated chat stream from localhost and check the response to a rejected request."""
import json
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

HERE = Path(__file__).resolve().parent
VERSION = "1.19.6"
PROMPT = (
    "Write one Python assert that checks normalize_name strips whitespace and handles mixed case. "
    "Function: def normalize_name(value): return value.strip().casefold(). Return just the assert."
)
ANSWER = 'assert normalize_name(" Ada ") == "ada"'
MOCK_KEY = "local-fixture-key"


def fixture(model, requests, reject):
    class Gateway(BaseHTTPRequestHandler):
        def do_POST(self):
            body = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
            valid = (
                self.path == "/v1/chat/completions"
                and self.headers.get("Authorization") == "Bearer " + MOCK_KEY
                and body.get("model") == model
                and body.get("stream") is True
                and body.get("max_tokens") == 128
                and any(msg.get("role") == "user" and PROMPT in str(msg.get("content"))
                        for msg in body.get("messages", []))
            )
            requests.append(valid)
            if not valid:
                self.send_error(400, "Unexpected model, route, auth, stream, token limit or prompt")
                return
            if reject:
                self.send_response(401)
                self.send_header("Content-Type", "application/json")
                self.end_headers()
                self.wfile.write(b'{"error":{"message":"Local demo rejected the example key","type":"invalid_request_error","code":"invalid_api_key"}}')
                return
            self.send_response(200)
            self.send_header("Content-Type", "text/event-stream")
            self.end_headers()
            for delta, reason in [({"role": "assistant", "content": ANSWER[:7]}, None), ({"content": ANSWER[7:]}, None), ({}, "stop")]:
                chunk = {"id": "local-check", "object": "chat.completion.chunk", "created": 1,
                         "model": model, "choices": [{"index": 0, "delta": delta, "finish_reason": reason}]}
                self.wfile.write(("data: " + json.dumps(chunk) + "\n\n").encode())
            self.wfile.write(b"data: [DONE]\n\n")

        def log_message(self, *_):
            pass

    return ThreadingHTTPServer(("127.0.0.1", 0), Gateway)


def run(binary, model, port):
    config = json.loads((HERE / "fixture-config.json").read_text())
    config["provider"]["darkapi"]["options"]["baseURL"] = f"http://127.0.0.1:{port}/v1"
    with tempfile.TemporaryDirectory(prefix="darkapi-first-reply-") as directory:
        root = Path(directory)
        work = root / "work"
        work.mkdir()
        (work / "opencode.json").write_text(json.dumps(config))
        env = {
            "PATH": os.environ["PATH"], "HOME": str(root), "TMPDIR": str(root),
            "XDG_DATA_HOME": str(root / "data"), "XDG_CACHE_HOME": str(root / "cache"),
            "XDG_CONFIG_HOME": str(root / "config"), "XDG_STATE_HOME": str(root / "state"),
            "OPENCODE_DISABLE_MODELS_FETCH": "true", "OPENCODE_DISABLE_AUTOUPDATE": "true",
            "DARKAPI_MODEL": model, "DARKAPI_KEY": MOCK_KEY,
        }
        version = subprocess.run([binary, "--version"], env=env, cwd=work, capture_output=True,
                                 text=True, timeout=20, check=True).stdout.strip()
        if version != VERSION:
            raise SystemExit(f"This starter uses OpenCode {VERSION}; found {version}. See README.md.")
        result = subprocess.run([binary, "run", "--pure", "--title", "DarkAPI first reply",
                                 "--format", "json", PROMPT], env=env, cwd=work,
                                capture_output=True, text=True, timeout=90)
        events = [json.loads(line) for line in result.stdout.splitlines() if line.strip().startswith("{")]
        if result.returncode or any(event.get("type") == "error" for event in events):
            statuses = [event.get("error", {}).get("data", {}).get("statusCode")
                        for event in events if event.get("type") == "error"]
            status = next((str(value) for value in statuses if isinstance(value, int)), "unknown")
            if status == "401":
                return 401, ""
            raise SystemExit(f"Unexpected OpenCode error (HTTP {status}).")
        answer = "".join(event["part"]["text"] for event in events if event.get("type") == "text")
        return 200, answer.strip()


def main():
    binary = shutil.which("opencode")
    if not binary:
        raise SystemExit("Install OpenCode or use the pinned npm exec command in README.md.")
    model = "local/fixture-chat"
    for reject, expected in [(False, (200, ANSWER)), (True, (401, ""))]:
        calls = []
        with fixture(model, calls, reject) as server:
            worker = threading.Thread(target=server.serve_forever, daemon=True)
            worker.start()
            try:
                result = run(binary, model, server.server_port)
            finally:
                server.shutdown()
                worker.join()
        if calls != [True] or result != expected:
            raise SystemExit(f"Check failed for expected HTTP {expected[0]}.")
        print(f"PASS  HTTP {result[0]}  {result[1] or 'Rejected test key'}")


if __name__ == "__main__":
    try:
        main()
    except subprocess.TimeoutExpired:
        raise SystemExit("OpenCode timed out while running the local test.")
