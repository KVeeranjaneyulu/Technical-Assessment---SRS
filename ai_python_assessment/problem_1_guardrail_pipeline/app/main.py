from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.api.routes import router
from app.storage.review_queue import ReviewQueueRepository


@asynccontextmanager
async def lifespan(_: FastAPI):
    await ReviewQueueRepository().initialize()
    yield


app = FastAPI(
    title="Self-Healing AI Ingestion Pipeline",
    version="1.0.0",
    lifespan=lifespan,
)
app.include_router(router)
