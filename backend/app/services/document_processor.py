from sentence_transformers import SentenceTransformer
import faiss
from PyPDF2 import PdfReader
from docx import Document as DocxDocument
import os
import json

DATA_DIR = os.path.abspath(os.path.join(os.getcwd(), "..", "data"))
os.makedirs(DATA_DIR, exist_ok=True)

class DocumentProcessor:
    def __init__(self, model_name="sentence-transformers/all-MiniLM-L6-v2", vector_dim=384):
        self.model = SentenceTransformer(model_name)
        self.index_path = os.path.join(DATA_DIR, "faiss.index")
        self.meta_path = os.path.join(DATA_DIR, "faiss_meta.json")
        self.dim = vector_dim
        if os.path.exists(self.index_path):
            self.index = faiss.read_index(self.index_path)
            with open(self.meta_path, "r") as f:
                self.metadata = json.load(f)
        else:
            self.index = faiss.IndexFlatIP(self.dim)
            self.metadata = []

    def _extract_text(self, path):
        ext = os.path.splitext(path)[1].lower()
        if ext == ".pdf":
            reader = PdfReader(path)
            text = "\n".join(page.extract_text() or "" for page in reader.pages)
            return text
        if ext in (".docx",):
            doc = DocxDocument(path)
            return "\n".join(p.text for p in doc.paragraphs)
        with open(path, "r", encoding="utf-8", errors="ignore") as f:
            return f.read()

    def dynamic_chunking(self, content: str, doc_type: str = "generic", max_chars=1200):
        paragraphs = [p.strip() for p in content.split("\n\n") if p.strip()]
        chunks = []
        cur = ""
        for p in paragraphs:
            if len(cur) + len(p) + 1 <= max_chars:
                cur = (cur + "\n\n" + p).strip()
            else:
                if cur:
                    chunks.append(cur)
                cur = p
        if cur:
            chunks.append(cur)
        return chunks

    def process_documents(self, file_paths: list, job_updater=None):
        batch_size = 32
        for path in file_paths:
            text = self._extract_text(path)
            chunks = self.dynamic_chunking(text)
            for i in range(0, len(chunks), batch_size):
                batch = chunks[i:i+batch_size]
                embeddings = self.model.encode(batch, show_progress_bar=False, convert_to_numpy=True, normalize_embeddings=True)
                self.index.add(embeddings)
                start_id = len(self.metadata)
                for j, chunk_text in enumerate(batch):
                    self.metadata.append({"doc_path": path, "chunk_text": chunk_text, "chunk_idx": i+j})
            if job_updater:
                job_updater(path, "done")
        faiss.write_index(self.index, self.index_path)
        with open(self.meta_path, "w", encoding="utf-8") as f:
            json.dump(self.metadata, f, ensure_ascii=False, indent=2)