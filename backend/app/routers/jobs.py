"""Job endpoints: upload, poll status, download result."""
from __future__ import annotations

import os
import tempfile
import threading

from fastapi import APIRouter, HTTPException, UploadFile, File
from fastapi.responses import Response

from ..jobs import store
from ..pipeline import run as run_pipeline

router = APIRouter()

_MAX_BYTES = 25 * 1024 * 1024  # 25 MB


@router.post("")
async def create_job(file: UploadFile = File(...)) -> dict:
    if not file.filename or not file.filename.lower().endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Only .pdf files are accepted.")

    content = await file.read()
    if len(content) > _MAX_BYTES:
        raise HTTPException(status_code=413, detail="PDF too large (max 25 MB).")
    if not content:
        raise HTTPException(status_code=400, detail="Uploaded file is empty.")

    # Persist the upload to a temp file the worker thread can read.
    tmp_fd, tmp_path = tempfile.mkstemp(suffix=".pdf", prefix="bom_")
    try:
        with os.fdopen(tmp_fd, "wb") as f:
            f.write(content)
    except Exception:
        os.unlink(tmp_path)
        raise

    job = store.create(tmp_path, file.filename)

    worker = threading.Thread(target=run_pipeline, args=(job,), daemon=True)
    worker.start()

    return {"job_id": job.job_id}


@router.get("/{job_id}")
def get_job(job_id: str) -> dict:
    job = store.get(job_id)
    if not job:
        raise HTTPException(status_code=404, detail="Job not found.")
    return job.snapshot().model_dump()


@router.get("/{job_id}/download")
def download_job(job_id: str) -> Response:
    job = store.get(job_id)
    if not job:
        raise HTTPException(status_code=404, detail="Job not found.")
    if job.status != "done" or not job.xlsx_bytes:
        raise HTTPException(status_code=409, detail="Result not ready.")
    safe_name = (job.filename or "bom").rsplit(".", 1)[0]
    return Response(
        content=job.xlsx_bytes,
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        headers={"Content-Disposition": f'attachment; filename="{safe_name}_bom.xlsx"'},
    )
