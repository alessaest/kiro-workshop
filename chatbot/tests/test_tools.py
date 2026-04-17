"""Unit tests for chatbot/tools.py — Requirements 5.2, 5.3, 5.4, 6.6, 6.7, 7.4"""
import unittest
from unittest.mock import MagicMock, patch

import requests as requests_lib

from chatbot.tools import (
    add_to_cart,
    clear_cart,
    get_product,
    list_products,
    post_review,
    remove_cart_item,
    update_cart_item,
)


def _mock_response(status_code=200, json_data=None):
    """Helper: build a mock requests.Response."""
    mock = MagicMock()
    mock.status_code = status_code
    mock.json.return_value = json_data if json_data is not None else {}
    if status_code >= 400:
        http_err = requests_lib.exceptions.HTTPError(response=mock)
        mock.raise_for_status.side_effect = http_err
    else:
        mock.raise_for_status.return_value = None
    return mock


# ── list_products ─────────────────────────────────────────────────────────────

class TestListProducts(unittest.TestCase):
    @patch("chatbot.tools.requests.get")
    def test_returns_parsed_json(self, mock_get):
        """list_products calls GET /api/products and returns parsed JSON."""
        products = [{"id": 1, "name": "Widget"}]
        mock_get.return_value = _mock_response(200, products)

        result = list_products()

        mock_get.assert_called_once()
        call_url = mock_get.call_args[0][0]
        self.assertIn("/api/products", call_url)
        self.assertEqual(result, products)

    @patch("chatbot.tools.requests.get", side_effect=requests_lib.exceptions.ConnectionError)
    def test_connection_error_returns_string(self, _mock_get):
        """list_products returns a descriptive error string on ConnectionError."""
        result = list_products()
        self.assertIsInstance(result, str)
        self.assertTrue(len(result) > 0)
        self.assertIn("Error", result)


# ── get_product ───────────────────────────────────────────────────────────────

class TestGetProduct(unittest.TestCase):
    @patch("chatbot.tools.requests.get")
    def test_constructs_url_with_product_id(self, mock_get):
        """get_product constructs URL containing the correct product ID."""
        product = {"id": 42, "name": "Gadget"}
        mock_get.return_value = _mock_response(200, product)

        result = get_product(42)

        call_url = mock_get.call_args[0][0]
        self.assertIn("42", call_url)
        self.assertEqual(result, product)

    @patch("chatbot.tools.requests.get")
    def test_returns_not_found_on_404(self, mock_get):
        """get_product returns 'Product not found.' when the API returns 404."""
        mock = MagicMock()
        mock.status_code = 404
        mock.raise_for_status.return_value = None
        mock_get.return_value = mock

        result = get_product(999)

        self.assertEqual(result, "Product not found.")

    @patch("chatbot.tools.requests.get", side_effect=requests_lib.exceptions.ConnectionError)
    def test_connection_error_returns_string(self, _mock_get):
        """get_product returns a descriptive error string on ConnectionError."""
        result = get_product(1)
        self.assertIsInstance(result, str)
        self.assertIn("Error", result)


# ── add_to_cart ───────────────────────────────────────────────────────────────

class TestAddToCart(unittest.TestCase):
    @patch("chatbot.tools.requests.post")
    def test_returns_confirmation_string(self, mock_post):
        """add_to_cart returns a non-empty confirmation string on success."""
        mock_post.return_value = _mock_response(201)

        result = add_to_cart(5, 3)

        self.assertIsInstance(result, str)
        self.assertTrue(len(result) > 0)

    @patch("chatbot.tools.requests.post", side_effect=requests_lib.exceptions.ConnectionError)
    def test_connection_error_returns_string(self, _mock_post):
        """add_to_cart returns a descriptive error string on ConnectionError."""
        result = add_to_cart(5, 1)
        self.assertIsInstance(result, str)
        self.assertIn("Error", result)


# ── update_cart_item ──────────────────────────────────────────────────────────

class TestUpdateCartItem(unittest.TestCase):
    @patch("chatbot.tools.requests.put")
    def test_returns_confirmation_string(self, mock_put):
        """update_cart_item returns a non-empty confirmation string on success."""
        mock_put.return_value = _mock_response(200)

        result = update_cart_item(7, 2)

        self.assertIsInstance(result, str)
        self.assertTrue(len(result) > 0)

    @patch("chatbot.tools.requests.put", side_effect=requests_lib.exceptions.ConnectionError)
    def test_connection_error_returns_string(self, _mock_put):
        """update_cart_item returns a descriptive error string on ConnectionError."""
        result = update_cart_item(7, 2)
        self.assertIsInstance(result, str)
        self.assertIn("Error", result)


# ── remove_cart_item ──────────────────────────────────────────────────────────

class TestRemoveCartItem(unittest.TestCase):
    @patch("chatbot.tools.requests.delete")
    def test_returns_confirmation_string(self, mock_delete):
        """remove_cart_item returns a non-empty confirmation string on success."""
        mock_delete.return_value = _mock_response(200)

        result = remove_cart_item(3)

        self.assertIsInstance(result, str)
        self.assertTrue(len(result) > 0)

    @patch("chatbot.tools.requests.delete", side_effect=requests_lib.exceptions.ConnectionError)
    def test_connection_error_returns_string(self, _mock_delete):
        """remove_cart_item returns a descriptive error string on ConnectionError."""
        result = remove_cart_item(3)
        self.assertIsInstance(result, str)
        self.assertIn("Error", result)


# ── clear_cart ────────────────────────────────────────────────────────────────

class TestClearCart(unittest.TestCase):
    @patch("chatbot.tools.requests.delete")
    def test_returns_confirmation_string(self, mock_delete):
        """clear_cart returns a non-empty confirmation string on success."""
        mock_delete.return_value = _mock_response(200)

        result = clear_cart()

        self.assertIsInstance(result, str)
        self.assertTrue(len(result) > 0)

    @patch("chatbot.tools.requests.delete", side_effect=requests_lib.exceptions.ConnectionError)
    def test_connection_error_returns_string(self, _mock_delete):
        """clear_cart returns a descriptive error string on ConnectionError."""
        result = clear_cart()
        self.assertIsInstance(result, str)
        self.assertIn("Error", result)


# ── post_review ───────────────────────────────────────────────────────────────

class TestPostReview(unittest.TestCase):
    @patch("chatbot.tools.requests.post")
    def test_returns_api_error_message_on_400(self, mock_post):
        """post_review returns the API error field when the server responds 400."""
        mock = MagicMock()
        mock.status_code = 400
        mock.json.return_value = {"error": "Rating must be between 1 and 5."}
        mock.raise_for_status.return_value = None
        mock_post.return_value = mock

        result = post_review(1, "Alice", 6)

        self.assertEqual(result, "Rating must be between 1 and 5.")

    @patch("chatbot.tools.requests.post")
    def test_returns_confirmation_on_success(self, mock_post):
        """post_review returns a confirmation string on 201."""
        mock_post.return_value = _mock_response(201, {"id": 10})

        result = post_review(1, "Bob", 5, "Great!")

        self.assertIsInstance(result, str)
        self.assertTrue(len(result) > 0)

    @patch("chatbot.tools.requests.post", side_effect=requests_lib.exceptions.ConnectionError)
    def test_connection_error_returns_string(self, _mock_post):
        """post_review returns a descriptive error string on ConnectionError."""
        result = post_review(1, "Carol", 4)
        self.assertIsInstance(result, str)
        self.assertIn("Error", result)


if __name__ == "__main__":
    unittest.main()
