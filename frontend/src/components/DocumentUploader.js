import React, { useState } from "react";

export default function DocumentUploader() {
  const [files, setFiles] = useState([]);
  const [job, setJob] = useState(null);

  async function upload() {
    const fd = new FormData();
    files.forEach(f => fd.append("files", f));
    const res = await fetch("/api/ingest/documents", { method: "POST", body: fd });
    const data = await res.json();
    setJob(data.job_id);
  }

  return (
    <div>
      <h3>Upload Documents</h3>
      <input type="file" multiple onChange={e => setFiles(Array.from(e.target.files))} />
      <button onClick={upload}>Upload</button>
      {job && <div>Job ID: {job}</div>}
    </div>
  );
}