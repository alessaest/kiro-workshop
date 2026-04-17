import { useEffect, useState, useCallback } from 'react'
import { Link } from 'react-router-dom'
import { getCart, updateCartItem, deleteCartItem, clearCart } from '../api'
import { useCart } from '../context/CartContext'

export default function CartPage() {
  const [cart, setCart] = useState({ items: [], total: 0 })
  const [loading, setLoading] = useState(true)
  const { refreshCart } = useCart()

  const loadCart = useCallback(async () => {
    const data = await getCart()
    setCart(data)
    setLoading(false)
  }, [])

  useEffect(() => { loadCart() }, [loadCart])

  const handleQtyChange = async (itemId, qty) => {
    if (qty < 1) return
    await updateCartItem(itemId, qty)
    await loadCart()
    await refreshCart()
  }

  const handleDelete = async (itemId) => {
    await deleteCartItem(itemId)
    await loadCart()
    await refreshCart()
  }

  const handleClear = async () => {
    if (!window.confirm('Clear entire cart?')) return
    await clearCart()
    await loadCart()
    await refreshCart()
  }

  if (loading) return <div className="loading">Loading cart...</div>

  if (cart.items.length === 0) {
    return (
      <div className="page cart-empty">
        <div className="empty-icon">🛒</div>
        <h2>Your cart is empty</h2>
        <p>Looks like you haven't added anything yet.</p>
        <Link to="/" className="btn-primary">Browse Products</Link>
      </div>
    )
  }

  return (
    <div className="page">
      <h1>Shopping Cart</h1>

      <div className="cart-layout">
        <div className="cart-items">
          {cart.items.map(item => (
            <div key={item.id} className="cart-item">
              <span className="cart-item-emoji">{item.emoji}</span>
              <div className="cart-item-details">
                <Link to={`/product/${item.product_id}`} className="cart-item-name">{item.name}</Link>
                <span className="cart-item-price">${item.price.toFixed(2)} each</span>
              </div>
              <div className="cart-item-controls">
                <button className="qty-btn" onClick={() => handleQtyChange(item.id, item.quantity - 1)}>−</button>
                <input
                  type="number" min="1" max="99"
                  value={item.quantity}
                  onChange={e => handleQtyChange(item.id, Number(e.target.value))}
                  className="qty-input"
                />
                <button className="qty-btn" onClick={() => handleQtyChange(item.id, item.quantity + 1)}>+</button>
              </div>
              <span className="cart-item-subtotal">${(item.price * item.quantity).toFixed(2)}</span>
              <button className="btn-delete" onClick={() => handleDelete(item.id)} title="Remove item">🗑️</button>
            </div>
          ))}
        </div>

        <div className="cart-summary">
          <h2>Order Summary</h2>
          <div className="summary-row">
            <span>Items ({cart.items.reduce((s, i) => s + i.quantity, 0)})</span>
            <span>${cart.total.toFixed(2)}</span>
          </div>
          <div className="summary-row summary-total">
            <strong>Total</strong>
            <strong>${cart.total.toFixed(2)}</strong>
          </div>
          <button className="btn-primary btn-checkout">Proceed to Checkout</button>
          <button className="btn-secondary" onClick={handleClear}>Clear Cart</button>
          <Link to="/" className="btn-link">← Continue Shopping</Link>
        </div>
      </div>
    </div>
  )
}
