# Design Document: Shopping Assistant Chatbot

## Overview

The Shopping Assistant Chatbot adds a conversational AI layer to ShopMart. It consists of two parts:

1. **Chatbot Service** — an independent Python HTTP server (`chatbot/`) running on port 5000, built with Flask and the Strands Agents SDK. It hosts a Strands `Agent` configured with Amazon Bedrock Nova Pro (`amazon.nova-pro-v1:0`) and a set of ShopMart-specific tools that call the existing Node.js backend.

2. **Chat Widget** — a React component added to the existing frontend that renders a floating action button on every page. Clicking it opens a chat panel where users can converse with the agent.

The two parts communicate over HTTP: the widget POSTs to `POST /chat` on the chatbot service, which runs the agent turn and returns a reply. Conversation history is kept in-memory on the chatbot service, keyed by `session_id`.

```
Browser (React)
  └─ ChatWidget → POST /chat ──► Chatbot Service (Flask, :5000)
                                    └─ Strands Agent (Nova Pro)
                                         └─ ShopMart Tools → GET/POST /api/* ──► Backend (:4000)
```

---

## Architecture

### Component Overview

```
chatbot/
├── server.py          # Flask app — /chat and /health endpoints
├── agent.py           # Strands Agent factory (model, system prompt, tools)
├── tools.py           # @tool functions wrapping ShopMart API calls
├── sessions.py        # In-memory session store (session_id → message list)
└── requirements.txt   # Python dependencies

frontend/src/
├── api.js             # + sendChatMessage() export
├── components/
│   └── ChatWidget.jsx # New floating chat UI component
└── App.jsx            # + <ChatWidget /> rendered inside CartProvider
```

### Request Flow

1. User types a message in the Chat Widget.
2. Widget calls `sendChatMessage(message, sessionId)` from `api.js`.
3. `api.js` POSTs `{ message, session_id }` to `http://localhost:5000/chat`.
4. Flask handler retrieves (or creates) the session's message history.
5. The Strands Agent runs a turn with the full history and available tools.
6. If the agent decides to call a tool, `tools.py` makes an HTTP request to the Node.js backend at `http://localhost:4000`.
7. The agent's final text reply is returned as `{ reply, session_id }`.
8. The widget appends the reply to the displayed conversation.

### Deployment Topology

| Service | Runtime | Port | Start command |
|---|---|---|---|
| Backend | Node.js | 4000 | `node backend/server.js` |
| Chatbot Service | Python 3.11+ | 5000 | `python chatbot/server.py` |
| Frontend | Vite dev server | 5173 | `npm run dev` (inside `frontend/`) |

All three services run independently. The chatbot service is the only component that needs AWS credentials.

---

## Components and Interfaces

### 1. Flask HTTP Server (`chatbot/server.py`)

Responsibilities: parse requests, delegate to the agent, manage CORS, return structured JSON.

**Endpoints:**

```
POST /chat
  Request:  { "message": string, "session_id"?: string }
  Response 200: { "reply": string, "session_id": string }
  Response 400: { "error": string }   — missing/empty message
  Response 401: { "error": string }   — Bedrock auth failure
  Response 503: { "error": string }   — Bedrock throttle/service error

GET /health
  Response 200: { "status": "ok" }
```

CORS is enabled for all origins via `flask-cors`.

**Startup validation:** Before binding the socket, the server checks that at least one of `AWS_ACCESS_KEY_ID` or `AWS_BEARER_TOKEN_BEDROCK` is present. If neither is found it logs a descriptive error and calls `sys.exit(1)`.

### 2. Strands Agent Factory (`chatbot/agent.py`)

Creates and returns a configured `strands.Agent` instance.

```python
def create_agent(history: list[dict]) -> Agent:
    ...
```

- Model: `BedrockModel(model_id="amazon.nova-pro-v1:0", region_name=region)`
- System prompt: defined as a module-level constant `SYSTEM_PROMPT`
- Tools: all functions exported from `tools.py`
- The agent is re-created per request, receiving the session's accumulated history so Nova Pro has full context.

### 3. ShopMart Tools (`chatbot/tools.py`)

Each tool is a plain Python function decorated with `@tool` from the Strands SDK. All HTTP calls target `SHOPMART_API_BASE` (default `http://localhost:4000`), configurable via the `SHOPMART_API_URL` environment variable.

