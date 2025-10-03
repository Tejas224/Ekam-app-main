from .schema_discovery import SchemaDiscovery
from .document_processor import DocumentProcessor
from .cache import QueryCache
from ..db import get_engine

class QueryEngine:
    def __init__(self, connection_string: str = None):
        self.connection_string = connection_string
        self.schema = None
        if connection_string:
            self.schema = SchemaDiscovery().analyze_database(connection_string)
            self.engine = get_engine(connection_string)
        else:
            self.engine = None
        self.doc_processor = DocumentProcessor()
        self.cache = QueryCache()

    def classify_query(self, q: str) -> str:
        ql = q.lower()
        doc_terms = ["resume","cv","document","uploaded","mention","find in documents","skills","experience"]
        sql_terms = ["how many","count","average","sum","group","order by","where","select","top","highest","lowest","per","by"]
        if any(t in ql for t in doc_terms) and not any(t in ql for t in sql_terms):
            return "document"
        if any(t in ql for t in sql_terms):
            return "sql"
        return "hybrid"

    def process_query(self, user_query: str, top_k_docs=5):
        # caching
        cached = self.cache.get(user_query)
        if cached:
            return {"from_cache": True, "result": cached}

        q_type = self.classify_query(user_query)
        resp = {"query": user_query, "type": q_type}
        if q_type in ("document", "hybrid"):
            # vector search
            # encode query
            q_emb = self.doc_processor.model.encode([user_query], convert_to_numpy=True, normalize_embeddings=True)
            D, I = self.doc_processor.index.search(q_emb, top_k_docs)
            docs = []
            for idx, score in zip(I[0], D[0]):
                if idx < 0 or idx >= len(self.doc_processor.metadata): continue
                meta = self.doc_processor.metadata[idx]
                docs.append({"score": float(score), "chunk": meta["chunk_text"], "source": meta["doc_path"]})
            resp["documents"] = docs

        if q_type in ("sql", "hybrid") and self.engine and self.schema:
            # naive mapping → generate SQL
            mapper = SchemaDiscovery()
            mapping = mapper.map_natural_language_to_schema(user_query, self.schema, top_k=5)
            # simple heuristic: find table with best matching columns and build simple SELECT
            table_counts = {}
            for m in mapping["mappings"]:
                table_counts[m["table"]] = table_counts.get(m["table"], 0) + m["score"]
            if table_counts:
                best_table = max(table_counts, key=table_counts.get)
                # pick a few columns
                cols = [c["name"] for c in self.schema["tables"][best_table]["columns"]][:6]
                sql = f"SELECT {', '.join(cols)} FROM {best_table} LIMIT 100"
                # execute safely
                try:
                    with self.engine.connect() as conn:
                        rows = [dict(r) for r in conn.execute(text(sql)).fetchall()]
                except Exception as e:
                    rows = []
                    sql_error = str(e)
                resp["sql"] = sql
                resp["rows"] = rows
            else:
                resp["sql"] = None
                resp["rows"] = []
        # cache result
        self.cache.set(user_query, resp)
        return {"from_cache": False, "result": resp}