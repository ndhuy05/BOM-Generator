"""FastAPI application entry point."""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from .config import get_settings
from .routers import jobs as jobs_router

settings = get_settings()

app = FastAPI(title="BOM Generator", version="0.1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origin_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/")
def root() -> dict:
    return {"name": "BOM Generator", "status": "ok"}


@app.get("/health")
def health() -> dict:
    return {"ok": True}


app.include_router(jobs_router.router, prefix="/jobs", tags=["jobs"])
