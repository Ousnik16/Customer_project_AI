function DocsList({ documents }) {
  return (
    <section className="panel">
      <h2>Retrieved Policy Documents</h2>

      {documents.length === 0 ? (
        <p className="muted-note">No documents retrieved yet.</p>
      ) : (
        <ul className="docs-list">
          {documents.map((doc, index) => (
            <li key={`${doc.title}-${index}`} className="doc-item">
              <h3>{doc.title}</h3>
              <p>{doc.content}</p>
            </li>
          ))}
        </ul>
      )}
    </section>
  );
}

export default DocsList;
