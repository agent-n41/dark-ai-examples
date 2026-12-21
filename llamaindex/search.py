"""Find a DarkGen guide with LlamaIndex. Runs against in-memory fixtures by default."""

import argparse
import json
import math
import os

import httpx2
from llama_index.core import VectorStoreIndex
from llama_index.core.schema import QueryBundle, TextNode
from llama_index.embeddings.openai_like import OpenAILikeEmbedding
from openai import APIError, APIStatusError

BASE = "https://api.darkapi.ai/v1"
MODEL = "openai/text-embedding-3-small"
FIXTURE_KEY = "local-fixture-only"
GUIDES = {
    "lighting": ("Plan lighting and framing for a product photo.", "packshot-brief.html"),
    "crop": ("Check the square crop of two Nano Banana vase photos.", "nano-banana-2-vs-pro"),
    "retakes": ("Budget for a 30-second video ad with extra takes.", "video-cost"),
}
QUESTIONS = {
    "crop": "Will the vase still fit if my shop crops the photo to a square?",
    "retakes": "What will a 30-second ad cost if I shoot every scene twice?",
    "lighting": "How do I light a glass bottle and leave room for a headline?",
}


def fixture(request):
    """These tiny vectors make the expected nearest neighbour deterministic."""
    vectors = {
        GUIDES["lighting"][0]: [1.0, 0.0, 0.0],
        GUIDES["crop"][0]: [0.0, 1.0, 0.0],
        GUIDES["retakes"][0]: [0.0, 0.0, 1.0],
        QUESTIONS["crop"]: [0.2, 0.9, 0.0],
        QUESTIONS["retakes"]: [0.0, 0.1, 0.9],
        QUESTIONS["lighting"]: [0.8, 0.3, 0.1],
    }
    texts = json.loads(request.content)["input"]
    rows = [
        {"object": "embedding", "index": i, "embedding": vectors[t]} for i, t in enumerate(texts)
    ]
    return httpx2.Response(
        200,
        json={
            "object": "list",
            "model": MODEL,
            "data": rows,
            "usage": {"prompt_tokens": 0, "total_tokens": 0},
        },
    )


def search(topic, *, live=False):
    key = os.getenv("DARKAPI_KEY", "").strip() if live else FIXTURE_KEY
    if live and (not key or key == FIXTURE_KEY):
        raise SystemExit("Set DARKAPI_KEY privately before using --live.")
    question = QUESTIONS[topic]
    texts = [guide[0] for guide in GUIDES.values()] + [question]
    sent = False

    def check_request(request):
        nonlocal sent
        expected = {"input": texts, "model": MODEL, "encoding_format": "float"}
        if (
            sent
            or request.method != "POST"
            or str(request.url) != BASE + "/embeddings"
            or request.headers.get("Authorization") != "Bearer " + key
            or json.loads(request.content) != expected
        ):
            raise ValueError("Unexpected embeddings request")
        sent = True

    # The adapter returns vectors in response order. Reject a reordered batch.
    def check_order(response):
        if response.status_code == 200:
            response.read()
            rows = response.json()["data"]
            if [r["index"] for r in rows] != list(range(len(texts))):
                raise ValueError("Unexpected embedding indices")

    transport = None if live else httpx2.MockTransport(fixture)
    with httpx2.Client(
        transport=transport,
        trust_env=False,
        follow_redirects=False,
        event_hooks={"request": [check_request], "response": [check_order]},
    ) as client:
        embed = OpenAILikeEmbedding(
            api_base=BASE,
            model_name=MODEL,
            api_key=key,
            http_client=client,
            additional_kwargs={"encoding_format": "float"},
            embed_batch_size=len(texts),
            max_retries=0,
            timeout=20.0,
        )
        # Batch the question with the guides so retrieval needs no second API call.
        vectors = embed.get_text_embedding_batch(texts)
        if (
            not sent
            or len(vectors) != len(texts)
            or len({len(v) for v in vectors}) != 1
            or not all(0 < math.hypot(*v) < math.inf for v in vectors)
        ):
            raise ValueError("Invalid embedding batch")
        nodes = [
            TextNode(id_=name, text=guide[0], embedding=vector)
            for (name, guide), vector in zip(GUIDES.items(), vectors[:-1], strict=True)
        ]
        index = VectorStoreIndex(nodes, embed_model=embed)
        query = QueryBundle(query_str=question, embedding=vectors[-1])
        hit = index.as_retriever(similarity_top_k=1).retrieve(query)[0]
        return hit.node.node_id


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("topic", choices=QUESTIONS, nargs="?", default="retakes")
    parser.add_argument("--live", action="store_true", help="Spend credit on one embedding batch")
    args = parser.parse_args()
    # Ignore ambient OpenAI account settings in this command's process.
    for name in list(os.environ):
        if name.startswith("OPENAI_"):
            del os.environ[name]
    try:
        match = search(args.topic, live=args.live)
    except APIStatusError as exc:
        raise SystemExit(
            f"HTTP {exc.status_code}. Check key permissions and usage before retrying."
        ) from None
    except (APIError, ValueError, TypeError, IndexError, KeyError) as exc:
        raise SystemExit(
            f"Search stopped ({type(exc).__name__}). Check usage before retrying."
        ) from None
    if not args.live and match != args.topic:
        raise SystemExit("Unexpected offline match.")
    description, path = GUIDES[match]
    mode = "Live" if args.live else "Offline · simulated vectors"
    print(f"{mode}\n{QUESTIONS[args.topic]}\n{description}")
    print(
        f"https://darkgen.ai/guides/{path}?utm_source=github&utm_medium=examples"
        f"&utm_campaign=llamaindex_search&utm_content={match}"
    )


if __name__ == "__main__":
    main()
