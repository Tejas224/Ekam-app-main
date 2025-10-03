import React, { useState } from "react";
import DatabaseConnector from "./components/DatabaseConnector";
import DocumentUploader from "./components/DocumentUploader";
import QueryPanel from "./components/QueryPanel";
import ResultsView from "./components/ResultsView";

function App() {
  const [connected, setConnected] = useState(false);
  const [result, setResult] = useState(null);

  const handleConnection = () => {
    setConnected(true);
  };

  const handleResult = (data) => {
    setResult(data);
  };

  return (
    <div>
      <h1>NLP Query Engine</h1>
      <DatabaseConnector onConnected={handleConnection} />
      {connected && <DocumentUploader />}
      {connected && <QueryPanel onResult={handleResult} />}
      <ResultsView result={result} />
    </div>
  );
}

export default App;