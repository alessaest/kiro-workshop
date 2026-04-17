# Implementation Plan: Shopping Assistant Chatbot

## Overview

Build an independent Python/Flask chatbot service powered by the Strands Agents SDK and Amazon Bedrock Nova Pro, plus a floating React Chat Widget integrated into the existing ShopMart frontend. Tasks are ordered so each step compiles and runs before the next begins.

## Tasks

- [x] 1. Scaffold the chatbot service directory and dependencies
  - Create `chatbot/` directory with `__init__.py`
  - Create `chatbot/requirements.txt` with: `flask`, `flask-cors`, `strands-agents`, `requests`, `hypothesis`, `pytest`, `pytest-mock`
  - Create `chatbot/tests/__init__.py` so pytest discovers the test package
  - _Requirements: 1.1_

- [x] 2. Implement Flask server skeleton with health endpoint and credential validation
  - [x] 2.1 Create `chatbot/server.py` with Flask app, CORS enabled for all origins, `GET /health` returning `{"status": "ok"}`, and a `POST /chat` stub returning `{"reply": "stub", "session_id": "stub"}`
    - Startup validation: before `app.run()`, check that at least one of `AWS_ACCESS_KEY_ID` or `AWS_BEARER_TOKEN_BEDROCK` is present; if neither exists log a descriptive error and call `sys.exit(1)`
    - Bind to `int(os.environ.get("PORT", 5000))`
    - _Requirements: 1.1, 1.2, 1.3, 1.4, 8.5, 8.6_
  - [x]* 2.2 Write unit tests for server skeleton in `chatbot/tests/test_server.py`
    - Test `GET /health` returns 200 and `{"status": "ok"}`
    - Test `POST /chat` stub returns 200 with `reply` and `session_id` fields
    - Test CORS header `Access-Control-Allow-Origin: *` is present on responses
    - _Requirements: 1.4, 8.5_

- [x] 3. Implement the Strands Agent factory
  - [x] 3.1 Create `chatbot/agent.py` with a module-level `SYSTEM_PROMPT` constant and a `create_agent(history)` function
    - Use `BedrockModel(model_id="amazon.nova-pro-v1:0", region_name=region)` where `region` reads from `AWS_DEFAULT_REGION` env var, defaulting to `"us-east-1"`
    - Pass `AWS_ACCESS_KEY_ID`, `AWS_SECRET_ACCESS_KEY`, `AWS_SESSION_TOKEN` to `boto3.Session` when present; use `AWS_BEARER_TOKEN_BEDROCK` as bearer token when set instead
    - `SYSTEM_PROMPT` must instruct the agent to act as a ShopMart shopping assistant, help with product search, cart management, and reviews, decline off-topic requests, and always use tools for live data
    - _Requirements: 2.1, 2.2, 2.3, 2.4, 2.5, 3.1, 4.1, 4.2, 4.3, 4.4_

- [ ] 4. Implement ShopMart tools
  - [x] 4.1 Create `chatbot/tools.py` with `SHOPMART_API_BASE` reading from `SHOPMART_API_URL` env var (default `http://localhost:4000`)
    - Implement `list_products` — `GET /api/products`
    - Implement `get_product(product_id: int)` — `GET /api/products/{id}`, return `"Product not found."` on 404
    - _Requirements: 5.1, 5.2, 5.3, 5.4_
  - [x] 4.2 Add cart tools to `chatbot/tools.py`
    - Implement `get_cart` — `GET /api/cart`
    - Implement `add_to_cart(product_id: int, quantity: int = 1)` — `POST /api/cart`, return confirmation string on success
    - Implement `update_cart_item(cart_item_id: int, quantity: int)` — `PUT /api/cart/{id}`, return confirmation string on success
    - Implement `remove_cart_item(cart_item_id: int)` — `DELETE /api/cart/{id}`, return confirmation string on success
    - Implement `clear_cart` — `DELETE /api/cart`, return confirmation string on success
    - All tools: wrap HTTP call in `try/except`; return API `error` field on 4xx; return descriptive string on `ConnectionError` or `Timeout`; never raise
    - _Requirements: 6.1, 6.2, 6.3, 6.4, 6.5, 6.6, 6.7_
  - [x] 4.3 Add review tools to `chatbot/tools.py`
    - Implement `get_reviews(product_id: int)` — `GET /api/products/{id}/reviews`
    - Implement `post_review(product_id: int, author: str, rating: int, comment: str = "")` — `POST /api/products/{id}/reviews`; return API `error` field on 400
    - _Requirements: 7.1, 7.2, 7.4_
  - [x]* 4.4 Write unit tests for tools in `chatbot/tests/test_tools.py` using `unittest.mock.patch` on `requests`
    - Test `list_products` calls `GET /api/products` and returns parsed JSON
    - Test `get_product` constructs URL with correct product ID; returns `"Product not found."` on 404
    - Test `add_to_cart` / `update_cart_item` / `remove_cart_item` / `clear_cart` return non-empty confirmation strings on success
    - Test each tool returns a descriptive error string (not an exception) when `requests.get/post/put/delete` raises `ConnectionError`
    - Test `post_review` returns the API error message on 400
    - _Requirements: 5.2, 5.3, 5.4, 6.6, 6.7, 7.4_

