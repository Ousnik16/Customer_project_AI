function ResponseBox({ response, loading, error }) {
  return (
    <section className="panel">
      <h2>AI Response</h2>

      {loading && <p className="status-note">Generating response...</p>}

      {!loading && error && <p className="error-note">{error}</p>}

      {!loading && !error && !response && (
        <p className="muted-note">
          Your generated answer will appear here after submission.
        </p>
      )}

      {!loading && !error && response && (
        <article className="response-card">
          <p>{response}</p>
        </article>
      )}
    </section>
  );
}

export default ResponseBox;
