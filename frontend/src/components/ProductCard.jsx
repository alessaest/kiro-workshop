import { Link } from 'react-router-dom'

export default function ProductCard({ product }) {
  const stars = '★'.repeat(Math.round(product.rating)) + '☆'.repeat(5 - Math.round(product.rating))
  return (
    <Link to={`/product/${product.id}`} className="product-card">
      <div className="product-emoji">{product.emoji}</div>
      <div className="product-info">
        <span className="product-category">{product.category}</span>
        <h3>{product.name}</h3>
        <div className="product-rating">
          <span className="stars">{stars}</span>
          <span className="review-count">({product.review_count})</span>
        </div>
        <p className="product-price">${product.price.toFixed(2)}</p>
      </div>
    </Link>
  )
}
