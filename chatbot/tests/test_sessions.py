"""Unit tests for chatbot/sessions.py — Requirements 9.1, 9.2, 9.3, 9.4"""
import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..'))

import unittest
import chatbot.sessions as sessions_module
from chatbot.sessions import get_or_create, append_messages


class TestGetOrCreate(unittest.TestCase):

    def setUp(self):
        sessions_module.sessions.clear()

    def tearDown(self):
        sessions_module.sessions.clear()

    def test_none_returns_new_uuid_and_empty_list(self):
        """get_or_create(None) returns a new UUID string and an empty history list."""
        session_id, history = get_or_create(None)
        self.assertIsInstance(session_id, str)
        self.assertTrue(len(session_id) > 0)
        self.assertEqual(history, [])

    def test_none_registers_session_in_store(self):
        """get_or_create(None) stores the new session so it can be retrieved later."""
        session_id, _ = get_or_create(None)
        self.assertIn(session_id, sessions_module.sessions)

    def test_existing_id_returns_same_list_object(self):
        """get_or_create(existing_id) returns the exact same list object (identity check)."""
        session_id, _ = get_or_create(None)
        # Mutate the stored list directly to verify identity on second call
        sessions_module.sessions[session_id].append({"role": "user", "content": [{"text": "hi"}]})

        _, returned_history = get_or_create(session_id)
        self.assertIs(returned_history, sessions_module.sessions[session_id])
        self.assertEqual(len(returned_history), 1)

    def test_existing_id_returns_same_session_id(self):
        """get_or_create(existing_id) returns the same session_id unchanged."""
        session_id, _ = get_or_create(None)
        returned_id, _ = get_or_create(session_id)
        self.assertEqual(returned_id, session_id)

    def test_unknown_id_creates_new_session(self):
        """get_or_create(unknown_id) ignores the unknown id and creates a fresh session."""
        new_id, history = get_or_create("does-not-exist")
        self.assertNotEqual(new_id, "does-not-exist")
        self.assertEqual(history, [])
        self.assertIn(new_id, sessions_module.sessions)

    def test_unknown_id_does_not_store_unknown_key(self):
        """get_or_create(unknown_id) does not insert the unknown key into the store."""
        get_or_create("ghost-session")
        self.assertNotIn("ghost-session", sessions_module.sessions)


class TestAppendMessages(unittest.TestCase):

    def setUp(self):
        sessions_module.sessions.clear()

    def tearDown(self):
        sessions_module.sessions.clear()

    def test_append_adds_two_entries(self):
        """append_messages adds exactly two entries to the session history."""
        session_id, _ = get_or_create(None)
        append_messages(session_id, "hello", "hi there")
        self.assertEqual(len(sessions_module.sessions[session_id]), 2)

    def test_append_user_message_format(self):
        """append_messages stores the user message in Bedrock Converse format."""
        session_id, _ = get_or_create(None)
        append_messages(session_id, "what's on sale?", "lots of things")
        user_entry = sessions_module.sessions[session_id][0]
        self.assertEqual(user_entry, {
            "role": "user",
            "content": [{"text": "what's on sale?"}]
        })

    def test_append_assistant_message_format(self):
        """append_messages stores the assistant reply in Bedrock Converse format."""
        session_id, _ = get_or_create(None)
        append_messages(session_id, "what's on sale?", "lots of things")
        assistant_entry = sessions_module.sessions[session_id][1]
        self.assertEqual(assistant_entry, {
            "role": "assistant",
            "content": [{"text": "lots of things"}]
        })

    def test_append_correct_order(self):
        """append_messages places user message before assistant reply."""
        session_id, _ = get_or_create(None)
        append_messages(session_id, "user msg", "assistant msg")
        history = sessions_module.sessions[session_id]
        self.assertEqual(history[0]["role"], "user")
        self.assertEqual(history[1]["role"], "assistant")

    def test_append_multiple_turns_accumulate(self):
        """Multiple append_messages calls accumulate entries in order."""
        session_id, _ = get_or_create(None)
        append_messages(session_id, "turn 1 user", "turn 1 assistant")
        append_messages(session_id, "turn 2 user", "turn 2 assistant")
        history = sessions_module.sessions[session_id]
        self.assertEqual(len(history), 4)
        self.assertEqual(history[0]["content"][0]["text"], "turn 1 user")
        self.assertEqual(history[1]["content"][0]["text"], "turn 1 assistant")
        self.assertEqual(history[2]["content"][0]["text"], "turn 2 user")
        self.assertEqual(history[3]["content"][0]["text"], "turn 2 assistant")


if __name__ == "__main__":
    unittest.main()
