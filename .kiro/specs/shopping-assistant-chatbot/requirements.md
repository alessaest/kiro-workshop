# Requirements Document

## Introduction

This document defines the requirements for the ShopMart Shopping Assistant Chatbot — an independent Python HTTP service powered by the Strands Agents SDK and Amazon Bedrock Nova Pro. The service exposes a chat API consumed by a floating popup widget embedded in the ShopMart React frontend. The assistant helps users discover products, manage their cart, and read or write reviews by calling the existing ShopMart backend API as tools.

## Glossary

- **Chatbot_Service**: The independent Python HTTP server that hosts the Strands agent and exposes the chat API.
- **Agent**: The Strands Agents SDK agent instance configured with Nova Pro and ShopMart tools.
- **Nova_Pro**: The Amazon Bedrock `amazon.nova-pro-v1:0` large language model used as the agent's underlying LLM.
- **ShopMart_API**: The existing Node.js/Express backend running on port 4000 that exposes product, cart, and review endpoints.
- **Chat_Widget**: The floating React UI component rendered on every page of the ShopMart frontend that allows users to send messages to the Chatbot_Service.
- **Conversation_Session**: A stateful sequence of user and assistant messages maintained for the duration of a browser session.
- **Tool**: A Python function registered with the Agent that calls a ShopMart_API endpoint on behalf of the user.
- **System_Prompt**: The instruction text provided to the Agent at initialisation that constrains its behaviour to shopping assistance.
- **AWS_Credentials**: Environment variables used to authenticate requests to Amazon Bedrock (`AWS_ACCESS_KEY_ID`, `AWS_SECRET_ACCESS_KEY`, `AWS_SESSION_TOKEN`, `AWS_DEFAULT_REGION`).
- **Bedrock_API_Key**: An alternative authentication mechanism using the `AWS_BEARER_TOKEN_BEDROCK` environment variable.

---

## Requirements

### Requirement 1: Chatbot Service Initialisation

**User Story:** As a DevOps engineer, I want the chatbot service to start as a standalone Python HTTP server, so that it can be deployed and scaled independently of the Node.js backend.

#### Acceptance Criteria

1. THE Chatbot_Service SHALL start an HTTP server on a configurable port, defaulting to port 5000, when launched.
2. WHEN the `PORT` environment variable is set, THE Chatbot_Service SHALL bind to the port specified by that variable.
3. WHEN neither `AWS_ACCESS_KEY_ID` nor `AWS_BEARER_TOKEN_BEDROCK` is present in the environment at startup, THE Chatbot_Service SHALL log a descriptive error message and exit with a non-zero status code.
4. THE Chatbot_Service SHALL expose a `/health` endpoint that returns HTTP 200 and a JSON body `{"status": "ok"}` when the service is running.

---

### Requirement 2: AWS Credential Configuration

**User Story:** As a developer, I want to configure AWS credentials via environment variables, so that the service can authenticate with Amazon Bedrock without hardcoded secrets.

#### Acceptance Criteria

1. WHEN `AWS_ACCESS_KEY_ID` and `AWS_SECRET_ACCESS_KEY` are set, THE Agent SHALL authenticate with Amazon Bedrock using those credentials.
2. WHERE `AWS_SESSION_TOKEN` is set, THE Agent SHALL include the session token in Bedrock authentication requests.
3. WHEN `AWS_BEARER_TOKEN_BEDROCK` is set, THE Agent SHALL authenticate with Amazon Bedrock using that bearer token instead of access key credentials.
4. WHEN `AWS_DEFAULT_REGION` is set, THE Agent SHALL use that region for all Bedrock API calls.
5. IF `AWS_DEFAULT_REGION` is not set, THEN THE Agent SHALL default to the `us-east-1` region.

---

### Requirement 3: Nova Pro Model Integration

**User Story:** As a product owner, I want the assistant to use Amazon Bedrock Nova Pro, so that users receive high-quality, cost-effective responses.

