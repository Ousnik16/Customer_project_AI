import { useNavigate } from "react-router-dom";
import SentimentBadge from "./SentimentBadge";

function ProductCard({ product }) {
  const navigate = useNavigate();

  return (
    <article className="card">
      <div className="card-header">
        <h3>{product.name}</h3>
        <SentimentBadge sentiment={product.sentiment_summary.overall} />
      </div>
      <p className="muted">{product.description}</p>
      <p>
        Reviews: <strong>{product.total_reviews}</strong>
      </p>
      <div className="summary-row">
        <span>👍 {product.sentiment_summary.positive}</span>
        <span>👎 {product.sentiment_summary.negative}</span>
        <span>😐 {product.sentiment_summary.neutral}</span>
      </div>
      <button
        type="button"
        className="detail-link detail-btn"
        onClick={() => navigate(`/products/${encodeURIComponent(product.product_id)}`)}
      >
        View details
      </button>
    </article>
  );
}

export default ProductCard;
