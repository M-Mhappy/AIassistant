from fastapi import APIRouter, BackgroundTasks, HTTPException

from app import job_store
from app.models import CreateJobRequest, CreateJobResponse, Job
from app.pipeline.runner import run_pipeline

router = APIRouter(prefix="/api/jobs", tags=["jobs"])


def _api_error(status_code: int, code: str, message: str) -> HTTPException:
    return HTTPException(
        status_code=status_code,
        detail={"code": code, "message": message},
    )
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
