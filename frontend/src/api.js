const API_URL = import.meta.env.VITE_API_URL || "http://localhost:8000";

export async function analyzeVideo(videoUrl, maxComments = 200) {
  const res = await fetch(`${API_URL}/api/analyze`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ videoUrl, maxComments }),
  });

  if (!res.ok) {
    let detail = "";
    try {
      const data = await res.json();
      detail = data?.detail || JSON.stringify(data);
    } catch (e) {
      detail = await res.text();
    }
    throw new Error(`Request failed (${res.status}): ${detail}`);
  }

  return res.json();
}