#### Acceptance Criteria

1. THE Agent SHALL use the `amazon.nova-pro-v1:0` model identifier when making inference requests to Amazon Bedrock.
2. WHEN a user message is received, THE Agent SHALL send the message to Nova_Pro and return the model's response.
3. IF Amazon Bedrock returns a throttling or service error, THEN THE Chatbot_Service SHALL return HTTP 503 with a JSON error body describing the failure.
4. IF Amazon Bedrock returns an authentication error, THEN THE Chatbot_Service SHALL return HTTP 401 with a JSON error body describing the failure.

---

### Requirement 4: Shopping-Focused System Prompt

**User Story:** As a product owner, I want the assistant to stay focused on shopping tasks, so that users receive relevant help without off-topic responses.

#### Acceptance Criteria

1. THE Agent SHALL be initialised with a System_Prompt that instructs it to act as a ShopMart shopping assistant.
2. THE System_Prompt SHALL instruct the Agent to help users search for products, view product details, manage the cart, and read or submit reviews.
3. THE System_Prompt SHALL instruct the Agent to decline requests unrelated to shopping and redirect users to shopping tasks.
4. THE System_Prompt SHALL instruct the Agent to use the available Tools to retrieve live data before answering product or cart questions.

---

### Requirement 5: Product Discovery Tools

**User Story:** As a shopper, I want the assistant to search and retrieve product information, so that I can find items that match my needs through conversation.

#### Acceptance Criteria

1. THE Agent SHALL provide a `list_products` Tool that calls `GET /api/products` on the ShopMart_API and returns the full product list.
2. THE Agent SHALL provide a `get_product` Tool that accepts a product ID and calls `GET /api/products/{id}` on the ShopMart_API to return product details.
3. WHEN the ShopMart_API returns HTTP 404 for a product lookup, THE `get_product` Tool SHALL return a message indicating the product was not found.
4. IF the ShopMart_API is unreachable, THEN THE Tool SHALL return an error message describing the connectivity failure rather than raising an unhandled exception.

---

### Requirement 6: Cart Management Tools

**User Story:** As a shopper, I want the assistant to manage my cart on my behalf, so that I can add, update, and remove items through natural language.

#### Acceptance Criteria

1. THE Agent SHALL provide a `get_cart` Tool that calls `GET /api/cart` on the ShopMart_API and returns the current cart contents and total.
2. THE Agent SHALL provide an `add_to_cart` Tool that accepts a product ID and quantity, and calls `POST /api/cart` on the ShopMart_API.
3. THE Agent SHALL provide an `update_cart_item` Tool that accepts a cart item ID and new quantity, and calls `PUT /api/cart/{id}` on the ShopMart_API.
4. THE Agent SHALL provide a `remove_cart_item` Tool that accepts a cart item ID and calls `DELETE /api/cart/{id}` on the ShopMart_API.
5. THE Agent SHALL provide a `clear_cart` Tool that calls `DELETE /api/cart` on the ShopMart_API.
6. WHEN a cart mutation Tool call succeeds, THE Tool SHALL return a confirmation message including the action performed.
7. IF the ShopMart_API returns a 400 or 404 error for a cart operation, THEN THE Tool SHALL return the error message from the API response body.

---

### Requirement 7: Review Tools

**User Story:** As a shopper, I want the assistant to show me reviews and help me submit one, so that I can make informed purchase decisions and share my experience.

#### Acceptance Criteria

1. THE Agent SHALL provide a `get_reviews` Tool that accepts a product ID and calls `GET /api/products/{id}/reviews` on the ShopMart_API.
2. THE Agent SHALL provide a `post_review` Tool that accepts a product ID, author name, numeric rating between 1 and 5, and optional comment, and calls `POST /api/products/{id}/reviews` on the ShopMart_API.
3. WHEN the `post_review` Tool is invoked, THE Agent SHALL confirm the author name and rating with the user before submitting if those values were not explicitly provided in the user's message.
4. IF the ShopMart_API returns a 400 error for a review submission, THEN THE `post_review` Tool SHALL return the validation error message from the API response body.

