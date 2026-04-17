import os
import boto3
from strands import Agent
from strands.models import BedrockModel

try:
    from chatbot.tools import (
        list_products,
        get_product,
        get_cart,
        add_to_cart,
        update_cart_item,
        remove_cart_item,
        clear_cart,
        get_reviews,
        post_review,
    )
    TOOLS_LIST = [
        list_products,
        get_product,
        get_cart,
        add_to_cart,
        update_cart_item,
        remove_cart_item,
        clear_cart,
        get_reviews,
        post_review,
    ]
except ImportError:
    try:
        from tools import (
            list_products,
            get_product,
            get_cart,
            add_to_cart,
            update_cart_item,
            remove_cart_item,
            clear_cart,
            get_reviews,
            post_review,
        )
        TOOLS_LIST = [
            list_products,
            get_product,
            get_cart,
            add_to_cart,
            update_cart_item,
            remove_cart_item,
            clear_cart,
            get_reviews,
            post_review,
        ]
    except ImportError:
        TOOLS_LIST = []

SYSTEM_PROMPT = """You are ShopMart Assistant, a friendly and helpful shopping assistant for ShopMart.

You help users with:
- Searching for and browsing products
- Viewing product details and specifications
- Managing their shopping cart (adding, updating, removing items)
- Reading and submitting product reviews

If a user asks about something unrelated to shopping, politely decline and redirect them to shopping-related tasks.

Always use the available tools to retrieve live data before answering any questions about products, cart contents, or reviews. Never make up product names, prices, or availability — always fetch the latest information using your tools.

Be friendly, concise, and helpful in all your responses.
"""


def create_agent(history: list[dict]) -> Agent:
    """Create and return a configured Strands Agent with conversation history.

    The agent is re-created per request so that the full session history is
    passed to Nova Pro on every turn.

    Args:
        history: The conversation history list in Bedrock Converse API format,
                 e.g. [{"role": "user", "content": [{"text": "..."}]}, ...].

    Returns:
        A configured strands.Agent instance ready to process the next message.
    """
    region = os.environ.get("AWS_DEFAULT_REGION", "us-east-1")

    bearer_token = os.environ.get("AWS_BEARER_TOKEN_BEDROCK")
    if bearer_token:
        # AWS_BEARER_TOKEN_BEDROCK is picked up automatically by boto3/botocore
        # for Bedrock API key authentication — no explicit credential passing needed.
        bedrock_model = BedrockModel(
            model_id="amazon.nova-pro-v1:0",
            region_name=region,
        )
    else:
        session = boto3.Session(
            aws_access_key_id=os.environ.get("AWS_ACCESS_KEY_ID"),
            aws_secret_access_key=os.environ.get("AWS_SECRET_ACCESS_KEY"),
            aws_session_token=os.environ.get("AWS_SESSION_TOKEN"),
            region_name=region,
        )
        bedrock_model = BedrockModel(
            model_id="amazon.nova-pro-v1:0",
            boto_session=session,
        )

    return Agent(
        model=bedrock_model,
        tools=TOOLS_LIST,
        system_prompt=SYSTEM_PROMPT,
        messages=history,
    )
