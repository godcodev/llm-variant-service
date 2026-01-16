from fastapi import FastAPI

from app.api.routes import router as api_router
from app.core.db import Base, engine
from app.models import db_models
from app.core.logging_config import setup_logging


tags_metadata = [
    {
        "name": "health",
        "description": "Health and liveness checks for the service.",
    },
    {
        "name": "generation",
        "description": "Endpoints that generate and validate text variants using LLMs.",
    },
    {
        "name": "requests",
        "description": "Endpoints to inspect previously generated requests and their variants.",
    },
]

setup_logging()

app = FastAPI(
    title="LLM Variant Service",
    version="0.2.0",
    description=(
        "Service that generates multiple short marketing text variants via LLM, "
        "validates them (length, banned words, topic relevance), and persists the results."
    ),
    openapi_tags=tags_metadata,
)


app.include_router(api_router, prefix="/api")


@app.on_event("startup")
def on_startup() -> None:
    Base.metadata.create_all(bind=engine)


@app.get("/", tags=["health"], summary="Root status")
async def root() -> dict:
    return {"message": "LLM Variant Service is running"}