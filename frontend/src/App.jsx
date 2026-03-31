import React, { useMemo, useState } from "react";
import { analyzeVideo } from "./api.js";
import Dashboard from "./components/Dashboard.jsx";

export default function App() {
  const [videoUrl, setVideoUrl] = useState("");
  const [maxComments, setMaxComments] = useState(200);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [result, setResult] = useState(null);

  const canAnalyze = useMemo(() => videoUrl.trim().length > 0 && !loading, [videoUrl, loading]);

  async function onAnalyze() {
    setError("");
    setLoading(true);
    setResult(null);
    try {
      const data = await analyzeVideo(videoUrl, maxComments);
      setResult(data);
    } catch (e) {
      setError(e?.message || "Failed to analyze video.");
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="container">
      <div className="card">
        <h2 style={{ marginTop: 0 }}>YouTube Audience Mood Analyzer</h2>
        <div style={{ marginBottom: 10 }}>
          <div className="metric">Paste a YouTube video URL</div>
          <input
            type="text"
            value={videoUrl}
            placeholder="https://www.youtube.com/watch?v=..."
            onChange={(e) => setVideoUrl(e.target.value)}
          />
        </div>

        <div className="row" style={{ justifyContent: "space-between", marginBottom: 10 }}>
          <div style={{ flex: "1 1 260px" }}>
            <div className="metric">Max comments to analyze (1–200)</div>
            <input
              type="text"
              value={String(maxComments)}
              onChange={(e) => {
                const n = Number(e.target.value);
                if (Number.isFinite(n)) setMaxComments(n);
              }}
            />
          </div>
          <div style={{ flex: "0 0 auto", paddingTop: 18 }}>
            <button disabled={!canAnalyze} onClick={onAnalyze}>
              {loading ? "Analyzing..." : "Analyze"}
            </button>
          </div>
        </div>

        {error ? <div className="error">{error}</div> : null}
      </div>

      <div style={{ height: 16 }} />

      {result ? <Dashboard data={result} /> : null}
    </div>
  );
}

