function KeywordCloud({ keywords }) {
  if (!keywords?.length) {
    return <p className="muted">No keywords available.</p>;
  }

  return (
    <div className="keyword-wrap">
      {keywords.map((keyword) => (
        <span key={keyword} className="keyword-tag">
          {keyword}
        </span>
      ))}
    </div>
  );
}

export default KeywordCloud;
