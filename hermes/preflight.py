"""Rehearse a Hermes tool turn with a fake HTTP transport. No live mode."""
import contextlib
import io
import json
import logging
import os
from pathlib import Path
import shutil
import sys
import tempfile
from unittest.mock import patch

BASE = "https://api.darkapi.ai/v1"
MODEL = "deepseek/deepseek-v4.1-flash"
KEY = "synthetic-hermes-key"
SHOTS = ["Front label", "Side light", "Wide crop"]
PROMPT = "Make a pending checklist for three photos of an amber soap bottle."


def event(delta, finish=None):
    chunk = {
        "id": "chatcmpl-demo", "object": "chat.completion.chunk",
        "created": 1, "model": MODEL,
        "choices": [{"index": 0, "delta": delta, "finish_reason": finish}],
    }
    return "data: " + json.dumps(chunk) + "\n\n"


def stream(turn):
    yield event({"role": "assistant"})
    if turn == 1:
        todos = [{"id": str(i), "content": shot, "status": "pending"}
                 for i, shot in enumerate(SHOTS, 1)]
        args = json.dumps({"calls": [{"name": "todo_list", "arguments": {"todos": todos}}]})
        # Deliberately split a JSON string across two server-sent events.
        start = args.index("Front") + 2
        yield event({"tool_calls": [{"index": 0, "type": "function", "id": "call_demo",
                                    "function": {"name": "tool_call", "arguments": args[:start]}}]})
        yield event({"tool_calls": [{"index": 0, "function": {"arguments": args[start:]}}]})
        yield event({}, "tool_calls")
    else:
        yield event({"content": "Three "})
        yield event({"content": "shots planned."})
        yield event({}, "stop")
    yield "data: [DONE]\n\n"


def rehearse():
    import httpx

    requests = []
    deltas = []

    def fixture(transport, request):
        requests.append(request)
        turn = len(requests)
        if turn > 2:
            return httpx.Response(401, json={"error": {
                "message": "Test key rejected", "type": "authentication_error",
                "code": "invalid_api_key"}})
        return httpx.Response(200, headers={"Content-Type": "text/event-stream"},
                              content="".join(stream(turn)).encode())

    with patch.object(httpx.HTTPTransport, "handle_request", fixture):
        from hermes_cli.config import load_config
        from hermes_cli.runtime_provider import resolve_runtime_provider
        from run_agent import AIAgent

        model = load_config()["model"]["default"]
        route = resolve_runtime_provider()
        assert model == MODEL and route["base_url"] == BASE, "Wrong model or API base"
        assert route["api_mode"] == "chat_completions" and route["api_key"] == KEY
        print("PASS  Dedicated key, model ID and Chat Completions route")

        def run():
            agent = AIAgent(
                **{k: route[k] for k in ("provider", "base_url", "api_key", "api_mode")},
                model=model, enabled_toolsets=["todo"], max_iterations=3, max_tokens=320,
                quiet_mode=True, skip_context_files=True, skip_memory=True,
                skip_background_review=True, stream_delta_callback=deltas.append,
            )
            return agent.run_conversation(user_message=PROMPT)

        result = run()
        assert result["completed"] and not result["failed"] and len(requests) == 2
        assert "".join(filter(None, deltas)).strip() == result["final_response"] == "Three shots planned."
        body = json.loads(requests[1].content)
        assistant, reply = body["messages"][-2:]
        call, = assistant["tool_calls"]
        assert call["id"] == reply["tool_call_id"] == "call_demo"
        assert call["function"]["name"] == "tool_call" and reply["role"] == "tool"
        todo = json.loads(reply["content"])
        assert [x["content"] for x in todo["todos"]] == SHOTS and todo["summary"]["pending"] == 3
        print("PASS  Split tool arguments and matching tool ID on round two")
        for item in todo["todos"]:
            print("  [ ]", item["content"])

        # Keep Hermes' expected authentication warning out of the success output.
        with contextlib.redirect_stderr(io.StringIO()), contextlib.redirect_stdout(io.StringIO()):
            failure = run()
        assert failure["failed"] and "401" in failure["error"] and len(requests) == 3
        for request in requests:
            assert request.method == "POST" and str(request.url) == BASE + "/chat/completions"
            assert request.headers["authorization"] == "Bearer " + KEY
            body = json.loads(request.content)
            assert body["model"] == MODEL and body["stream"] is True and body["max_tokens"] == 320
        print("PASS  Simulated 401 stopped after one attempt")
        print("Three intercepted requests. No model or image generation.")


def offline(event_name, args):
    if event_name in {"socket.connect", "socket.getaddrinfo", "subprocess.Popen", "os.system"}:
        raise PermissionError("This rehearsal blocks networking and subprocesses")


if __name__ == "__main__":
    if len(sys.argv) != 2 or not sys.flags.isolated or sys.flags.optimize:
        raise SystemExit("Run python -IB preflight.py /path/to/clean/hermes-agent")
    source = Path(sys.argv[1]).resolve()
    if not (source / "run_agent.py").is_file() or (source / ".env").exists():
        raise SystemExit("Use a fresh Hermes source checkout without a .env file")
    config = Path(__file__).with_name("config.yaml").resolve()
    sys.path.insert(0, str(source))
    sys.addaudithook(offline)
    logging.disable(logging.CRITICAL)
    with tempfile.TemporaryDirectory() as temp, contextlib.chdir(temp):
        home = Path(temp) / ".hermes"
        home.mkdir()
        shutil.copyfile(config, home / "config.yaml")
        os.environ.clear()
        os.environ.update(HOME=temp, HERMES_HOME=str(home), DARKAPI_KEY=KEY)
        rehearse()
