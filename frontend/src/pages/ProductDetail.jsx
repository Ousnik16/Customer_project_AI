import { Link, useParams } from "react-router-dom";
import { useEffect, useMemo, useState } from "react";
import {
  Bar,
  BarChart,
  CartesianGrid,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";
import KeywordCloud from "../components/KeywordCloud";
import ReviewItem from "../components/ReviewItem";
import SentimentBadge from "../components/SentimentBadge";
import { useProduct } from "../hooks/useProducts";

const REVIEWS_PER_PAGE = 10;

function ProductDetail() {
  const { productId } = useParams();
  const decodedProductId = productId ? decodeURIComponent(productId) : "";
  const { data, loading, error } = useProduct(decodedProductId);
  const [currentPage, setCurrentPage] = useState(1);

  useEffect(() => {
    setCurrentPage(1);
  }, [decodedProductId]);

  const reviews = data?.reviews ?? [];
  const totalReviewPages = Math.max(1, Math.ceil(reviews.length / REVIEWS_PER_PAGE));
  const paginatedReviews = useMemo(() => {
    const start = (currentPage - 1) * REVIEWS_PER_PAGE;
    const end = start + REVIEWS_PER_PAGE;
    return reviews.slice(start, end);
  }, [currentPage, reviews]);

  if (loading) {
    return <p>Loading product details...</p>;
  }

  if (error) {
    return <p className="error">Error: {error}</p>;
  }

  if (!data) {
    return <p className="error">Product not found.</p>;
  }

  const chartData = [
    { name: "Positive", value: data.sentiment_summary.positive },
    { name: "Negative", value: data.sentiment_summary.negative },
    { name: "Neutral", value: data.sentiment_summary.neutral },
  ];

  const positiveScore =
    data.total_reviews > 0 ? (data.sentiment_summary.positive / data.total_reviews) * 100 : 0;

  return (
    <section>
      <Link className="back-link" to="/">
        ← Back to products
      </Link>

      <div className="detail-header">
        <h2>{data.name}</h2>
        <SentimentBadge sentiment={data.sentiment_summary.overall} />
      </div>

      <p className="muted">{data.description}</p>
      <p>
        Total reviews: <strong>{data.total_reviews}</strong>
      </p>

      <div className="panel">
        <h3>Sentiment Breakdown</h3>
        <p className="muted">
          Positive Score: <strong>{positiveScore.toFixed(2)}%</strong> (Rule: &gt;50% = positive,
          =50% = neutral, &lt;50% = negative)
        </p>
        <div className="chart-wrap">
          <ResponsiveContainer width="100%" height={280}>
            <BarChart data={chartData}>
              <CartesianGrid strokeDasharray="3 3" />
              <XAxis dataKey="name" />
              <YAxis allowDecimals={false} />
              <Tooltip />
              <Bar dataKey="value" fill="var(--color-primary)" />
            </BarChart>
          </ResponsiveContainer>
        </div>
      </div>

      <div className="panel">
        <h3>Top Keywords</h3>
        <KeywordCloud keywords={data.top_keywords} />
      </div>

      <div className="panel">
        <h3>Variant Breakdown</h3>
        {!data.variant_breakdown?.length ? (
          <p className="muted">No variant-level details available.</p>
        ) : (
          <ul className="variant-list">
            {data.variant_breakdown.map((variant) => (
              <li key={variant.source_product_id} className="variant-item">
                <div className="variant-head">
                  <strong>{variant.source_name}</strong>
                  <SentimentBadge sentiment={variant.sentiment_summary.overall} />
                </div>
                <p className="muted">ID: {variant.source_product_id}</p>
                <p className="muted">
                  Positive Score: <strong>
                    {variant.review_count > 0
                      ? ((variant.sentiment_summary.positive / variant.review_count) * 100).toFixed(2)
                      : "0.00"}
                    %
                  </strong>
                </p>
                <div className="summary-row">
                  <span>Reviews: {variant.review_count}</span>
                  <span>👍 {variant.sentiment_summary.positive}</span>
                  <span>👎 {variant.sentiment_summary.negative}</span>
                  <span>😐 {variant.sentiment_summary.neutral}</span>
                </div>
              </li>
            ))}
          </ul>
        )}
      </div>

      <div className="panel">
        <h3>Reviews</h3>
        <ul className="review-list">
          {paginatedReviews.map((review, index) => (
            <ReviewItem
              key={`${data.product_id}-${(currentPage - 1) * REVIEWS_PER_PAGE + index}`}
              review={review}
            />
          ))}
        </ul>
        <div className="pagination-row">
          <button
            type="button"
            className="page-btn"
            onClick={() => setCurrentPage((page) => Math.max(1, page - 1))}
            disabled={currentPage === 1}
          >
            Previous
          </button>
          <span className="muted">
            Page {currentPage} of {totalReviewPages}
          </span>
          <button
            type="button"
            className="page-btn"
            onClick={() => setCurrentPage((page) => Math.min(totalReviewPages, page + 1))}
            disabled={currentPage === totalReviewPages}
          >
            Next
          </button>
        </div>
      </div>
    </section>
  );
}

export default ProductDetail;
