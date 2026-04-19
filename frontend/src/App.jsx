import { useMemo, useState } from "react";
import axios from "axios";
import InputForm from "./components/InputForm";
import ResponseBox from "./components/ResponseBox";
import DocsList from "./components/DocsList";
import { useDebounce } from "./hooks/useDebounce";

function App() {
  const [query, setQuery] = useState("");
  const [mode, setMode] = useState("strict");
  const [temperature, setTemperature] = useState(0.2);
  const [response, setResponse] = useState("");
  const [documents, setDocuments] = useState([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  const debouncedQuery = useDebounce(query, 350);

  const apiBaseUrl = useMemo(() => {
    return (
      import.meta.env.VITE_API_BASE_URL?.trim() || "http://127.0.0.1:8000"
    );
  }, []);

  const handleModeChange = (nextMode) => {
    setMode(nextMode);
    setTemperature(nextMode === "strict" ? 0.2 : 0.7);
  };

  const handleSubmit = async (event) => {
    event.preventDefault();
    const cleanedQuery = query.trim();
    if (!cleanedQuery) {
      setError("Please enter a customer issue before submitting.");
      return;
    }

    setLoading(true);
    setError("");

    try {
      const { data } = await axios.post(`${apiBaseUrl}/generate-response`, {
        query: cleanedQuery,
        mode,
        temperature,
      });

      setResponse(data.response || "No response generated.");
      setDocuments(Array.isArray(data.documents) ? data.documents : []);
    } catch (err) {
      const apiMessage = err?.response?.data?.detail;
      setError(
        typeof apiMessage === "string"
          ? apiMessage
          : "Unable to generate a response right now. Please try again."
      );
      setResponse("");
      setDocuments([]);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="support-page">
      <div className="bg-orb bg-orb-left" />
      <div className="bg-orb bg-orb-right" />

      <main className="support-shell">
        <section className="hero-block">
          <p className="eyebrow">AI-Assisted Support</p>
          <h1>Customer Support Response Generator</h1>
          <p className="hero-copy">
            Generate policy-grounded responses using BM25 retrieval and OpenAI.
            Pick strict or friendly mode, tune temperature, and review source
            policy snippets before sending replies.
          </p>
        </section>

        <section className="panel-wrap">
          <InputForm
            query={query}
            mode={mode}
            temperature={temperature}
            loading={loading}
            debouncedQuery={debouncedQuery}
            onQueryChange={setQuery}
            onModeChange={handleModeChange}
            onTemperatureChange={setTemperature}
            onSubmit={handleSubmit}
          />
          <ResponseBox response={response} loading={loading} error={error} />
          <DocsList documents={documents} />
        </section>
      </main>
    </div>
  );
}

export default App;
