import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..'))

import json
import pytest
from unittest.mock import patch, MagicMock
from botocore.exceptions import ClientError

from chatbot.server import app


@pytest.fixture
def client():
    app.config["TESTING"] = True
    with app.test_client() as c:
        yield c


def make_mock_agent(reply="test reply"):
    mock_result = MagicMock()
    mock_result.__str__ = lambda self: reply
    mock_agent = MagicMock(return_value=mock_result)
    return mock_agent


# --- Health endpoint ---

def test_health_returns_200(client):
    resp = client.get("/health")
    assert resp.status_code == 200


def test_health_returns_ok_json(client):
    resp = client.get("/health")
    assert resp.get_json() == {"status": "ok"}


# --- CORS header ---

def test_cors_header_present_on_health(client):
    resp = client.get("/health")
    assert resp.headers.get("Access-Control-Allow-Origin") == "*"


def test_cors_header_present_on_chat(client):
    with patch("chatbot.server.agent_module.create_agent", return_value=make_mock_agent()), \
         patch("chatbot.server.sessions.get_or_create", return_value=("test-session-id", [])), \
         patch("chatbot.server.sessions.append_messages"):
        resp = client.post("/chat", json={"message": "hello"})
    assert resp.headers.get("Access-Control-Allow-Origin") == "*"


# --- POST /chat valid request ---

def test_chat_valid_message_returns_200(client):
    with patch("chatbot.server.agent_module.create_agent", return_value=make_mock_agent()), \
         patch("chatbot.server.sessions.get_or_create", return_value=("test-session-id", [])), \
         patch("chatbot.server.sessions.append_messages"):
        resp = client.post("/chat", json={"message": "hello"})
    assert resp.status_code == 200


def test_chat_valid_message_returns_reply_and_session_id(client):
    with patch("chatbot.server.agent_module.create_agent", return_value=make_mock_agent()), \
         patch("chatbot.server.sessions.get_or_create", return_value=("test-session-id", [])), \
         patch("chatbot.server.sessions.append_messages"):
        resp = client.post("/chat", json={"message": "hello"})
    data = resp.get_json()
    assert "reply" in data
    assert "session_id" in data


# --- POST /chat missing message ---

def test_chat_missing_message_returns_400(client):
    resp = client.post("/chat", json={})
    assert resp.status_code == 400


def test_chat_missing_message_returns_error_field(client):
    resp = client.post("/chat", json={})
    data = resp.get_json()
    assert "error" in data


# --- POST /chat empty string message ---

def test_chat_empty_message_returns_400(client):
    resp = client.post("/chat", json={"message": ""})
    assert resp.status_code == 400


def test_chat_empty_message_returns_error_field(client):
    resp = client.post("/chat", json={"message": ""})
    data = resp.get_json()
    assert "error" in data


# --- POST /chat whitespace-only message ---

def test_chat_whitespace_message_returns_400(client):
    resp = client.post("/chat", json={"message": "   "})
    assert resp.status_code == 400


def test_chat_whitespace_message_returns_error_field(client):
    resp = client.post("/chat", json={"message": "   "})
    data = resp.get_json()
    assert "error" in data


# --- POST /chat session_id passthrough ---

def test_chat_existing_session_id_passed_through(client):
    with patch("chatbot.server.agent_module.create_agent", return_value=make_mock_agent()), \
         patch("chatbot.server.sessions.get_or_create", return_value=("my-existing-session", [])), \
         patch("chatbot.server.sessions.append_messages"):
        resp = client.post("/chat", json={"message": "hello", "session_id": "my-existing-session"})
    data = resp.get_json()
    assert data["session_id"] == "my-existing-session"


# --- Bedrock error handling ---

def test_bedrock_auth_error_returns_401(client):
    error = ClientError(
        {"Error": {"Code": "AuthFailure", "Message": "auth failed"}},
        "InvokeModel"
    )
    mock_agent = MagicMock(side_effect=error)
    with patch("chatbot.server.agent_module.create_agent", return_value=mock_agent), \
         patch("chatbot.server.sessions.get_or_create", return_value=("test-session-id", [])), \
         patch("chatbot.server.sessions.append_messages"):
        resp = client.post("/chat", json={"message": "hello"})
    assert resp.status_code == 401


def test_bedrock_unrecognized_client_returns_401(client):
    """UnrecognizedClientException raised by create_agent should map to 401."""
    error = ClientError(
        {"Error": {"Code": "UnrecognizedClientException", "Message": "The security token included in the request is invalid."}},
        "InvokeModel"
    )
    with patch("chatbot.server.agent_module.create_agent", side_effect=error), \
         patch("chatbot.server.sessions.get_or_create", return_value=("test-session-id", [])), \
         patch("chatbot.server.sessions.append_messages"):
        resp = client.post("/chat", json={"message": "hello"})
    assert resp.status_code == 401
    assert "error" in resp.get_json()


def test_bedrock_throttle_error_raised_by_create_agent_returns_503(client):
    """ThrottlingException raised by create_agent should map to 503."""
    error = ClientError(
        {"Error": {"Code": "ThrottlingException", "Message": "rate exceeded"}},
        "InvokeModel"
    )
    with patch("chatbot.server.agent_module.create_agent", side_effect=error), \
         patch("chatbot.server.sessions.get_or_create", return_value=("test-session-id", [])), \
         patch("chatbot.server.sessions.append_messages"):
        resp = client.post("/chat", json={"message": "hello"})
    assert resp.status_code == 503
    assert "error" in resp.get_json()


def test_bedrock_throttle_error_returns_503(client):
    error = ClientError(
        {"Error": {"Code": "ThrottlingException", "Message": "rate exceeded"}},
        "InvokeModel"
    )
    mock_agent = MagicMock(side_effect=error)
    with patch("chatbot.server.agent_module.create_agent", return_value=mock_agent), \
         patch("chatbot.server.sessions.get_or_create", return_value=("test-session-id", [])), \
         patch("chatbot.server.sessions.append_messages"):
        resp = client.post("/chat", json={"message": "hello"})
    assert resp.status_code == 503