- [ ] 5. Implement session management
  - [x] 5.1 Create `chatbot/sessions.py` with a module-level `sessions: dict[str, list[dict]]` store
    - Implement `get_or_create(session_id: str | None) -> tuple[str, list[dict]]`: if `session_id` is `None` or not in `sessions`, generate a new UUID, initialise an empty list, and return both; otherwise return the existing list
    - Implement `append_messages(session_id: str, user_msg: str, assistant_reply: str) -> None`: append Bedrock Converse-format dicts `{"role": "user", "content": [{"text": user_msg}]}` and `{"role": "assistant", "content": [{"text": assistant_reply}]}` to the session
    - _Requirements: 9.1, 9.2, 9.3, 9.4_
  - [x]* 5.2 Write unit tests for sessions in `chatbot/tests/test_sessions.py`
    - Test `get_or_create(None)` returns a new UUID and empty list
    - Test `get_or_create(existing_id)` returns the same list object
    - Test `get_or_create(unknown_id)` creates a new session
    - Test `append_messages` adds two entries in correct Bedrock format and correct order
    - _Requirements: 9.1, 9.2, 9.3, 9.4_

- [x] 6. Checkpoint — wire up POST /chat fully
  - Update `chatbot/server.py` `POST /chat` handler to:
    - Return 400 if `message` field is missing from request body — `{"error": "message field is required"}`
    - Return 400 if `message` is empty or whitespace-only — `{"error": "message must not be empty"}`
    - Call `sessions.get_or_create(session_id)` to retrieve history
    - Call `agent.create_agent(history)` and invoke it with the user message
    - Call `sessions.append_messages(session_id, message, reply)` to persist the turn
    - Return `{"reply": reply, "session_id": session_id}`
    - Add Flask exception handlers: catch `botocore.exceptions.ClientError` and map `AuthFailure`/`UnrecognizedClientException` → 401, throttling/service errors → 503; catch-all → 500
  - _Requirements: 3.2, 3.3, 3.4, 8.1, 8.2, 8.3, 8.4, 9.1, 9.2_

- [ ] 7. Complete server unit tests
  - [x] 7.1 Extend `chatbot/tests/test_server.py` with full endpoint contract tests (mock `agent.create_agent` and `sessions` module)
    - Test valid `POST /chat` returns 200 with `reply` and `session_id` fields
    - Test `POST /chat` without `message` returns 400
    - Test `POST /chat` with empty string `message` returns 400
    - Test `POST /chat` with whitespace-only `message` returns 400
    - Test `POST /chat` with existing `session_id` passes it through to response
    - Test Bedrock auth error maps to 401
    - Test Bedrock throttle error maps to 503
    - _Requirements: 8.1, 8.2, 8.3, 8.4, 3.3, 3.4_

