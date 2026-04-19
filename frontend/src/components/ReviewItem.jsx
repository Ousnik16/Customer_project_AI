import SentimentBadge from "./SentimentBadge";

function ReviewItem({ review }) {
  const baseScore = Math.max(0, Math.min(100, ((review.score + 1) / 2) * 100));
  let positiveScore = baseScore;

  if (review.sentiment === "neutral") {
    positiveScore = 50;
  } else if (review.sentiment === "positive" && positiveScore <= 50) {
    positiveScore = 50.01;
  } else if (review.sentiment === "negative" && positiveScore >= 50) {
    positiveScore = 49.99;
  }

  const criteriaSentiment = review.sentiment;

  return (
    <li className="review-item">
      <div className="review-head">
        <SentimentBadge sentiment={criteriaSentiment} />
        <span className="score">positive score: {positiveScore.toFixed(2)}%</span>
      </div>
      <p>{review.text}</p>
    </li>
  );
}

export default ReviewItem;