---

### Requirement 8: Chat HTTP API

**User Story:** As a frontend developer, I want a simple HTTP endpoint to send chat messages and receive responses, so that the Chat_Widget can communicate with the Chatbot_Service.

#### Acceptance Criteria

1. THE Chatbot_Service SHALL expose a `POST /chat` endpoint that accepts a JSON body containing a `message` string field and an optional `session_id` string field.
2. WHEN a valid request is received at `POST /chat`, THE Chatbot_Service SHALL return HTTP 200 with a JSON body containing a `reply` string field and the `session_id` used.
3. IF the request body is missing the `message` field, THEN THE Chatbot_Service SHALL return HTTP 400 with a JSON error body.
4. IF the `message` field is an empty string, THEN THE Chatbot_Service SHALL return HTTP 400 with a JSON error body.
5. THE Chatbot_Service SHALL include CORS headers permitting requests from any origin so that the frontend development server can call it directly.
6. THE Chatbot_Service SHALL accept `Content-Type: application/json` requests and return responses with `Content-Type: application/json`.

---

### Requirement 9: Conversation Session Management

**User Story:** As a shopper, I want the assistant to remember what I said earlier in our conversation, so that I can have a natural multi-turn dialogue.

#### Acceptance Criteria

1. WHEN a `POST /chat` request includes a `session_id`, THE Chatbot_Service SHALL retrieve the existing Conversation_Session for that ID and continue the dialogue.
2. WHEN a `POST /chat` request does not include a `session_id`, THE Chatbot_Service SHALL create a new Conversation_Session and return its generated `session_id` in the response.
3. THE Chatbot_Service SHALL maintain Conversation_Session history in memory for the lifetime of the server process.
4. WHILE a Conversation_Session exists, THE Agent SHALL have access to all prior messages in that session when generating a response.

---

### Requirement 10: Frontend Chat Widget

**User Story:** As a shopper, I want a floating chat button accessible from every page, so that I can ask the assistant for help without leaving my current page.

#### Acceptance Criteria

1. THE Chat_Widget SHALL render as a floating action button fixed to the bottom-right corner of every page in the ShopMart frontend.
2. WHEN the floating button is clicked, THE Chat_Widget SHALL expand to display a chat panel showing the Conversation_Session history and a message input field.
3. WHEN the chat panel is open and the user submits a message, THE Chat_Widget SHALL send a `POST /chat` request to the Chatbot_Service and display the reply in the panel.
4. WHILE a response is pending, THE Chat_Widget SHALL display a loading indicator and disable the message input field.
5. WHEN the chat panel is open and the user clicks the close button, THE Chat_Widget SHALL collapse back to the floating button without clearing the Conversation_Session history.
6. THE Chat_Widget SHALL persist the `session_id` in browser memory for the duration of the page session so that conversation context is maintained across multiple messages.
7. IF the Chatbot_Service returns an error response, THEN THE Chat_Widget SHALL display a user-friendly error message in the chat panel.

---

### Requirement 11: Frontend API Integration

**User Story:** As a frontend developer, I want all chatbot API calls to go through a single module, so that the communication layer is easy to maintain and update.

#### Acceptance Criteria

1. THE Chat_Widget SHALL call the Chatbot_Service exclusively through functions defined in `frontend/src/api.js`.
2. THE `frontend/src/api.js` module SHALL export a `sendChatMessage` function that accepts a message string and an optional session ID, posts to the Chatbot_Service `POST /chat` endpoint, and returns the reply and session ID.
3. WHEN the Chatbot_Service URL changes, THE `frontend/src/api.js` module SHALL require changes in only one location to update the base URL.