| Tool | HTTP call | Key parameters |
|---|---|---|
| `list_products` | `GET /api/products` | — |
| `get_product` | `GET /api/products/{id}` | `product_id: int` |
| `get_cart` | `GET /api/cart` | — |
| `add_to_cart` | `POST /api/cart` | `product_id: int, quantity: int = 1` |
| `update_cart_item` | `PUT /api/cart/{id}` | `cart_item_id: int, quantity: int` |
| `remove_cart_item` | `DELETE /api/cart/{id}` | `cart_item_id: int` |
| `clear_cart` | `DELETE /api/cart` | — |
| `get_reviews` | `GET /api/products/{id}/reviews` | `product_id: int` |
| `post_review` | `POST /api/products/{id}/reviews` | `product_id: int, author: str, rating: int, comment: str = ""` |

Error handling: every tool wraps its HTTP call in a `try/except`. Network errors return a descriptive string. 4xx responses return the API's `error` field. Tools never raise unhandled exceptions.

### 4. Session Store (`chatbot/sessions.py`)

Simple in-memory dictionary: `dict[str, list[dict]]`.

```python
sessions: dict[str, list[dict]] = {}

def get_or_create(session_id: str | None) -> tuple[str, list[dict]]:
    """Return (session_id, history). Creates new session if session_id is None or unknown."""

def append_messages(session_id: str, user_msg: str, assistant_reply: str) -> None:
    """Append the user message and assistant reply to the session history."""
```

Sessions live for the lifetime of the server process. No eviction policy is needed for the initial implementation.

### 5. Frontend API (`frontend/src/api.js`)

One new export added to the existing module:

```js
const CHAT_BASE = 'http://localhost:5000';

export const sendChatMessage = (message, sessionId = null) =>
  fetch(`${CHAT_BASE}/chat`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ message, session_id: sessionId }),
  }).then(r => r.json());
```

Changing `CHAT_BASE` is the single location that updates the chatbot service URL.

### 6. Chat Widget (`frontend/src/components/ChatWidget.jsx`)

A self-contained React component with local state only (no context needed).

**State:**
- `isOpen: boolean` — panel visibility
- `messages: Array<{ role: 'user'|'assistant'|'error', text: string }>` — display history
- `sessionId: string | null` — persisted across messages within the page session
- `input: string` — controlled input value
- `loading: boolean` — disables input and shows spinner while awaiting reply

**Behaviour:**
- Renders a fixed `💬` button at bottom-right at all times.
- Clicking the button toggles `isOpen`.
- When open, renders a panel with a scrollable message list and a text input + send button.
- On submit: appends the user message, sets `loading = true`, calls `sendChatMessage`, appends the reply (or an error message on failure), sets `loading = false`.
- The close button sets `isOpen = false` without clearing `messages` or `sessionId`.

**Rendered in `App.jsx`** inside `<CartProvider>` so it appears on every route.

---

## Data Models

### Chat Request / Response (HTTP)

```typescript
// POST /chat request body
interface ChatRequest {
  message: string;       // required, non-empty
  session_id?: string;   // omit to start a new session
}

// POST /chat success response
interface ChatResponse {
  reply: string;
  session_id: string;
}

// Error response (400 / 401 / 503)
interface ErrorResponse {
  error: string;
}
```

### Session History Entry

The Strands SDK accepts conversation history as a list of message dicts. Each entry follows the Bedrock Converse API format:

```python
# User turn
{ "role": "user",      "content": [{ "text": "..." }] }
# Assistant turn
{ "role": "assistant", "content": [{ "text": "..." }] }
```

### Frontend Message (display only)

```typescript
interface DisplayMessage {
  role: 'user' | 'assistant' | 'error';
  text: string;
}
```

---

## Correctness Properties

*A property is a characteristic or behavior that should hold true across all valid executions of a system — essentially, a formal statement about what the system should do. Properties serve as the bridge between human-readable specifications and machine-verifiable correctness guarantees.*


### Property 1: Tool Error Resilience

*For any* ShopMart tool (list_products, get_product, get_cart, add_to_cart, update_cart_item, remove_cart_item, clear_cart, get_reviews, post_review), when the ShopMart backend is unreachable or returns a 4xx/5xx error, the tool SHALL return a descriptive string error message and SHALL NOT raise an unhandled exception.

**Validates: Requirements 5.4, 6.7, 7.4**

### Property 2: ID Parameter Propagation

*For any* tool that accepts an ID parameter (get_product, get_reviews, add_to_cart, update_cart_item, remove_cart_item, post_review), the ID value provided by the caller SHALL appear correctly in the constructed HTTP request URL or request body sent to the ShopMart backend.

**Validates: Requirements 5.2, 6.2, 6.3, 6.4, 7.1, 7.2**

### Property 3: Cart Mutation Confirmation

*For any* cart mutation tool (add_to_cart, update_cart_item, remove_cart_item, clear_cart), when the ShopMart backend returns a success response, the tool SHALL return a non-empty string confirming the action performed.

