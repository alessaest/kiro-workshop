"""
Property-based tests for the Shopping Assistant Chatbot.
Feature: shopping-assistant-chatbot

Uses Hypothesis for property-based testing.
"""
import json
from unittest.mock import MagicMock, patch, call

import pytest
import requests as requests_lib
from hypothesis import given, settings, HealthCheck
from hypothesis import strategies as st

import chatbot.sessions as sessions_module
from chatbot.server import app
from chatbot.tools import (
    add_to_cart,
    clear_cart,
    get_cart,
    get_product,
    get_reviews,
    list_products,
    post_review,
    remove_cart_item,
    update_cart_item,
)


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _mock_success_response(status_code=200, json_data=None):
    """Return a mock requests.Response that succeeds."""
    mock = MagicMock()
    mock.status_code = status_code
    mock.json.return_value = json_data if json_data is not None else {}
    mock.raise_for_status.return_value = None
    return mock


def _make_mock_agent(reply="fake reply"):
    """Return a mock agent callable whose str() is a non-empty string."""
    mock_result = MagicMock()
    mock_result.__str__ = lambda self: reply
    mock_agent = MagicMock(return_value=mock_result)
    return mock_agent


# ---------------------------------------------------------------------------
# Property 1: Tool Error Resilience
# Validates: Requirements 5.4, 6.7, 7.4
# ---------------------------------------------------------------------------

# Wrap each tool in a zero-arg lambda so sampled_from can pick one uniformly.
_TOOL_CALLABLES = [
    lambda: list_products(),
    lambda: get_product(1),
    lambda: get_cart(),
    lambda: add_to_cart(1, 1),
    lambda: update_cart_item(1, 1),
    lambda: remove_cart_item(1),
    lambda: clear_cart(),
    lambda: get_reviews(1),
    lambda: post_review(1, "a", 1),
]


@settings(max_examples=100)
@given(tool_fn=st.sampled_from(_TOOL_CALLABLES))
def test_property1_tool_error_resilience(tool_fn):
    """
    Property 1: Tool Error Resilience
    For any ShopMart tool, when the backend is unreachable (ConnectionError),
    the tool SHALL return a non-empty string and SHALL NOT raise an exception.
    Validates: Requirements 5.4, 6.7, 7.4
    """
    with patch("chatbot.tools.requests.get", side_effect=requests_lib.exceptions.ConnectionError), \
         patch("chatbot.tools.requests.post", side_effect=requests_lib.exceptions.ConnectionError), \
         patch("chatbot.tools.requests.put", side_effect=requests_lib.exceptions.ConnectionError), \
         patch("chatbot.tools.requests.delete", side_effect=requests_lib.exceptions.ConnectionError):
        result = tool_fn()

    assert isinstance(result, str), f"Expected str, got {type(result)}"
    assert len(result) > 0, "Expected non-empty error string"


# ---------------------------------------------------------------------------
# Property 2: ID Parameter Propagation
# Validates: Requirements 5.2, 6.2, 6.3, 6.4, 7.1, 7.2
# ---------------------------------------------------------------------------

@settings(max_examples=100)
@given(product_id=st.integers(min_value=1, max_value=10000))
def test_property2_get_product_id_propagation(product_id):
    """
    Property 2: ID Parameter Propagation — get_product
    The product_id SHALL appear in the URL sent to the backend.
    Validates: Requirements 5.2
    """
    mock_resp = MagicMock()
    mock_resp.status_code = 200
    mock_resp.json.return_value = {"id": product_id}
    mock_resp.raise_for_status.return_value = None

    with patch("chatbot.tools.requests.get", return_value=mock_resp) as mock_get:
        get_product(product_id)

    call_url = mock_get.call_args[0][0]
    assert str(product_id) in call_url, f"Expected {product_id} in URL '{call_url}'"


@settings(max_examples=100)
@given(product_id=st.integers(min_value=1, max_value=10000))
def test_property2_get_reviews_id_propagation(product_id):
    """
    Property 2: ID Parameter Propagation — get_reviews
    The product_id SHALL appear in the URL sent to the backend.
    Validates: Requirements 7.1
    """
    mock_resp = _mock_success_response(200, [])

    with patch("chatbot.tools.requests.get", return_value=mock_resp) as mock_get:
        get_reviews(product_id)

    call_url = mock_get.call_args[0][0]
    assert str(product_id) in call_url, f"Expected {product_id} in URL '{call_url}'"


