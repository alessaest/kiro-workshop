import { useEffect, useState } from 'react'
import { useParams, useNavigate } from 'react-router-dom'
import { getProduct, getReviews, postReview, addToCart } from '../api'
import { useCart } from '../context/CartContext'

export default function ProductPage() {
  const { id } = useParams()
  const navigate = useNavigate()
  const { refreshCart } = useCart()

  const [product, setProduct] = useState(null)
  const [reviews, setReviews] = useState([])
  const [quantity, setQuantity] = useState(1)
  const [added, setAdded] = useState(false)

  const [form, setForm] = useState({ author: '', rating: 5, comment: '' })
  const [submitting, setSubmitting] = useState(false)

  useEffect(() => {
    getProduct(id).then(setProduct)
    getReviews(id).then(setReviews)
  }, [id])

  const handleAddToCart = async () => {
    await addToCart(Number(id), quantity)
    await refreshCart()
    setAdded(true)
    setTimeout(() => setAdded(false), 2000)
  }

  const handleReviewSubmit = async (e) => {
    e.preventDefault()
    if (!form.author.trim()) return
    setSubmitting(true)
    await postReview(id, form)
    const [updatedReviews, updatedProduct] = await Promise.all([getReviews(id), getProduct(id)])
    setReviews(updatedReviews)
    setProduct(updatedProduct)
    setForm({ author: '', rating: 5, comment: '' })
    setSubmitting(false)
  }

  if (!product) return <div className="loading">Loading product...</div>

  const stars = (r) => '★'.repeat(Math.round(r)) + '☆'.repeat(5 - Math.round(r))

  return (
    <div className="page product-page">
      <button className="back-btn" onClick={() => navigate(-1)}>← Back</button>

      <div className="product-detail">
        <div className="product-detail-emoji">{product.emoji}</div>
        <div className="product-detail-info">
          <span className="product-category">{product.category}</span>
          <h1>{product.name}</h1>
          <div className="product-rating">
            <span className="stars">{stars(product.rating)}</span>
            <span className="review-count">{product.rating} ({product.review_count} reviews)</span>
          </div>
          <p className="product-description">{product.description}</p>
          <p className="product-price-large">${product.price.toFixed(2)}</p>

          <div className="add-to-cart-row">
            <label>Qty:</label>
            <input
              type="number" min="1" max="99"
              value={quantity}
              onChange={e => setQuantity(Math.max(1, Number(e.target.value)))}
              className="qty-input"
            />
            <button className={`btn-primary ${added ? 'btn-success' : ''}`} onClick={handleAddToCart}>
              {added ? '✓ Added!' : '🛒 Add to Cart'}
            </button>
          </div>
        </div>
      </div>

      <section className="reviews-section">
        <h2>Customer Reviews ({reviews.length})</h2>

        {reviews.length === 0 && <p className="no-reviews">No reviews yet. Be the first!</p>}

        <div className="reviews-list">
          {reviews.map(r => (
            <div key={r.id} className="review-card">
              <div className="review-header">
                <strong>{r.author}</strong>
                <span className="stars">{stars(r.rating)}</span>
                <span className="review-date">{new Date(r.created_at).toLocaleDateString()}</span>
              </div>
              {r.comment && <p>{r.comment}</p>}
            </div>
          ))}
        </div>

        <div className="review-form-section">
          <h3>Write a Review</h3>
          <form onSubmit={handleReviewSubmit} className="review-form">
            <input
              placeholder="Your name"
              value={form.author}
              onChange={e => setForm({ ...form, author: e.target.value })}
              required
            />
            <div className="rating-select">
              <label>Rating:</label>
              {[5, 4, 3, 2, 1].map(n => (
                <label key={n} className={`star-label ${form.rating >= n ? 'active' : ''}`}>
                  <input type="radio" name="rating" value={n} checked={form.rating === n}
                    onChange={() => setForm({ ...form, rating: n })} />
                  ★
                </label>
              ))}
            </div>
            <textarea
              placeholder="Share your experience (optional)"
              value={form.comment}
              onChange={e => setForm({ ...form, comment: e.target.value })}
              rows={3}
            />
            <button type="submit" className="btn-primary" disabled={submitting}>
              {submitting ? 'Submitting...' : 'Submit Review'}
            </button>
          </form>
        </div>
      </section>
    </div>
  )
}
