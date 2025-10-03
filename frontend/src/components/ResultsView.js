import React from "react";

export default function ResultsView({result}) {
  if (!result) return null;
  const {from_cache, result: payload} = result;
  return (
    <div>
      <div>Cache: {from_cache ? "HIT" : "MISS"}</div>
      <pre>{JSON.stringify(payload, null, 2)}</pre>
      {payload?.result?.documents && payload.result.documents.map((d, i) => (
        <div key={i} style={{border: "1px solid #ddd", padding: 10, margin: 10}}>
          <div><b>Score:</b> {d.score}</div>
          <div>{d.chunk}</div>
          <div><i>Source: {d.source}</i></div>
        </div>
      ))}
    </div>
  );
}