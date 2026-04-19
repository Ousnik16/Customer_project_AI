const CLASS_MAP = {
  positive: "badge badge-positive",
  negative: "badge badge-negative",
  neutral: "badge badge-neutral",
};

function SentimentBadge({ sentiment }) {
  const normalized = (sentiment || "neutral").toLowerCase();
  return <span className={CLASS_MAP[normalized] || CLASS_MAP.neutral}>{normalized}</span>;
}

export default SentimentBadge;
