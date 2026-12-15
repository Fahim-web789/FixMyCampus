import asyncio
import time
from contextlib import asynccontextmanager

import httpx
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from .config import settings
from .database import Base, SessionLocal, engine
from .models import Ticket
from .routers import ml, tickets


def _create_tables() -> bool:
    """Retry until Postgres answers. Previously `create_all` ran at import time
    and crashed the container on a cold start."""
    for attempt in range(1, 31):
        try:
            Base.metadata.create_all(bind=engine)
            print("[db] tables ready", flush=True)
            return True
        except Exception as exc:  # noqa: BLE001
            print(f"[db] create_all attempt {attempt} failed: {exc}", flush=True)
            time.sleep(2)
    return False


async def _sync_index() -> None:
    """Push every stored ticket to the ML service.

    This is the fix for "semantic search returns nothing": the ML index lives in
    memory, so a rebuild or restart left it empty while the database still had
    tickets. Now the backend rebuilds the index on every startup.
    """
    for attempt in range(1, 61):
        db = SessionLocal()
        try:
            rows = db.query(Ticket).order_by(Ticket.id).all()
            payload = {
                "tickets": [
                    {
                        "ticket_id": row.id,
                        "text": f"{row.title} {row.description}".strip(),
                        "campus": row.campus,
                        "apartment": row.apartment,
                        "building_no": row.building_no,
                    }
                    for row in rows
                ]
            }
        finally:
            db.close()

        try:
            async with httpx.AsyncClient(timeout=300.0) as client:
                res = await client.post(f"{settings.ML_SERVICE_URL}/reindex", json=payload)
                res.raise_for_status()
            print(f"[index-sync] synced {len(payload['tickets'])} tickets", flush=True)
            return
        except Exception as exc:  # noqa: BLE001
            print(f"[index-sync] attempt {attempt} failed: {exc}", flush=True)
            await asyncio.sleep(5)


@asynccontextmanager
async def lifespan(app: FastAPI):
    if not await asyncio.to_thread(_create_tables):
        print("[db] giving up on schema creation, check DATABASE_URL", flush=True)
    sync_task = asyncio.create_task(_sync_index())
    yield
    sync_task.cancel()


app = FastAPI(title="FixMyCampus Backend", version="1.1.0", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(tickets.router)
app.include_router(ml.router)


@app.get("/")
def root():
    return {"message": "FixMyCampus API running"}


@app.get("/health")
async def health():
    ml_status = "unreachable"
    try:
        async with httpx.AsyncClient(timeout=5.0) as client:
            res = await client.get(f"{settings.ML_SERVICE_URL}/health")
            res.raise_for_status()
            ml_status = res.json().get("status", "unknown")
    except Exception:  # noqa: BLE001
        pass
    return {"status": "ok", "ml_service": ml_status}
