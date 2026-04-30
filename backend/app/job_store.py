import json
from datetime import datetime, timezone
from pathlib import Path
from uuid import uuid4

from pydantic import ValidationError

from app import config
from app.models import Job

JOBS_ROOT: Path = config.JOBS_DIR


class JobStoreError(Exception):
    pass


class JobNotFoundError(Exception):
    pass


def _job_file(job_id: str) -> Path:
    return JOBS_ROOT / job_id / "job.json"


def _write_job_atomic(job_file: Path, content: str) -> None:
    job_file.parent.mkdir(parents=True, exist_ok=True)
    tmp_file = job_file.with_name(f"{job_file.name}.{uuid4().hex}.tmp")
    try:
        tmp_file.write_text(content, encoding="utf-8")
        tmp_file.replace(job_file)
    finally:
        if tmp_file.exists():
            try:
                tmp_file.unlink()
            except OSError:
                pass


def create_job(task: str, language: str) -> Job:
    job_id = f"job_{uuid4().hex[:12]}"
    job = Job.queued(job_id=job_id, task=task, language=language)
    return save_job(job)


def save_job(job: Job) -> Job:
    job.updated_at = datetime.now(timezone.utc)
    try:
        _write_job_atomic(_job_file(job.job_id), job.model_dump_json(indent=2))
        return job
    except OSError as exc:
        raise JobStoreError("Failed to persist job") from exc


def get_job(job_id: str) -> Job:
    job_file = _job_file(job_id)
    if not job_file.exists():
        raise JobNotFoundError(f"Job not found: {job_id}")

    try:
        payload = json.loads(job_file.read_text(encoding="utf-8"))
        return Job.model_validate(payload)
    except (OSError, json.JSONDecodeError, ValidationError) as exc:
        raise JobStoreError(f"Failed to load job: {job_id}") from exc
