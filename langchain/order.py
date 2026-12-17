"""Parse one purchase request into a proposed line. Importing this module sends nothing."""
import os

from langchain_openai import ChatOpenAI
from pydantic import BaseModel, ConfigDict, Field

BASE_URL = "https://api.darkapi.ai/v1"


class OrderLine(BaseModel):
    """Propose one product and its requested quantity for human review."""

    model_config = ConfigDict(strict=True, extra="forbid")
    sku: str = Field(pattern=r"^[A-Z]{2}-[0-9]{3}$")
    units: int = Field(ge=1, le=100)


def extract_order(text: str) -> OrderLine:
    """Make one potentially billable chat request. Never execute an order."""
    key = os.environ.get("DARKAPI_KEY", "").strip()
    if not key:
        raise ValueError("Set a dedicated DARKAPI_KEY before calling extract_order.")

    client = ChatOpenAI(
        api_key=key,
        base_url=BASE_URL,
        model="deepseek/deepseek-v4.1-flash",
        use_responses_api=False,
        max_completion_tokens=256,
        max_retries=0,
        timeout=30,
    )
    reply = client.bind_tools([OrderLine]).invoke([
        ("system", "Use OrderLine once if a single SKU and quantity are explicit. Never guess."),
        ("human", text),
    ])
    if reply.invalid_tool_calls or len(reply.tool_calls) != 1 or reply.tool_calls[0]["name"] != "OrderLine":
        raise ValueError("Expected one OrderLine proposal. Review the request manually.")
    return OrderLine.model_validate(reply.tool_calls[0]["args"])
