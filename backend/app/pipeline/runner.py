from __future__ import annotations

import json

from app import job_store
from app.logger import logger
from app.models import JobError, JobStatus
from app.pipeline.content_fetcher import fetch_and_clean
from app.pipeline.field_extractor import normalize_item
from app.pipeline.query_rewriter import rewrite_queries
from app.report_builder import build_report_markdown, report_file_paths, save_report_files
from app.pipeline.summarizer import summarize_texts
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
    logger.info(
        "job=%s stage=%s progress=%s message=%s",
        job_id,
        status.value,
        progress,
        message,
    )


def _tracked_artifacts(job_id: str, stage: str, extra: dict[str, str] | None = None) -> dict[str, str]:
    job = job_store.get_job(job_id)
    history = job.artifact_paths.get("pipeline_history", "")
    steps = [item for item in history.split(">") if item]
    steps.append(stage)
    payload = {
        "pipeline_stage": stage,
        "pipeline_history": ">".join(steps),
    }
    if extra:
        payload.update(extra)
    return payload


def _persist_pipeline_artifacts(job_id: str, summary: str, extracted_items: list[dict]) -> dict[str, str]:
    artifact_dir = job_store.JOBS_ROOT / job_id / "artifacts"
    artifact_dir.mkdir(parents=True, exist_ok=True)

    summary_file = artifact_dir / "summary.txt"
    extracted_file = artifact_dir / "extracted_items.json"
    extracted_json = json.dumps(extracted_items, ensure_ascii=False, indent=2)

    summary_file.write_text(summary, encoding="utf-8")
    extracted_file.write_text(extracted_json, encoding="utf-8")

    return {
        "summary_text": summary,
        "extracted_items_json": extracted_json,
        "summary_artifact_path": str(summary_file),
        "extracted_artifact_path": str(extracted_file),
    }


def _mark_partial_export_failure(
    job_id: str,
    *,
    message: str,
    artifact_updates: dict[str, str],
) -> None:
    job = job_store.get_job(job_id)
    job.status = JobStatus.PARTIAL_DONE
    job.progress = 100
    job.message = "Pipeline finished with export warnings"
    job.error = JobError(code="EXPORT_FAILED", message=message)
    job.artifact_paths.update(artifact_updates)
    _save_job(job)
    logger.warning(
        "job=%s stage=partial_done error_code=EXPORT_FAILED message=%s",
        job_id,
        message,
    )


