function InputForm({
  query,
  mode,
  temperature,
  loading,
  debouncedQuery,
  onQueryChange,
  onModeChange,
  onTemperatureChange,
  onSubmit,
}) {
  return (
    <section className="panel input-panel">
      <h2>Enter Customer Complaint</h2>
      <form onSubmit={onSubmit} className="input-form">
        <label className="label" htmlFor="customer-issue">
          Customer issue
        </label>
        <textarea
          id="customer-issue"
          className="textarea"
          rows={6}
          placeholder="Example: My package is 5 days late and the tracking link is not updating."
          value={query}
          onChange={(event) => onQueryChange(event.target.value)}
          disabled={loading}
        />

        <div className="control-row">
          <div className="control-group">
            <label className="label" htmlFor="mode">
              Response mode
            </label>
            <select
              id="mode"
              className="select"
              value={mode}
              onChange={(event) => onModeChange(event.target.value)}
              disabled={loading}
            >
              <option value="strict">Strict</option>
              <option value="friendly">Friendly</option>
            </select>
          </div>

          <div className="control-group">
            <label className="label" htmlFor="temperature">
              Temperature: {temperature.toFixed(2)}
            </label>
            <input
              id="temperature"
              className="slider"
              type="range"
              min="0"
              max="1"
              step="0.05"
              value={temperature}
              onChange={(event) =>
                onTemperatureChange(Number.parseFloat(event.target.value))
              }
              disabled={loading}
            />
          </div>
        </div>

        <div className="meta-row">
          <span className="muted-note">
            Debounced preview: {debouncedQuery.trim() || "Waiting for input..."}
          </span>
          <button className="submit-btn" type="submit" disabled={loading}>
            {loading ? "Generating..." : "Generate Response"}
          </button>
        </div>
      </form>
    </section>
  );
}

export default InputForm;
