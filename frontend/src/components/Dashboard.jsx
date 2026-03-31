import React from "react";
import {
  PieChart,
  Pie,
  Cell,
  ResponsiveContainer,
  Tooltip,
  BarChart,
  Bar,
  XAxis,
  YAxis,
} from "recharts";

const COLORS = {
  positive: "#1aa36f",
  neutral: "#7b7f8c",
  negative: "#d64545",
};

function SentimentDistribution({ sentiments }) {
  const data = [
    { name: "Positive", key: "positive", value: sentiments?.positive?.percent ?? 0 },
    { name: "Neutral", key: "neutral", value: sentiments?.neutral?.percent ?? 0 },
    { name: "Negative", key: "negative", value: sentiments?.negative?.percent ?? 0 },
  ];

  return (
    <div className="card" style={{ flex: "1 1 420px" }}>
      <h3 style={{ marginTop: 0 }}>Sentiment Distribution</h3>
      <div style={{ width: "100%", height: 260 }}>
        <ResponsiveContainer>
          <PieChart>
            <Tooltip />
            <Pie data={data} dataKey="value" nameKey="name" outerRadius={90} label>
              {data.map((d) => (
                <Cell key={d.key} fill={COLORS[d.key]} />
              ))}
            </Pie>
          </PieChart>
        </ResponsiveContainer>
      </div>
      <div style={{ marginTop: 14, width: "100%", height: 180 }}>
        <ResponsiveContainer>
          <BarChart data={data} margin={{ left: 0, right: 0 }}>
            <XAxis dataKey="name" />
            <YAxis tickFormatter={(v) => `${v}%`} />
            <Tooltip />
            <Bar dataKey="value" isAnimationActive={false} fill="#2b6df6" />
          </BarChart>
        </ResponsiveContainer>
      </div>
    </div>
  );
}

export default function Dashboard({ data }) {
  const video = data?.video || {};
  const sentiments = data?.sentiments || {};
  const keywords = data?.keywords || [];
  const sampleComments = data?.sampleComments || [];

  const mood = Number(data?.moodScore ?? 0);
  const moodLabel =
    mood >= 0.15 ? "Overall Positive Mood" : mood <= -0.15 ? "Overall Negative Mood" : "Mixed / Neutral Mood";

  return (
    <div style={{ marginTop: 18 }} className="row">
      <div className="card" style={{ flex: "1 1 360px" }}>
        <div className="videoBox">
          {video.thumbnailUrl ? <img className="thumb" src={video.thumbnailUrl} alt="Video thumbnail" /> : null}
          <div>
            <div className="title">{video.title || "Video"}</div>
            <div className="metric" style={{ marginTop: 6 }}>
              {video.channelTitle ? `Channel: ${video.channelTitle}` : " "}
            </div>
            <div className="metric">Video ID: {video.videoId || ""}</div>
          </div>
        </div>

        <div style={{ height: 16 }} />
        <div className="metric">{moodLabel}</div>
        <div className="moodScore">{mood.toFixed(3)}</div>
        <div className="metric">
          Mood score ranges from `-1` (negative) to `+1` (positive), based on VADER compound polarity.
        </div>
      </div>

      <SentimentDistribution sentiments={sentiments} />

      <div className="card" style={{ flex: "1 1 420px" }}>
        <h3 style={{ marginTop: 0 }}>Common Keywords</h3>
        {keywords.length ? (
          <div className="chipRow">
            {keywords.slice(0, 15).map((k) => (
              <span key={k.word} className="chip">
                {k.word} ({k.count})
              </span>
            ))}
          </div>
        ) : (
          <div className="metric">No keywords found.</div>
        )}

        <div style={{ height: 16 }} />
        <h3 style={{ marginTop: 0 }}>Example Comments</h3>
        {sampleComments.length ? (
          <ul className="list">
            {sampleComments.map((c, idx) => (
              <li key={`${idx}-${c.text.slice(0, 12)}`} style={{ marginBottom: 10 }}>
                <div className="metric">
                  Sentiment: <b style={{ color: COLORS[c.sentiment] || "#111" }}>{c.sentiment}</b>
                </div>
                <div style={{ whiteSpace: "pre-wrap" }}>{c.text}</div>
              </li>
            ))}
          </ul>
        ) : (
          <div className="metric">No sample comments.</div>
        )}
      </div>
    </div>
  );
}