def run_pipeline(job_id: str) -> None:
    logger.info("job=%s stage=pipeline_start", job_id)
    try:
        job = job_store.get_job(job_id)
        queries = rewrite_queries(job.task)
        logger.info("job=%s stage=query_rewrite query_count=%s", job_id, len(queries))
        _update_job(
            job_id,
            status=JobStatus.SEARCHING,
            progress=30,
            message=f"Searching with {len(queries)} queries",
            artifact_updates=_tracked_artifacts(
                job_id,
                "searching",
                {
                    "pipeline_note": "query rewrite completed",
                },
            ),
        )

        search_results = []
        for query in queries:
            search_results.extend(search_web(query))
        logger.info(
            "job=%s stage=web_search result_count=%s",
            job_id,
            len(search_results),
        )

        _update_job(
            job_id,
            status=JobStatus.FETCHING,
            progress=55,
            message=f"Fetching content from {len(search_results)} results",
            artifact_updates=_tracked_artifacts(
                job_id,
                "fetching",
                {
                    "search_query_count": str(len(queries)),
                    "search_result_count": str(len(search_results)),
                },
            ),
        )

        fetched_contents = []
        for result in search_results[:3]:
            fetched_contents.append(fetch_and_clean(result.url))
        readable_contents = [content for content in fetched_contents if content.text.strip()]
        failed_fetch_count = len(fetched_contents) - len(readable_contents)
        logger.info(
            "job=%s stage=content_fetch fetched_count=%s readable_count=%s failed_count=%s",
            job_id,
            len(fetched_contents),
            len(readable_contents),
            failed_fetch_count,
        )

        _update_job(
            job_id,
            status=JobStatus.SUMMARIZING,
            progress=75,
            message=f"Summarizing {len(fetched_contents)} fetched documents",
            artifact_updates=_tracked_artifacts(
                job_id,
                "summarizing",
                {
                    "fetched_doc_count": str(len(readable_contents)),
                    "fetch_failed_count": str(failed_fetch_count),
                },
            ),
        )

        valid_input_texts = [content.text for content in readable_contents]
        summary = summarize_texts(valid_input_texts)
        logger.info(
            "job=%s stage=summarize valid_input_count=%s",
            job_id,
            len(valid_input_texts),
        )

        _update_job(
            job_id,
            status=JobStatus.EXTRACTING,
            progress=90,
            message="Extracting structured fields",
            artifact_updates=_tracked_artifacts(
                job_id,
                "extracting",
                {
                    "summary_count": str(len(valid_input_texts)),
                },
            ),
        )

        extracted_items = []
        for content in readable_contents:
            extracted_items.append(
                normalize_item(
                    {
                        "title": content.title,
                        "source_url": content.url,
                        "publish_time": "",
                        "core_points": summary.splitlines()[1:3] if summary else [],
                        "key_facts": [content.text],
                        "conclusion": "Generated from fetched source.",
                        "evidence_snippets": [content.text],
                        "confidence": 0.5,
                    }
                )
            )
        logger.info(
            "job=%s stage=extract extracted_item_count=%s",
            job_id,
            len(extracted_items),
        )

        persisted_artifacts = _persist_pipeline_artifacts(job_id, summary, extracted_items)
        _update_job(
            job_id,
            status=JobStatus.EXPORTING,
            progress=95,
            message="Exporting report artifacts",
            artifact_updates=_tracked_artifacts(job_id, "exporting"),
        )
        report_markdown = build_report_markdown(
            job_id=job_id,
            task=job.task,
            language=job.language,
            summary=summary,
            extracted_items=extracted_items,
        )
        report_md_path, _ = report_file_paths(job_id)
        try:
            exported_artifacts = save_report_files(job_id, report_markdown)
        except Exception as export_exc:
            partial_artifacts = {
                **persisted_artifacts,
                **_tracked_artifacts(
                    job_id,
                    "partial_done",
                    {
                        "pipeline_note": "pipeline completed with export warnings",
                        "extracted_item_count": str(len(extracted_items)),
                    },
                ),
            }
            if report_md_path.exists() and report_md_path.is_file():
                partial_artifacts["report_md"] = str(report_md_path)

            _mark_partial_export_failure(
                job_id,
                message=str(export_exc),
                artifact_updates=partial_artifacts,
            )
            return
        logger.info("job=%s stage=export report_formats=md,pdf", job_id)

        _update_job(
            job_id,
            status=JobStatus.DONE,
            progress=100,
            message="Pipeline finished successfully",
            artifact_updates=_tracked_artifacts(
                job_id,
                "done",
                {
                    "pipeline_note": "pipeline completed",
                    "extracted_item_count": str(len(extracted_items)),
                    **persisted_artifacts,
                    **exported_artifacts,
                },
            ),
        )
    except (job_store.JobNotFoundError, job_store.JobStoreError):
        logger.warning("job=%s stage=pipeline_skip reason=job_unavailable", job_id)
        return
    except Exception as exc:  # pragma: no cover - defensive fallback
        try:
            job = job_store.get_job(job_id)
            job.status = JobStatus.FAILED
            job.error = JobError(code="PIPELINE_ERROR", message=str(exc))
            job.message = "Pipeline failed"
            _save_job(job)
            logger.exception("job=%s stage=pipeline_failed error=%s", job_id, exc)
        except Exception:
            logger.exception("job=%s stage=pipeline_failed_unpersisted", job_id)
            return
