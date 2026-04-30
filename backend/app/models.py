from datetime import datetime, timezone
from enum import StrEnum

from pydantic import BaseModel, Field


class JobStatus(StrEnum):
    QUEUED = "queued"
    SEARCHING = "searching"
    FETCHING = "fetching"
    SUMMARIZING = "summarizing"
    EXTRACTING = "extracting"
    EXPORTING = "exporting"
    DONE = "done"
    PARTIAL_DONE = "partial_done"
    FAILED = "failed"


class JobError(BaseModel):
    code: str
    message: str


class CreateJobRequest(BaseModel):
    task: str = Field(min_length=1)
    language: str = Field(min_length=1)


class CreateJobResponse(BaseModel):
    job_id: str
    status: JobStatus


class Job(BaseModel):
    job_id: str
    task: str
    language: str
    status: JobStatus
    progress: int = Field(ge=0, le=100)
    message: str = ""
    created_at: datetime
    updated_at: datetime
    error: JobError | None = None
    artifact_paths: dict[str, str] = Field(default_factory=dict)

    @classmethod
    def queued(cls, *, job_id: str, task: str, language: str) -> "Job":
        now = datetime.now(timezone.utc)
        return cls(
            job_id=job_id,
            task=task,
            language=language,
            status=JobStatus.QUEUED,
            progress=0,
            message="",
            created_at=now,
            updated_at=now,
            error=None,
            artifact_paths={},
        )
