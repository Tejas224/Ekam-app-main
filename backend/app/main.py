from fastapi import FastAPI, UploadFile, File, BackgroundTasks, HTTPException
from app.services.schema_discovery import SchemaDiscovery
from app.services.document_processor import DocumentProcessor
from app.services.query_engine import QueryEngine
import uuid, os, shutil
from typing import List

app = FastAPI()
UPLOAD_DIR = os.path.abspath(os.path.join(os.getcwd(), "..", "data", "uploads"))
os.makedirs(UPLOAD_DIR, exist_ok=True)

# Application state
app.state.query_engine = None
app.state.ingest_jobs = {}

@app.post("/api/ingest/database")
async def connect_database(payload: dict):
    # payload: {"connection_string": "..."}
    conn = payload.get("connection_string")
    if not conn:
        raise HTTPException(status_code=400, detail="provide connection_string")
    # analyze schema and create QueryEngine
    sd = SchemaDiscovery()
    schema = sd.analyze_database(conn)
    app.state.query_engine = QueryEngine(connection_string=conn)
    return {"status": "connected", "schema": schema}

@app.post("/api/ingest/documents")
async def upload_documents(background_tasks: BackgroundTasks, files: List[UploadFile] = File(...)):
    job_id = str(uuid.uuid4())
    saved_paths = []
    for f in files:
        dest = os.path.join(UPLOAD_DIR, f.filename)
        with open(dest, "wb") as out:
            shutil.copyfileobj(f.file, out)
        saved_paths.append(dest)
    # background processing
    def job_updater(path, state):
        app.state.ingest_jobs.setdefault(job_id, {"total": len(saved_paths), "processed": 0})
        app.state.ingest_jobs[job_id]["processed"] += 1

    dp = DocumentProcessor()
    background_tasks.add_task(dp.process_documents, saved_paths, job_updater)
    app.state.ingest_jobs[job_id] = {"total": len(saved_paths), "processed": 0}
    return {"job_id": job_id}

@app.get("/api/ingest/status/{job_id}")
async def get_status(job_id: str):
    j = app.state.ingest_jobs.get(job_id)
    if not j:
        raise HTTPException(404, "job not found")
    return j

@app.post("/api/query")
async def process_query(payload: dict):
    query = payload.get("query")
    if not query:
        raise HTTPException(400, "query missing")
    if not app.state.query_engine:
        return {"error": "no database connected yet (call /api/ingest/database first)"}
    out = app.state.query_engine.process_query(query)
    return out