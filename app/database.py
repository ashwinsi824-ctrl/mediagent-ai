"""
MediAgent AI — Database Configuration

Creates the SQLAlchemy engine, session factory, and declarative Base.
This is the single source of truth for all database connectivity.

Architecture:
    .env → config.py → DATABASE_URL → engine → SessionLocal → get_db()

SQLite is used for local development. PostgreSQL for production.
The switch is controlled entirely by the DATABASE_URL env var.
"""

from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, sessionmaker

from app.config import get_settings

settings = get_settings()

# ── Engine Setup ─────────────────────────────────────────────
# SQLite requires check_same_thread=False to work with FastAPI's
# async request handling (multiple threads can access the same connection).
# This argument is ignored by PostgreSQL — safe to include always.

connect_args = {}
if settings.DATABASE_URL.startswith("sqlite"):
    connect_args["check_same_thread"] = False

engine = create_engine(
    settings.DATABASE_URL,
    connect_args=connect_args,
    # echo=True logs all SQL statements — useful for debugging.
    # Disable in production for performance.
    echo=settings.DEBUG,
)

# ── Session Factory ──────────────────────────────────────────
# Each API request gets its own session via get_db().
# autocommit=False: we control when commits happen.
# autoflush=False: we control when data is flushed to DB.
SessionLocal = sessionmaker(
    bind=engine,
    autocommit=False,
    autoflush=False,
)


# ── Declarative Base ─────────────────────────────────────────
# All ORM models inherit from this Base class.
# SQLAlchemy 2.0 style: use a class instead of declarative_base().
class Base(DeclarativeBase):
    pass


# ── Dependency ───────────────────────────────────────────────
def get_db():
    """
    FastAPI dependency that provides a database session.

    Usage in route handlers:
        @app.get("/example")
        def example(db: Session = Depends(get_db)):
            ...

    The session is automatically closed after the request completes,
    even if an exception occurs (guaranteed by the finally block).
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
