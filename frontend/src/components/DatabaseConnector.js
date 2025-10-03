import React, { useState } from "react";

export default function DatabaseConnector({ onConnected }) {
  const [conn, setConn] = useState("");
  const [schema, setSchema] = useState(null);
  const [loading, setLoading] = useState(false);

  async function handleConnect() {
    setLoading(true);
    const res = await fetch("/api/ingest/database", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ connection_string: conn })
    });
    const data = await res.json();
    setLoading(false);
    if (res.ok) {
      setSchema(data.schema);
      onConnected && onConnected();
    } else {
      alert("Connect failed: " + JSON.stringify(data));
    }
  }

  return (
    <div>
      <h3>Database Connector</h3>
      <input value={conn} onChange={e => setConn(e.target.value)} placeholder="postgresql://user:pass@host:5432/db" />
      <button onClick={handleConnect} disabled={loading}>Connect & Analyze</button>
      {schema && <pre style={{ maxHeight: 300, overflow: 'auto' }}>{JSON.stringify(schema, null, 2)}</pre>}
    </div>
  );
}