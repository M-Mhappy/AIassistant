from __future__ import annotations

from app import job_store
from app.models import JobError, JobStatus
from app.pipeline.content_fetcher import fetch_and_clean
from app.pipeline.query_rewriter import rewrite_queries
from app.pipeline.web_search import search_web


def _save_job(job) -> None:
    job_store.save_job(job)


def _update_job(
    job_id: str,
    *,
    status: JobStatus,
    progress: int,
    message: str,
    artifact_updates: dict[str, str] | None = None,
) -> None:
    job = job_store.get_job(job_id)
    job.status = status
    job.progress = progress
    job.message = message
    if artifact_updates:
        job.artifact_paths.update(artifact_updates)
    _save_job(job)


def run_pipeline(job_id: str) -> None:
    try:
        job = job_store.get_job(job_id)
        queries = rewrite_queries(job.task)
        _update_job(
            job_id,
            status=JobStatus.SEARCHING,
            progress=30,
            message=f"Searching with {len(queries)} queries",
            artifact_updates={
                "pipeline_stage": "searching",
                "pipeline_note": "query rewrite completed",
            },
        )

        search_results = []
        for query in queries:
            search_results.extend(search_web(query))

        _update_job(
            job_id,
            status=JobStatus.FETCHING,
            progress=55,
            message=f"Fetching content from {len(search_results)} results",
            artifact_updates={
                "pipeline_stage": "fetching",
                "search_query_count": str(len(queries)),
                "search_result_count": str(len(search_results)),
            },
        )

        for result in search_results[:3]:
            fetch_and_clean(result.url)

        _update_job(
            job_id,
            status=JobStatus.DONE,
            progress=100,
            message="Pipeline finished successfully",
            artifact_updates={
                "pipeline_stage": "done",
                "pipeline_note": "pipeline completed",
            },
        )
    except (job_store.JobNotFoundError, job_store.JobStoreError):
        return
    except Exception as exc:  # pragma: no cover - defensive fallback
        try:
            job = job_store.get_job(job_id)
            job.status = JobStatus.FAILED
            job.error = JobError(code="PIPELINE_ERROR", message=str(exc))
            job.message = "Pipeline failed"
            _save_job(job)
        except Exception:
            return
