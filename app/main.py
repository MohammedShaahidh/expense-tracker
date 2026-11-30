from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from app import models  # noqa: F401 - ensures ORM tables are registered on Base.metadata
from app.database import Base, engine
from app.graphql_schema import graphql_router
from app.routers import categories, expenses, summary

FRONTEND_DIR = Path(__file__).resolve().parent.parent / "frontend"

asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    # Create database tables if they don't exist
    Base.metadata.create_all(bind=engine)
    yield

app = FastAPI(title="Expense Tracker API", description="Personal expense tracker backend with REST and GraphQL APIs.",
    version="0.1.0", lifespan=lifespan)

app.include_router(categories.router)
app.include_router(expenses.router)
app.include_router(summary.router)
app.include_router(graphql_router, prefix="/graphql")
app.mount("/static", StaticFiles(directory=FRONTEND_DIR), name="static")


@app.get("/", include_in_schema=False)
def serve_frontend() -> FileResponse:
    """Serve the single-page vanilla JavaScript frontend."""
    return FileResponse(FRONTEND_DIR / "index.html")
