"""Pipeline orchestration: extract -> LLM -> search -> xlsx.

Runs inside a worker thread (see routers/jobs.py). Mutates the Job's state
under its lock so the polling endpoint always sees a consistent snapshot.
"""
from __future__ import annotations

import logging
import traceback

from .jobs import Job
from .services import excel, llm, pdf_extract, search

logger = logging.getLogger(__name__)


def _set(job: Job, **fields) -> None:
    with job._lock:
        for key, value in fields.items():
            setattr(job, key, value)


def run(job: Job) -> None:
    try:
        # 1. Extract text from the PDF.
        _set(job, status="extracting", progress="Extracting text from PDF…")
        text = pdf_extract.extract_text(job.pdf_path)

        # 2. LLM extracts structured materials.
        _set(job, progress="Extracting materials with GLM…")
        materials = llm.extract_materials(text)
        if not materials:
            raise ValueError("No materials could be extracted from the PDF.")
        _set(job, total=len(materials), materials=materials)

        # 3. Web search for price + supplier per material.
        _set(job, status="searching", progress=f"0/{len(materials)} materials")
        for i, material in enumerate(materials):
            info = search.lookup_price(material.name, material.specification)
            material.price = info.get("price") or material.price
            material.supplier = info.get("supplier") or material.supplier
            material.source_url = info.get("source_url") or material.source_url
            _set(
                job,
                materials=list(materials),  # publish updated list
                done_count=i + 1,
                progress=f"{i + 1}/{len(materials)} materials",
            )

        # 4. Build the spreadsheet.
        _set(job, progress="Building spreadsheet…")
        xlsx_bytes = excel.build_xlsx(materials)
        _set(job, status="done", progress=f"{len(materials)} materials", xlsx_bytes=xlsx_bytes)

    except Exception as exc:  # noqa: BLE001 — surface any failure to the client
        logger.error("Pipeline failed for job %s: %s\n%s", job.job_id, exc, traceback.format_exc())
        _set(job, status="error", error=str(exc))
