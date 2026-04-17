import os
import sys
import logging

import botocore.exceptions
from flask import Flask, jsonify, request
from flask_cors import CORS

try:
    from strands.types.exceptions import EventLoopException
except ImportError:
    EventLoopException = None

try:
    from chatbot import agent as agent_module, sessions
except ImportError:
    import agent as agent_module, sessions

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = Flask(__name__)
CORS(app)


@app.get("/health")
def health():
    return jsonify({"status": "ok"}), 200


@app.post("/chat")
def chat():
    data = request.get_json(silent=True) or {}
    message = data.get("message")

    if message is None:
        return jsonify({"error": "message field is required"}), 400
    if not message.strip():
        return jsonify({"error": "message must not be empty"}), 400

    session_id = data.get("session_id")
    session_id, history = sessions.get_or_create(session_id)

    try:
        ag = agent_module.create_agent(history)
        result = ag(message)
        reply = str(result)
        sessions.append_messages(session_id, message, reply)
        return jsonify({"reply": reply, "session_id": session_id}), 200
    except botocore.exceptions.ClientError as e:
        error_code = e.response["Error"]["Code"]
        if error_code in (
            "AuthFailure",
            "UnrecognizedClientException",
            "InvalidSignatureException",
            "AccessDeniedException",
        ):
            return jsonify({"error": str(e)}), 401
        return jsonify({"error": str(e)}), 503
    except Exception as e:
        # Strands wraps timeouts/connection errors in EventLoopException
        cause = getattr(e, "__cause__", None) or getattr(e, "__context__", None)
        err_str = str(e) or (str(cause) if cause else "")
        if "timed out" in err_str.lower() or "timeout" in err_str.lower():
            return jsonify({"error": f"Bedrock request timed out: {err_str}"}), 503
        if "connection" in err_str.lower():
            return jsonify({"error": f"Could not connect to Bedrock: {err_str}"}), 503
        logger.exception("Unexpected error in /chat")
        return jsonify({"error": "internal server error"}), 500


if __name__ == "__main__":
    # Startup credential validation
    has_access_key = bool(os.environ.get("AWS_ACCESS_KEY_ID"))
    has_bearer_token = bool(os.environ.get("AWS_BEARER_TOKEN_BEDROCK"))

    if not has_access_key and not has_bearer_token:
        logger.error(
            "Missing AWS credentials: set AWS_ACCESS_KEY_ID (with AWS_SECRET_ACCESS_KEY) "
            "or AWS_BEARER_TOKEN_BEDROCK before starting the chatbot service."
        )
        sys.exit(1)

    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port)
