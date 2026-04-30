from pathlib import Path
from typing import Literal

from fastapi import APIRouter, BackgroundTasks, HTTPException, Query
from fastapi.responses import FileResponse

from app import job_store
from app.models import CreateJobRequest, CreateJobResponse, Job, JobStatus
from app.pipeline.runner import run_pipeline

router = APIRouter(prefix="/api/jobs", tags=["jobs"])


def _api_error(status_code: int, code: str, message: str) -> HTTPException:
    return HTTPException(
        status_code=status_code,
        detail={"code": code, "message": message},
    )


def _is_trusted_artifact_path(job_id: str, artifact_path: Path) -> bool:
    trusted_root = (job_store.JOBS_ROOT / job_id / "artifacts").resolve()
    candidate = artifact_path.resolve(strict=False)
    try:
        candidate.relative_to(trusted_root)
        return True
    except ValueError:
        return False


@router.post("", response_model=CreateJobResponse, status_code=201)
def create_job(request: CreateJobRequest, background_tasks: BackgroundTasks) -> CreateJobResponse:
    try:
        job = job_store.create_job(task=request.task, language=request.language)
        background_tasks.add_task(run_pipeline, job.job_id)
        return CreateJobResponse(job_id=job.job_id, status=job.status)
    except job_store.JobStoreError as exc:
        raise _api_error(500, "JOB_STORE_ERROR", "Job store unavailable") from exc


@router.get("/{job_id}", response_model=Job)
def get_job(job_id: str) -> Job:
    try:
        return job_store.get_job(job_id)
    except job_store.JobNotFoundError as exc:
        raise _api_error(404, "JOB_NOT_FOUND", "Job not found") from exc
    except job_store.JobStoreError as exc:
        raise _api_error(500, "JOB_STORE_ERROR", "Job store unavailable") from exc


@router.get("/{job_id}/download")
def download_report(job_id: str, format: Literal["md", "pdf"] = Query(...)) -> FileResponse:
    try:
        job = job_store.get_job(job_id)
    except job_store.JobNotFoundError as exc:
        raise _api_error(404, "JOB_NOT_FOUND", "Job not found") from exc
    except job_store.JobStoreError as exc:
        raise _api_error(500, "JOB_STORE_ERROR", "Job store unavailable") from exc

    if job.status not in {JobStatus.DONE, JobStatus.PARTIAL_DONE}:
        raise _api_error(409, "JOB_NOT_READY", "Job not finished yet")

    artifact_key = "report_md" if format == "md" else "report_pdf"
    artifact_path = job.artifact_paths.get(artifact_key, "")
    if not artifact_path:
        raise _api_error(500, "EXPORT_FAILED", "Export artifact unavailable")

    file_path = Path(artifact_path)
    if not _is_trusted_artifact_path(job_id, file_path):
        raise _api_error(500, "EXPORT_FAILED", "Export artifact unavailable")
    if not file_path.exists() or not file_path.is_file():
        raise _api_error(500, "EXPORT_FAILED", "Export artifact unavailable")

    media_type = "text/markdown; charset=utf-8" if format == "md" else "application/pdf"
    filename = f"{job_id}.md" if format == "md" else f"{job_id}.pdf"
    return FileResponse(path=file_path, media_type=media_type, filename=filename)