@settings(max_examples=100)
@given(product_id=st.integers(min_value=1, max_value=10000))
def test_property2_add_to_cart_id_propagation(product_id):
    """
    Property 2: ID Parameter Propagation — add_to_cart
    The product_id SHALL appear in the request body sent to the backend.
    Validates: Requirements 6.2
    """
    mock_resp = _mock_success_response(201)

    with patch("chatbot.tools.requests.post", return_value=mock_resp) as mock_post:
        add_to_cart(product_id, 1)

    call_kwargs = mock_post.call_args[1]
    body = call_kwargs.get("json", {})
    assert body.get("product_id") == product_id, (
        f"Expected product_id={product_id} in body, got {body}"
    )


@settings(max_examples=100)
@given(cart_item_id=st.integers(min_value=1, max_value=10000))
def test_property2_update_cart_item_id_propagation(cart_item_id):
    """
    Property 2: ID Parameter Propagation — update_cart_item
    The cart_item_id SHALL appear in the URL sent to the backend.
    Validates: Requirements 6.3
    """
    mock_resp = _mock_success_response(200)

    with patch("chatbot.tools.requests.put", return_value=mock_resp) as mock_put:
        update_cart_item(cart_item_id, 1)

    call_url = mock_put.call_args[0][0]
    assert str(cart_item_id) in call_url, f"Expected {cart_item_id} in URL '{call_url}'"


@settings(max_examples=100)
@given(cart_item_id=st.integers(min_value=1, max_value=10000))
def test_property2_remove_cart_item_id_propagation(cart_item_id):
    """
    Property 2: ID Parameter Propagation — remove_cart_item
    The cart_item_id SHALL appear in the URL sent to the backend.
    Validates: Requirements 6.4
    """
    mock_resp = _mock_success_response(200)

    with patch("chatbot.tools.requests.delete", return_value=mock_resp) as mock_delete:
        remove_cart_item(cart_item_id)

    call_url = mock_delete.call_args[0][0]
    assert str(cart_item_id) in call_url, f"Expected {cart_item_id} in URL '{call_url}'"


@settings(max_examples=100)
@given(product_id=st.integers(min_value=1, max_value=10000))
def test_property2_post_review_id_propagation(product_id):
    """
    Property 2: ID Parameter Propagation — post_review
    The product_id SHALL appear in the URL sent to the backend.
    Validates: Requirements 7.2
    """
    mock_resp = _mock_success_response(201, {"id": 1})

    with patch("chatbot.tools.requests.post", return_value=mock_resp) as mock_post:
        post_review(product_id, "tester", 5)

    call_url = mock_post.call_args[0][0]
    assert str(product_id) in call_url, f"Expected {product_id} in URL '{call_url}'"


# ---------------------------------------------------------------------------
# Property 3: Cart Mutation Confirmation
# Validates: Requirements 6.6
# ---------------------------------------------------------------------------

@settings(max_examples=100)
@given(product_id=st.integers(min_value=1), quantity=st.integers(min_value=1))
def test_property3_add_to_cart_returns_nonempty_string(product_id, quantity):
    """
    Property 3: Cart Mutation Confirmation — add_to_cart
    On success, add_to_cart SHALL return a non-empty confirmation string.
    Validates: Requirements 6.6
    """
    with patch("chatbot.tools.requests.post", return_value=_mock_success_response(201)):
        result = add_to_cart(product_id, quantity)

    assert isinstance(result, str) and len(result) > 0


@settings(max_examples=100)
@given(cart_item_id=st.integers(min_value=1), quantity=st.integers(min_value=1))
def test_property3_update_cart_item_returns_nonempty_string(cart_item_id, quantity):
    """
    Property 3: Cart Mutation Confirmation — update_cart_item
    On success, update_cart_item SHALL return a non-empty confirmation string.
    Validates: Requirements 6.6
    """
    with patch("chatbot.tools.requests.put", return_value=_mock_success_response(200)):
        result = update_cart_item(cart_item_id, quantity)

    assert isinstance(result, str) and len(result) > 0


@settings(max_examples=100)
@given(cart_item_id=st.integers(min_value=1), _unused=st.integers(min_value=1))
def test_property3_remove_cart_item_returns_nonempty_string(cart_item_id, _unused):
    """
    Property 3: Cart Mutation Confirmation — remove_cart_item
    On success, remove_cart_item SHALL return a non-empty confirmation string.
    Validates: Requirements 6.6
    """
    with patch("chatbot.tools.requests.delete", return_value=_mock_success_response(200)):
        result = remove_cart_item(cart_item_id)

    assert isinstance(result, str) and len(result) > 0


@settings(max_examples=100)
@given(_a=st.integers(min_value=1), _b=st.integers(min_value=1))
def test_property3_clear_cart_returns_nonempty_string(_a, _b):
    """
    Property 3: Cart Mutation Confirmation — clear_cart
    On success, clear_cart SHALL return a non-empty confirmation string.
    Validates: Requirements 6.6
    """
    with patch("chatbot.tools.requests.delete", return_value=_mock_success_response(200)):
        result = clear_cart()

    assert isinstance(result, str) and len(result) > 0


