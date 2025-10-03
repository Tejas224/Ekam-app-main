from sqlalchemy import create_engine, MetaData
from sqlalchemy.orm import sessionmaker

ENGINES = {}

def get_engine(connection_string: str):
    if connection_string not in ENGINES:
        engine = create_engine(connection_string, pool_pre_ping=True, pool_size=10, max_overflow=5)
        ENGINES[connection_string] = engine
    return ENGINES[connection_string]