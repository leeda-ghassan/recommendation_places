from sqlalchemy import create_engine, MetaData
from sqlalchemy.engine import Engine
from typing import Optional
from utils.config import get_database_url

from sqlalchemy import create_engine, MetaData
from sqlalchemy.engine import Engine
import os

_engine: Engine = None
metadata = MetaData()

def init_engine(url: str = None, *, echo: bool = False) -> Engine:
    global _engine, metadata
    if _engine is None:
        db_url = url or os.environ.get("DATABASE_URL")
        if not db_url:
            raise RuntimeError("DATABASE_URL must be set or pass url to init_engine()")
        _engine = create_engine(db_url, future=True, echo=echo, pool_pre_ping=True)
        metadata.bind = _engine
    return _engine

def get_engine() -> Engine:
    global _engine
    if _engine is None:
        return init_engine()
    return _engine
