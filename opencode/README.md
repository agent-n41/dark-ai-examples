# Test a chat stream in OpenCode without a key

A chat client can send the right model ID and still fail to read a stream. This local test checks the request, joins a reply split across two text chunks, then checks that the client recognises an HTTP 401.

## Run it

From a local copy of this folder on macOS or Linux, use Python 3 and npm. npm downloads the pinned OpenCode version if needed.

```sh
npm exec --yes --package=opencode-ai@1.19.6 -- python3 first_reply.py
```

With OpenCode 1.19.6 already on your path, run `python3 first_reply.py` directly. The script starts a temporary server on `127.0.0.1`, uses a synthetic key and an isolated client configuration, and closes the server after each case. Both responses are simulated. No model or DarkAPI account is involved.

```text
PASS  HTTP 200  assert normalize_name(" Ada ") == "ada"
PASS  HTTP 401  Rejected test key
```

## What did the test prove?

The fixture checks the request path, model ID, authorization header, stream flag, token cap and prompt. The second case intentionally rejects the same test key. A passing result means the client handled both cases on this machine. It says nothing about your hosted account, model quality or latency.

To check the hosted gateway next, [run the three GET requests](../README.md#check-an-api-connection). Read the [token cost guide](https://darkapi.ai/guides/token-cost.html?utm_source=github&utm_medium=examples&utm_campaign=opencode_cost) before sending a paid prompt.
