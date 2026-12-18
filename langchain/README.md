# Extract an order line with LangChain and DarkAPI

Turn “Please send four of AB-102” into a proposed SKU and quantity. The [Python example](order.py) asks for one tool call, validates its arguments locally and returns a typed object for review. It never places an order.

## Try it without a key

Use a fresh virtual environment. Tested with Python 3.14 and `langchain-openai` 1.8.10. Installation downloads packages.

```sh
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
python -I preflight.py
```

[Four tests](preflight.py) run LangChain against a loopback gateway with generated credentials. They check the Chat Completions path, model ID, token limit, argument validation, 401 handling and refusal to borrow an unrelated OpenAI key. They test integration behavior. Model accuracy and account access remain untested.

## Use it in your app

**Calling the function sends text to DarkAPI and can spend credit.** Review [model pricing](https://darkapi.ai/models?utm_source=github&utm_medium=guide&utm_campaign=client_setup_2612&utm_content=langchain_models) first. Use a dedicated spend-limited key in `DARKAPI_KEY` through your application’s secret manager. Check your environment for tracing or proxy settings before handling private data.

```python
from order import extract_order

proposal = extract_order("Please send four of AB-102.")
print(proposal.model_dump())
```

- The [ChatOpenAI adapter](https://docs.langchain.com/oss/python/integrations/chat/openai) uses `https://api.darkapi.ai/v1` with `use_responses_api=False`. The client appends `/chat/completions`. Keep the model ID `deepseek/deepseek-v4.1-flash` intact.
- The example disables SDK retries and requests at most 256 completion tokens. A 401 calls for checking the dedicated key. A 404 calls for checking the base URL and model access.
- The local schema accepts a two-letter, three-digit SKU such as `AB-102` and an integer quantity of 1 through 100. Missing, multiple or malformed proposals raise `ValueError`. Handle that case manually. A valid shape can still contain an incorrect quantity, so verify it against the original text before acting.
