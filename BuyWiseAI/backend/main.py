
from contextlib import asynccontextmanager
from pathlib import Path
from backend.api.ai import router as ai_router

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles

from backend.api.laptop import router as laptop_router
from backend.api.history import router as history_router
from backend.api.monitoring import router as monitoring_router
from backend.auth.routes import router as auth_router

from backend.database.db import init_db
from backend.scheduler import start_scheduler, stop_scheduler


@asynccontextmanager
async def lifespan(app: FastAPI):

    init_db()
    start_scheduler()

    yield

    stop_scheduler()


app = FastAPI(
    title="BuyWise AI",
    description="Your autonomous AI shopping research assistant",
    version="1.0.0",
    lifespan=lifespan
)


@app.get("/health")
def health_check():
    return {"status": "healthy"}


app.include_router(laptop_router)
app.include_router(history_router)
app.include_router(monitoring_router)
app.include_router(auth_router)
app.include_router(ai_router)


FRONTEND_DIR = Path(__file__).resolve().parent.parent / "frontend"

app.mount(
    "/",
    StaticFiles(directory=FRONTEND_DIR, html=True),
    name="frontend"
)
