import uuid

sessions: dict[str, list[dict]] = {}


def get_or_create(session_id: str | None) -> tuple[str, list[dict]]:
    """Return (session_id, history). Creates new session if session_id is None or unknown."""
    if session_id is None or session_id not in sessions:
        new_id = str(uuid.uuid4())
        sessions[new_id] = []
        return (new_id, [])
    return (session_id, sessions[session_id])


def append_messages(session_id: str, user_msg: str, assistant_reply: str) -> None:
    """Append the user message and assistant reply to the session history."""
    sessions[session_id].append({"role": "user", "content": [{"text": user_msg}]})
    sessions[session_id].append({"role": "assistant", "content": [{"text": assistant_reply}]})
