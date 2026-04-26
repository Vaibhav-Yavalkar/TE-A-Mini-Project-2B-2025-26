# Exposes:
#   POST /ingest/reddit          — manual trigger (admin only)
#   GET  /ingest/status          — last run summary (admin only)
#
# The scheduler is registered on FastAPI's lifespan so it starts
# automatically when uvicorn starts and stops cleanly on shutdown.

import asyncio
import logging
from contextlib import asynccontextmanager
from datetime import datetime, timezone
from fastapi import APIRouter, Depends, HTTPException
from app.auth.jwt_handler import get_current_user
from app.services.reddit_ingestion import run_reddit_ingestion
import os

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/ingest", tags=["Ingestion"])

INTERVAL_MINUTES = int(os.getenv("REDDIT_INTERVAL_MINUTES", "15"))

# ── In-memory last-run record ─────────────────────────────────────────────────
# Simple dict — no need for a DB collection for this.
_last_run: dict = {
    "ran_at":    None,
    "summary":   None,
    "running":   False,
}

# ── Scheduler loop ────────────────────────────────────────────────────────────
async def _scheduler_loop():
    """
    Background coroutine — runs ingestion every INTERVAL_MINUTES minutes.
    Registered on app startup via lifespan (see main.py).
    """
    logger.info(f"Reddit ingestion scheduler started — interval: {INTERVAL_MINUTES}m")
    while True:
        await asyncio.sleep(INTERVAL_MINUTES * 60)
        await _run_and_record()

async def _run_and_record():
    if _last_run["running"]:
        logger.info("Ingestion already running — skipping.")
        return
    _last_run["running"] = True
    try:
        summary = await run_reddit_ingestion()
        _last_run["summary"] = summary
        _last_run["ran_at"]  = datetime.now(timezone.utc).isoformat()
    except Exception as e:
        logger.error(f"Ingestion error: {e}")
        _last_run["summary"] = {"error": str(e)}
    finally:
        _last_run["running"] = False

# ── Lifespan hook (import and use in main.py) ─────────────────────────────────
@asynccontextmanager
async def ingestion_lifespan(app):
    """
    Usage in main.py:
        from app.routes.ingestion_routes import ingestion_lifespan
        app = FastAPI(lifespan=ingestion_lifespan)
    """
    task = asyncio.create_task(_scheduler_loop())
    yield
    task.cancel()
    try:
        await task
    except asyncio.CancelledError:
        pass

# ── Manual trigger — admin only ───────────────────────────────────────────────
@router.post("/reddit")
async def trigger_reddit_ingestion(
    current_user: dict = Depends(get_current_user),
):
    if current_user.get("role") != "admin":
        raise HTTPException(status_code=403, detail="Admin only.")

    if _last_run["running"]:
        raise HTTPException(status_code=409, detail="Ingestion already running.")

    # Run in background so the request returns immediately
    asyncio.create_task(_run_and_record())
    return {"message": "Reddit ingestion started in background."}

# ── Status endpoint ───────────────────────────────────────────────────────────
@router.get("/status")
def ingestion_status(current_user: dict = Depends(get_current_user)):
    if current_user.get("role") != "admin":
        raise HTTPException(status_code=403, detail="Admin only.")
    return {
        "running":  _last_run["running"],
        "last_ran": _last_run["ran_at"],
        "summary":  _last_run["summary"],
        "interval_minutes": INTERVAL_MINUTES,
        "subreddits": os.getenv("REDDIT_SUBREDDITS", "pune,mumbai"),
    }