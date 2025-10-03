import React, { useState } from "react";

export default function QueryPanel({ onResult }) {
  const [q, setQ] = useState("");
  const [loading, setLoading] = useState(false);

  async function submit() {
    setLoading(true);
    const res = await fetch("/api/query", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ query: q }),
    });
    const data = await res.json();
    setLoading(false);
    onResult && onResult(data);
  }

  return (
    <div>
      <input
        value={q}
        onChange={(e) => setQ(e.target.value)}
        placeholder="e.g. Show me all Python developers in Engineering"
      />
      <button onClick={submit} disabled={loading}>
        Search
      </button>
    </div>
  );
}