**Validates: Requirements 6.6**

### Property 4: Empty and Whitespace Message Rejection

*For any* string composed entirely of whitespace characters (including the empty string), a `POST /chat` request with that string as the `message` field SHALL return HTTP 400 with a JSON error body.

**Validates: Requirements 8.4**

### Property 5: Chat Response Contract

*For any* valid non-empty message string sent to `POST /chat`, the response SHALL be HTTP 200 with a JSON body containing both a `reply` field (non-empty string) and a `session_id` field (non-empty string).

**Validates: Requirements 8.2, 9.2**

### Property 6: Session Continuity

*For any* sequence of two or more messages sent to `POST /chat` using the same `session_id`, the history list passed to the Strands Agent on each turn SHALL contain all prior user and assistant messages from that session in chronological order.

**Validates: Requirements 9.1, 9.4**

---

## Error Handling

### Chatbot Service Layer

| Condition | HTTP Status | Response body |
|---|---|---|
| Missing `message` field | 400 | `{ "error": "message field is required" }` |
| Empty / whitespace-only `message` | 400 | `{ "error": "message must not be empty" }` |
| Bedrock authentication error | 401 | `{ "error": "<bedrock error description>" }` |
| Bedrock throttling / service error | 503 | `{ "error": "<bedrock error description>" }` |
| Unexpected server error | 500 | `{ "error": "internal server error" }` |

Flask exception handlers catch `ClientError` from `boto3` and map the error code to the appropriate HTTP status. A catch-all handler returns 500.

### Tool Layer

Every `@tool` function wraps its HTTP call in `try/except`:

```python
try:
    resp = requests.get(f"{SHOPMART_API_BASE}/api/products/{product_id}", timeout=5)
    if resp.status_code == 404:
        return "Product not found."
    resp.raise_for_status()
    return resp.json()
except requests.exceptions.ConnectionError:
    return "Error: could not connect to ShopMart backend."
except requests.exceptions.Timeout:
    return "Error: ShopMart backend request timed out."
except requests.exceptions.HTTPError as e:
    return f"Error: {e.response.json().get('error', str(e))}"
```

Tools always return strings or JSON-serialisable dicts — never raise.

### Frontend Layer

`sendChatMessage` in `api.js` returns the parsed JSON response. The Chat Widget checks whether the response contains an `error` field and, if so, renders it as an error bubble in the chat panel rather than as an assistant message.

---

## Testing Strategy

### Unit Tests (Python — `chatbot/tests/`)

Focus on specific examples, edge cases, and error conditions using `pytest` with `unittest.mock`.

- `test_server.py` — endpoint contract tests (health, valid chat, missing message, empty message, CORS headers)
- `test_tools.py` — tool behaviour with mocked `requests` (correct URL construction, 404 handling, network error handling, success confirmation messages)
- `test_sessions.py` — session creation, retrieval, and history accumulation

### Property-Based Tests (Python — `chatbot/tests/test_properties.py`)

Uses **Hypothesis** (property-based testing library for Python). Each test runs a minimum of 100 iterations.

```python
# Feature: shopping-assistant-chatbot, Property 1: Tool Error Resilience
# Feature: shopping-assistant-chatbot, Property 2: ID Parameter Propagation
# Feature: shopping-assistant-chatbot, Property 3: Cart Mutation Confirmation
# Feature: shopping-assistant-chatbot, Property 4: Empty/Whitespace Message Rejection
# Feature: shopping-assistant-chatbot, Property 5: Chat Response Contract
# Feature: shopping-assistant-chatbot, Property 6: Session Continuity
```

Each property-based test:
- Uses `@given` decorators with Hypothesis strategies to generate inputs
- Mocks the Strands Agent and ShopMart backend HTTP calls to avoid external dependencies
- Runs `settings(max_examples=100)` minimum
- Is tagged with a comment referencing the design property it validates

### Frontend Tests (JavaScript — `frontend/src/`)

Uses **Vitest** + **React Testing Library** (already available via Vite ecosystem).

- `ChatWidget.test.jsx` — render tests (button visible, panel opens/closes, loading state, error display)
- `api.test.js` — `sendChatMessage` constructs the correct fetch call and returns the parsed response

### Integration Tests

Manual smoke tests to verify end-to-end flow:
1. Start all three services
2. Open the browser, click the chat button
3. Send "What products do you have?" — verify the agent calls `list_products` and returns a product list
4. Send "Add product 1 to my cart" — verify the cart is updated
5. Verify session continuity by referencing a prior message

No automated integration tests are included in the initial implementation to avoid requiring live AWS credentials in CI.
