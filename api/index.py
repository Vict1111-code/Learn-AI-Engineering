"""Vercel serverless entry point: exposes the FastAPI app from backend/ under /api."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "backend"))

from app.main import create_app  # noqa: E402

app = create_app()
