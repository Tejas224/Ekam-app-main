from sqlalchemy import inspect, text
from sqlalchemy.exc import SQLAlchemyError
from ..db import get_engine
from rapidfuzz import fuzz, process

class SchemaDiscovery:
    def analyze_database(self, connection_string: str) -> dict:
        engine = get_engine(connection_string)
        inspector = inspect(engine)
        schema = {"tables": {}}
        try:
            tables = inspector.get_table_names()
        except SQLAlchemyError as e:
            raise RuntimeError(f"Failed to reflect DB: {e}")

        for t in tables:
            cols = inspector.get_columns(t)
            pk = inspector.get_pk_constraint(t) or {}
            fks = inspector.get_foreign_keys(t) or []
            sample = []
            with engine.connect() as conn:
                try:
                    r = conn.execute(text(f"SELECT * FROM {t} LIMIT 5"))
                    sample = [dict(row) for row in r.fetchall()]
                except Exception:
                    sample = []
            schema["tables"][t] = {
                "columns": [{ "name": c["name"], "type": str(c["type"]) } for c in cols],
                "primary_key": pk.get("constrained_columns", []),
                "foreign_keys": fks,
                "sample": sample
            }
        return schema

    def map_natural_language_to_schema(self, query: str, schema: dict, top_k=3) -> dict:
        candidates = []
        for t, meta in schema.get("tables", {}).items():
            for c in meta["columns"]:
                candidates.append({"table": t, "column": c["name"], "fullname": f"{t}.{c['name']}"})
        matches = process.extract(query, [c["column"] for c in candidates],
                                  scorer=fuzz.WRatio, limit=top_k)
        mapped = []
        for m in matches:
            matched_col = candidates[m[2]]
            mapped.append({"table": matched_col["table"], "column": matched_col["column"], "score": m[1]})
        return {"query": query, "mappings": mapped}