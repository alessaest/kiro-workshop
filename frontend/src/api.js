const BASE = '/api';

export const getProducts = () => fetch(`${BASE}/products`).then(r => r.json());
export const getProduct = (id) => fetch(`${BASE}/products/${id}`).then(r => r.json());
export const getReviews = (id) => fetch(`${BASE}/products/${id}/reviews`).then(r => r.json());
export const postReview = (id, body) =>
  fetch(`${BASE}/products/${id}/reviews`, { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(body) }).then(r => r.json());

export const getCart = () => fetch(`${BASE}/cart`).then(r => r.json());
export const addToCart = (product_id, quantity = 1) =>
  fetch(`${BASE}/cart`, { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ product_id, quantity }) }).then(r => r.json());
export const updateCartItem = (id, quantity) =>
  fetch(`${BASE}/cart/${id}`, { method: 'PUT', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ quantity }) }).then(r => r.json());
export const deleteCartItem = (id) =>
  fetch(`${BASE}/cart/${id}`, { method: 'DELETE' }).then(r => r.json());
export const clearCart = () =>
  fetch(`${BASE}/cart`, { method: 'DELETE' }).then(r => r.json());

// ── Chatbot ───────────────────────────────────────────────
const CHAT_BASE = 'http://localhost:5000';

export const sendChatMessage = (message, sessionId = null) =>
  fetch(`${CHAT_BASE}/chat`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ message, session_id: sessionId }),
  }).then(r => r.json());
