"""In-memory job store.

No persistence — jobs live only for the lifetime of the server process,
which is intentional for this MVP (no history/database requirement).
"""
from __future__ import annotations

import threading
import uuid
from dataclasses import dataclass, field
from typing import Optional

from .schemas import JobStatus, JobSnapshot, Material


@dataclass
class Job:
    job_id: str
    pdf_path: str
    filename: str
    status: JobStatus = "queued"
    progress: str = ""
    total: int = 0
    done_count: int = 0
    materials: list[Material] = field(default_factory=list)
    error: Optional[str] = None
    xlsx_bytes: Optional[bytes] = None

    _lock: threading.Lock = field(default_factory=threading.Lock)

    def snapshot(self) -> JobSnapshot:
        with self._lock:
            return JobSnapshot(
                job_id=self.job_id,
                status=self.status,
                progress=self.progress,
                total=self.total,
                done_count=self.done_count,
                materials=list(self.materials),
                error=self.error,
            )


class JobStore:
    def __init__(self) -> None:
        self._jobs: dict[str, Job] = {}
        self._lock = threading.Lock()

    def create(self, pdf_path: str, filename: str) -> Job:
        job_id = uuid.uuid4().hex
        job = Job(job_id=job_id, pdf_path=pdf_path, filename=filename)
        with self._lock:
            self._jobs[job_id] = job
        return job

    def get(self, job_id: str) -> Optional[Job]:
        with self._lock:
            return self._jobs.get(job_id)


store = JobStore()