- [x] 8. Write property-based tests
  - [x]* 8.1 Write Property 1 (Tool Error Resilience) in `chatbot/tests/test_properties.py`
    - Use `@given(st.sampled_from([list_products, get_product, get_cart, add_to_cart, update_cart_item, remove_cart_item, clear_cart, get_reviews, post_review]))` with mocked `requests` raising `ConnectionError`
    - Assert return value is a non-empty string and no exception propagates
    - `settings(max_examples=100)`
    - **Property 1: Tool Error Resilience**
    - **Validates: Requirements 5.4, 6.7, 7.4**
  - [x]* 8.2 Write Property 2 (ID Parameter Propagation) in `chatbot/tests/test_properties.py`
    - Use `@given(st.integers(min_value=1, max_value=10000))` for each ID-bearing tool
    - Mock `requests` to capture the URL/body; assert the generated ID appears in the captured call
    - `settings(max_examples=100)`
    - **Property 2: ID Parameter Propagation**
    - **Validates: Requirements 5.2, 6.2, 6.3, 6.4, 7.1, 7.2**
  - [x]* 8.3 Write Property 3 (Cart Mutation Confirmation) in `chatbot/tests/test_properties.py`
    - Use `@given(st.integers(min_value=1), st.integers(min_value=1))` for cart mutation tools with mocked successful responses
    - Assert each tool returns a non-empty string
    - `settings(max_examples=100)`
    - **Property 3: Cart Mutation Confirmation**
    - **Validates: Requirements 6.6**
  - [x]* 8.4 Write Property 4 (Empty/Whitespace Message Rejection) in `chatbot/tests/test_properties.py`
    - Use `@given(st.text(alphabet=st.characters(whitelist_categories=("Zs",)), min_size=0, max_size=50))` to generate whitespace-only and empty strings
    - POST each to the Flask test client; assert HTTP 400 and JSON body contains `"error"` key
    - `settings(max_examples=100)`
    - **Property 4: Empty and Whitespace Message Rejection**
    - **Validates: Requirements 8.4**
  - [x]* 8.5 Write Property 5 (Chat Response Contract) in `chatbot/tests/test_properties.py`
    - Use `@given(st.text(min_size=1).filter(lambda s: s.strip()))` for valid messages; mock `create_agent` to return a fake reply
    - Assert response is 200, body has non-empty `reply` string and non-empty `session_id` string
    - `settings(max_examples=100)`
    - **Property 5: Chat Response Contract**
    - **Validates: Requirements 8.2, 9.2**
  - [x]* 8.6 Write Property 6 (Session Continuity) in `chatbot/tests/test_properties.py`
    - Use `@given(st.lists(st.text(min_size=1).filter(lambda s: s.strip()), min_size=2, max_size=5))` for a sequence of messages
    - Send each message with the `session_id` from the previous response; capture the `history` argument passed to `create_agent` on each call
    - Assert history grows by 2 entries per turn and entries are in chronological order
    - `settings(max_examples=50)`
    - **Property 6: Session Continuity**
    - **Validates: Requirements 9.1, 9.4**

- [x] 9. Checkpoint — run all Python tests
  - Ensure all tests pass, ask the user if questions arise.
  - Run: `cd chatbot && python -m pytest tests/ -v`

- [x] 10. Add sendChatMessage to frontend API module
  - Add to `frontend/src/api.js`:
    - A `const CHAT_BASE = 'http://localhost:5000'` constant at the top of the chatbot section (single location to update the URL)
    - Export `sendChatMessage(message, sessionId = null)` that POSTs `{ message, session_id: sessionId }` to `${CHAT_BASE}/chat` with `Content-Type: application/json` and returns the parsed JSON
  - _Requirements: 11.1, 11.2, 11.3_

- [ ] 11. Build the ChatWidget React component
  - [~] 11.1 Create `frontend/src/components/ChatWidget.jsx` with local state: `isOpen`, `messages`, `sessionId`, `input`, `loading`
    - Render a fixed `💬` button at bottom-right (`position: fixed; bottom: 1.5rem; right: 1.5rem`)
    - Clicking the button toggles `isOpen`
    - When `isOpen`, render a chat panel with: scrollable message list (role-styled bubbles for `user`, `assistant`, `error`), a text `<input>` bound to `input`, and a Send button
    - On submit: append user message to `messages`, set `loading = true`, disable input, call `sendChatMessage(input, sessionId)`, update `sessionId` from response, append reply as `assistant` message (or `error` message if response contains `error` field), set `loading = false`
    - Close button sets `isOpen = false` without clearing `messages` or `sessionId`
    - While `loading`, show a spinner/indicator in the message list
    - _Requirements: 10.1, 10.2, 10.3, 10.4, 10.5, 10.6, 10.7, 11.1_

- [~] 12. Integrate ChatWidget into App.jsx
  - Import `ChatWidget` in `frontend/src/App.jsx`
  - Render `<ChatWidget />` as the last child inside `<CartProvider>`, after the `<main>` block, so it appears on every route
  - _Requirements: 10.1_

- [~] 13. Final checkpoint — verify full integration
  - Ensure all tests pass, ask the user if questions arise.
  - Verify `frontend/src/api.js` exports `sendChatMessage` alongside existing exports without breaking them
  - Verify `ChatWidget` renders without errors when the chatbot service is offline (error bubble shown, no crash)

## Notes

- Tasks marked with `*` are optional and can be skipped for a faster MVP
- Each task references specific requirements for traceability
- Checkpoints ensure incremental validation before moving to the next layer
- Property tests use Hypothesis with `max_examples=100` (50 for Property 6) and mock all external dependencies
- The chatbot service must be started manually: `cd chatbot && python server.py` (requires AWS credentials in environment)
- Frontend dev server proxies `/api` to port 4000 via Vite config; chatbot calls go directly to `localhost:5000` (CORS enabled)
