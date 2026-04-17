import os
import requests
from strands import tool

SHOPMART_API_BASE = os.environ.get("SHOPMART_API_URL", "http://localhost:4000")


# ── Product Tools ─────────────────────────────────────────────────────────────

@tool
def list_products() -> list:
    """List all products available in the ShopMart store.

    Returns:
        A list of product dicts with id, name, description, price, emoji,
        category, rating, and review_count. Returns an error string on failure.
    """
    try:
        resp = requests.get(f"{SHOPMART_API_BASE}/api/products", timeout=5)
        resp.raise_for_status()
        return resp.json()
    except requests.exceptions.ConnectionError:
        return "Error: could not connect to ShopMart backend."
    except requests.exceptions.Timeout:
        return "Error: ShopMart backend request timed out."
    except requests.exceptions.HTTPError as e:
        return f"Error: {e.response.json().get('error', str(e))}"


@tool
def get_product(product_id: int) -> dict:
    """Get details for a specific product by its ID.

    Args:
        product_id: The integer ID of the product to retrieve.

    Returns:
        A dict with product details (id, name, description, price, emoji,
        category, rating, review_count), or an error string on failure.
    """
    try:
        resp = requests.get(
            f"{SHOPMART_API_BASE}/api/products/{product_id}", timeout=5
        )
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


# ── Cart Tools ────────────────────────────────────────────────────────────────

@tool
def get_cart() -> dict:
    """Get the current shopping cart contents and total price.

    Returns:
        A dict with 'items' (list of cart entries with product details) and
        'total' (float). Returns an error string on failure.
    """
    try:
        resp = requests.get(f"{SHOPMART_API_BASE}/api/cart", timeout=5)
        resp.raise_for_status()
        return resp.json()
    except requests.exceptions.ConnectionError:
        return "Error: could not connect to ShopMart backend."
    except requests.exceptions.Timeout:
        return "Error: ShopMart backend request timed out."
    except requests.exceptions.HTTPError as e:
        return f"Error: {e.response.json().get('error', str(e))}"


@tool
def add_to_cart(product_id: int, quantity: int = 1) -> str:
    """Add a product to the shopping cart.

    Args:
        product_id: The integer ID of the product to add.
        quantity: The number of units to add (default 1).

    Returns:
        A confirmation string on success, or an error string on failure.
    """
    try:
        resp = requests.post(
            f"{SHOPMART_API_BASE}/api/cart",
            json={"product_id": product_id, "quantity": quantity},
            timeout=5,
        )
        resp.raise_for_status()
        return f"Added {quantity} x product #{product_id} to the cart."
    except requests.exceptions.ConnectionError:
        return "Error: could not connect to ShopMart backend."
    except requests.exceptions.Timeout:
        return "Error: ShopMart backend request timed out."
    except requests.exceptions.HTTPError as e:
        return f"Error: {e.response.json().get('error', str(e))}"


@tool
def update_cart_item(cart_item_id: int, quantity: int) -> str:
    """Update the quantity of an item already in the cart.

    Args:
        cart_item_id: The integer ID of the cart item to update.
        quantity: The new quantity (must be >= 1).

    Returns:
        A confirmation string on success, or an error string on failure.
    """
    try:
        resp = requests.put(
            f"{SHOPMART_API_BASE}/api/cart/{cart_item_id}",
            json={"quantity": quantity},
            timeout=5,
        )
        resp.raise_for_status()
        return f"Updated cart item #{cart_item_id} to quantity {quantity}."
    except requests.exceptions.ConnectionError:
        return "Error: could not connect to ShopMart backend."
    except requests.exceptions.Timeout:
        return "Error: ShopMart backend request timed out."
    except requests.exceptions.HTTPError as e:
        return f"Error: {e.response.json().get('error', str(e))}"


@tool
def remove_cart_item(cart_item_id: int) -> str:
    """Remove a specific item from the shopping cart.

    Args:
        cart_item_id: The integer ID of the cart item to remove.

    Returns:
        A confirmation string on success, or an error string on failure.
    """
    try:
        resp = requests.delete(
            f"{SHOPMART_API_BASE}/api/cart/{cart_item_id}", timeout=5
        )
        resp.raise_for_status()
        return f"Removed cart item #{cart_item_id} from the cart."
    except requests.exceptions.ConnectionError:
        return "Error: could not connect to ShopMart backend."
    except requests.exceptions.Timeout:
        return "Error: ShopMart backend request timed out."
    except requests.exceptions.HTTPError as e:
        return f"Error: {e.response.json().get('error', str(e))}"


@tool
def clear_cart() -> str:
    """Remove all items from the shopping cart.

    Returns:
        A confirmation string on success, or an error string on failure.
    """
    try:
        resp = requests.delete(f"{SHOPMART_API_BASE}/api/cart", timeout=5)
        resp.raise_for_status()
        return "Cart cleared successfully."
    except requests.exceptions.ConnectionError:
        return "Error: could not connect to ShopMart backend."
    except requests.exceptions.Timeout:
        return "Error: ShopMart backend request timed out."
    except requests.exceptions.HTTPError as e:
        return f"Error: {e.response.json().get('error', str(e))}"


# ── Review Tools ──────────────────────────────────────────────────────────────

@tool
def get_reviews(product_id: int) -> list:
    """Get all customer reviews for a specific product.

    Args:
        product_id: The integer ID of the product whose reviews to retrieve.

    Returns:
        A list of review dicts (id, author, rating, comment, created_at),
        ordered newest first. Returns an error string on failure.
    """
    try:
        resp = requests.get(
            f"{SHOPMART_API_BASE}/api/products/{product_id}/reviews", timeout=5
        )
        resp.raise_for_status()
        return resp.json()
    except requests.exceptions.ConnectionError:
        return "Error: could not connect to ShopMart backend."
    except requests.exceptions.Timeout:
        return "Error: ShopMart backend request timed out."
    except requests.exceptions.HTTPError as e:
        return f"Error: {e.response.json().get('error', str(e))}"


@tool
def post_review(
    product_id: int, author: str, rating: int, comment: str = ""
) -> str:
    """Submit a customer review for a product.

    Args:
        product_id: The integer ID of the product being reviewed.
        author: The display name of the reviewer.
        rating: A numeric rating from 1 (worst) to 5 (best).
        comment: Optional review text (default empty string).

    Returns:
        A confirmation string with the created review on success, the API
        validation error message on 400, or an error string on failure.
    """
    try:
        resp = requests.post(
            f"{SHOPMART_API_BASE}/api/products/{product_id}/reviews",
            json={"author": author, "rating": rating, "comment": comment},
            timeout=5,
        )
        if resp.status_code == 400:
            return resp.json().get("error", "Validation error.")
        resp.raise_for_status()
        return f"Review submitted for product #{product_id} by {author} (rating: {rating}/5)."
    except requests.exceptions.ConnectionError:
        return "Error: could not connect to ShopMart backend."
    except requests.exceptions.Timeout:
        return "Error: ShopMart backend request timed out."
    except requests.exceptions.HTTPError as e:
        return f"Error: {e.response.json().get('error', str(e))}"
