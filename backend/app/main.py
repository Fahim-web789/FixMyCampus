"""FastAPI entry point. Run with: uvicorn app.main:app --reload"""
import time
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.exc import OperationalError

from . import models  # noqa: F401  (registers the tables)
from .config import settings
from .database import Base, engine
from .routers import ml, tickets


@asynccontextmanager
async def lifespan(app: FastAPI):
    # The database container may need a few seconds to accept connections.
    for attempt in range(10):
        try:
            Base.metadata.create_all(bind=engine)
            break
        except OperationalError:
            if attempt == 9:
                raise
            time.sleep(2)
    yield


app = FastAPI(title="Ticket API", version="0.1.0", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(tickets.router)
app.include_router(ml.router)


@app.get("/health", tags=["system"])
def health():
    return {"status": "ok"}
