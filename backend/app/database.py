import os

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, DeclarativeBase
from sqlalchemy.pool import NullPool

from app.config import settings

# On Vercel each function instance is short-lived and DATABASE_URL points at Neon's
# pooler (PgBouncer), so we don't hold our own pool: open a connection per request
# and let Neon do the pooling. Locally a normal small pool is fine.
if os.environ.get("VERCEL"):
    engine = create_engine(settings.database_url, poolclass=NullPool)
else:
    engine = create_engine(settings.database_url, pool_pre_ping=True, pool_size=5, max_overflow=5)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


class Base(DeclarativeBase):
    pass


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