# ---------------------------------------------------------------------------
# Property 4: Empty/Whitespace Message Rejection
# Validates: Requirements 8.4
# ---------------------------------------------------------------------------

@settings(max_examples=100, suppress_health_check=[HealthCheck.function_scoped_fixture])
@given(message=st.text(
    alphabet=st.characters(whitelist_categories=("Zs",)),
    min_size=0,
    max_size=50,
))
def test_property4_whitespace_message_rejected(message):
    """
    Property 4: Empty and Whitespace Message Rejection
    Any POST /chat with a whitespace-only or empty message SHALL return HTTP 400
    with a JSON body containing an 'error' key.
    Validates: Requirements 8.4
    """
    app.config["TESTING"] = True
    with app.test_client() as client:
        resp = client.post(
            "/chat",
            data=json.dumps({"message": message}),
            content_type="application/json",
        )

    assert resp.status_code == 400, (
        f"Expected 400 for message={repr(message)}, got {resp.status_code}"
    )
    body = resp.get_json()
    assert body is not None, "Expected JSON response body"
    assert "error" in body, f"Expected 'error' key in response, got {body}"


# ---------------------------------------------------------------------------
# Property 5: Chat Response Contract
# Validates: Requirements 8.2, 9.2
# ---------------------------------------------------------------------------

@settings(max_examples=100)
@given(message=st.text(min_size=1).filter(lambda s: s.strip()))
def test_property5_chat_response_contract(message):
    """
    Property 5: Chat Response Contract
    For any valid non-empty message, POST /chat SHALL return HTTP 200 with a
    JSON body containing non-empty 'reply' and 'session_id' strings.
    Validates: Requirements 8.2, 9.2
    """
    app.config["TESTING"] = True
    mock_agent = _make_mock_agent("fake reply")

    with patch("chatbot.server.agent_module.create_agent", return_value=mock_agent), \
         patch("chatbot.server.sessions.get_or_create", return_value=("test-sid", [])), \
         patch("chatbot.server.sessions.append_messages"):
        with app.test_client() as client:
            resp = client.post(
                "/chat",
                data=json.dumps({"message": message}),
                content_type="application/json",
            )

    assert resp.status_code == 200, (
        f"Expected 200 for message={repr(message)}, got {resp.status_code}"
    )
    body = resp.get_json()
    assert body is not None
    assert "reply" in body and isinstance(body["reply"], str) and len(body["reply"]) > 0
    assert "session_id" in body and isinstance(body["session_id"], str) and len(body["session_id"]) > 0


# ---------------------------------------------------------------------------
# Property 6: Session Continuity
# Validates: Requirements 9.1, 9.4
# ---------------------------------------------------------------------------

@settings(max_examples=50)
@given(messages=st.lists(
    st.text(min_size=1).filter(lambda s: s.strip()),
    min_size=2,
    max_size=5,
))
def test_property6_session_continuity(messages):
    """
    Property 6: Session Continuity
    For a sequence of messages sent with the same session_id, the history
    passed to create_agent SHALL grow by 2 entries per turn and entries SHALL
    be in chronological order.
    Validates: Requirements 9.1, 9.4
    """
    # Reset the real sessions store before each example run.
    sessions_module.sessions.clear()

    app.config["TESTING"] = True

    captured_histories = []

    def fake_create_agent(history, tools=None):
        # Capture a snapshot of the history at the time of this call.
        captured_histories.append(list(history))
        return _make_mock_agent("reply")

    with patch("chatbot.server.agent_module.create_agent", side_effect=fake_create_agent):
        with app.test_client() as client:
            session_id = None
            for msg in messages:
                payload = {"message": msg}
                if session_id is not None:
                    payload["session_id"] = session_id

                resp = client.post(
                    "/chat",
                    data=json.dumps(payload),
                    content_type="application/json",
                )
                assert resp.status_code == 200, (
                    f"Expected 200, got {resp.status_code} for message={repr(msg)}"
                )
                body = resp.get_json()
                session_id = body["session_id"]

    # Verify history grows by 2 per turn and is in chronological order.
    for turn_idx, history in enumerate(captured_histories):
        expected_len = turn_idx * 2  # before this turn's messages are appended
        assert len(history) == expected_len, (
            f"Turn {turn_idx}: expected history length {expected_len}, got {len(history)}"
        )
        # Verify chronological order: alternating user/assistant roles.
        for i, entry in enumerate(history):
            expected_role = "user" if i % 2 == 0 else "assistant"
            assert entry["role"] == expected_role, (
                f"Turn {turn_idx}, entry {i}: expected role '{expected_role}', got '{entry['role']}'"
            )
