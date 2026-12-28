"""Vercel Serverless Function entrypoint for the FoodERP FastAPI backend.

Routes all /api/* requests to the FastAPI app when deployed as a single
full-stack Vercel project (Root Directory set to repository root).
"""

import os
import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
BACKEND_DIR = ROOT_DIR / "backend"
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

# On Vercel, the deployment filesystem is read-only; /tmp is writable.
os.environ.setdefault("DATABASE_URL", "sqlite:////tmp/fooderp.db")

from app.db.base import Base  # noqa: E402
from app.db.session import get_engine  # noqa: E402
from app.main import app  # noqa: E402
from app import models  # noqa: E402, F401
from scripts.seed import seed_database  # noqa: E402


def _bootstrap_ephemeral_db() -> None:
    """Create schema and seed demo data once per serverless cold start."""
    engine = get_engine()
    Base.metadata.create_all(bind=engine)
    seed_database()


if os.environ.get("DATABASE_URL", "").startswith("sqlite:////tmp/"):
    _bootstrap_ephemeral_db()
