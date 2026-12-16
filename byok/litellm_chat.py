"""Preview the DarkAPI endpoint locally. Only --send makes a billable request."""
import argparse
import os

BASE = "https://api.darkapi.ai/v1"
MODEL = "openai/deepseek/deepseek-v4.1-flash"


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--send", action="store_true", help="send one short, paid chat request")
    parser.add_argument("--stream", action="store_true", help="read the reply as a stream")
    args = parser.parse_args()
    if not args.send:
        print("Offline preview. No request sent.")
        print(BASE, MODEL, sep="\n")
        print("Add --send only when ready to pay for a request.")
        return
    key = os.environ.get("DARKAPI_KEY", "").strip()
    if not key:
        raise SystemExit("Set DARKAPI_KEY in this process before using --send.")

    os.environ["LITELLM_LOCAL_MODEL_COST_MAP"] = "True"
    import litellm

    litellm.suppress_debug_info = True
    litellm.telemetry = False
    result = litellm.completion(
        model=MODEL,
        api_base=BASE,
        api_key=key,
        messages=[{"role": "user", "content": "Reply with one word. Hello."}],
        stream=args.stream,
        max_tokens=48,
        num_retries=0,
        timeout=30,
    )
    if args.stream:
        for chunk in result:
            if chunk.choices:
                print(chunk.choices[0].delta.content or "", end="", flush=True)
        print()
    else:
        print(result.choices[0].message.content or "")


if __name__ == "__main__":
    main()
