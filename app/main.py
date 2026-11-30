from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from fastapi import FastAPI
from app import models
from app.database import Base, engine
from app.routers import categories, expenses, summary
from app.graphql_schema import graphql_router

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
app.include_router(graphql_router, prefix="/graphql", tags=["GraphQL"])
