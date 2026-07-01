"""Pydantic models shared across the API and pipeline."""
from __future__ import annotations

from typing import Literal, Optional

from pydantic import BaseModel, Field


class Material(BaseModel):
    name: str = Field(..., description="Material / part name")
    specification: str = Field("", description="Specs, grade, model, size, etc.")
    quantity: float = Field(0.0, description="Quantity as a number")
    unit: str = Field("", description="Unit of measure (pcs, kg, m, ...)")
    price: Optional[str] = Field(None, description="Estimated price (string, currency may vary)")
    supplier: Optional[str] = Field(None, description="Supplier / vendor name")
    source_url: Optional[str] = Field(None, description="URL the price/supplier came from")


JobStatus = Literal["queued", "extracting", "searching", "done", "error"]


class JobSnapshot(BaseModel):
    """Public state of a job, returned by GET /jobs/{id}."""
    job_id: str
    status: JobStatus
    progress: str = ""
    total: int = 0
    done_count: int = 0
    materials: list[Material] = []
    error: Optional[str] = None
