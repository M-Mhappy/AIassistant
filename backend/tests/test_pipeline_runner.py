from pathlib import Path
import inspect
import json

import httpx
from fastapi.testclient import TestClient

from app import job_store
from app.api import jobs as jobs_api
from app.main import app
from app.models import CreateJobRequest, JobStatus
import app.pipeline.runner as runner_module
from app.pipeline.content_fetcher import fetch_and_clean
from app.pipeline.content_fetcher import FetchedContent
from app.pipeline.query_rewriter import rewrite_queries
from app.pipeline.runner import run_pipeline
from app.pipeline.web_search import SearchResult, search_web


def _set_jobs_root(monkeypatch, tmp_path: Path) -> Path:
    jobs_root = tmp_path / "jobs"
    jobs_root.mkdir(parents=True, exist_ok=True)
    monkeypatch.setattr("app.job_store.JOBS_ROOT", jobs_root)
    return jobs_root


def _disable_real_fetch(monkeypatch) -> None:
    def fake_fetch(url: str) -> FetchedContent:
        return FetchedContent(
            url=url,
            title=f"Fetched {url}",
            text="Readable article content for pipeline tests.",
        )

    monkeypatch.setattr("app.pipeline.runner.fetch_and_clean", fake_fetch)


def _disable_real_search(monkeypatch) -> None:
    def fake_search(query: str) -> list[SearchResult]:
        return [
            SearchResult(
                title="result",
                url=f"https://example.com/{query.replace(' ', '-')}",
                snippet="snippet",
                query_source=query,
            )
        ]

    monkeypatch.setattr("app.pipeline.runner.search_web", fake_search)


def test_rewrite_queries_returns_at_least_three_queries() -> None:
    queries = rewrite_queries("LLM evaluation checklist")
    assert len(queries) >= 3
    assert all(isinstance(query, str) and query.strip() for query in queries)


def test_search_web_returns_mock_result_with_query_source(monkeypatch) -> None:
    monkeypatch.setattr("app.pipeline.web_search.config.SERPER_API_KEY", "")
    results = search_web("python fastapi backgroundtasks")
    assert results
    first = results[0]
    assert isinstance(first, SearchResult)
    assert first.title
    assert first.url.startswith("http")
    assert first.snippet
    assert first.query_source == "python fastapi backgroundtasks"


def test_fetch_and_clean_returns_minimal_content_object() -> None:
    def handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(
            200,
            text="<html><title>Example Post</title><article>Readable article content for testing.</article></html>",
        )

    client = httpx.Client(transport=httpx.MockTransport(handler))
    content = fetch_and_clean("https://example.com/post", client=client)
    assert content.url == "https://example.com/post"
    assert content.title
    assert content.text


def test_run_pipeline_finishes_with_done_and_progress_100(monkeypatch, tmp_path: Path) -> None:
    _set_jobs_root(monkeypatch, tmp_path)
    _disable_real_fetch(monkeypatch)
    _disable_real_search(monkeypatch)
    job = job_store.create_job(task="build ai research assistant", language="zh-CN")

    def fake_rewrite(task: str) -> list[str]:
        return [f"{task} query a", f"{task} query b", f"{task} query c"]

    monkeypatch.setattr("app.pipeline.runner.rewrite_queries", fake_rewrite)

    run_pipeline(job.job_id)

    updated = job_store.get_job(job.job_id)
    assert updated.status == JobStatus.DONE
    assert updated.progress == 100
    assert updated.artifact_paths["pipeline_stage"] == "done"
    assert "pipeline_note" in updated.artifact_paths


def test_run_pipeline_downgrades_to_partial_done_when_pdf_export_fails(
    monkeypatch, tmp_path: Path
) -> None:
    jobs_root = _set_jobs_root(monkeypatch, tmp_path)
    _disable_real_fetch(monkeypatch)
    _disable_real_search(monkeypatch)
    job = job_store.create_job(task="build ai research assistant", language="zh-CN")

    def fake_rewrite(task: str) -> list[str]:
        return [f"{task} query a"]

    def fake_save_report_files(job_id: str, report_markdown: str) -> dict[str, str]:
        artifact_dir = jobs_root / job_id / "artifacts"
        artifact_dir.mkdir(parents=True, exist_ok=True)
        report_md = artifact_dir / "report.md"
        report_md.write_text(report_markdown, encoding="utf-8")
        raise RuntimeError("pdf export failed")

    monkeypatch.setattr("app.pipeline.runner.rewrite_queries", fake_rewrite)
    monkeypatch.setattr("app.pipeline.runner.save_report_files", fake_save_report_files)

    run_pipeline(job.job_id)
    updated = job_store.get_job(job.job_id)

    assert updated.status == JobStatus.PARTIAL_DONE
    assert updated.error is not None
    assert updated.error.code == "EXPORT_FAILED"
    assert "report_md" in updated.artifact_paths
    assert "report_pdf" not in updated.artifact_paths


def test_run_pipeline_does_not_use_job_store_private_writers(monkeypatch, tmp_path: Path) -> None:
    _set_jobs_root(monkeypatch, tmp_path)
    _disable_real_fetch(monkeypatch)
    _disable_real_search(monkeypatch)
    job = job_store.create_job(task="private api check", language="zh-CN")
    run_pipeline(job.job_id)
    updated = job_store.get_job(job.job_id)
    assert updated.status == JobStatus.DONE
    source = inspect.getsource(runner_module)
    assert "_write_job_atomic" not in source
    assert "_job_file" not in source


def test_run_pipeline_excludes_failed_fetches_from_extracted_items(monkeypatch, tmp_path: Path) -> None:
    _set_jobs_root(monkeypatch, tmp_path)
    job = job_store.create_job(task="fetch failure case", language="zh-CN")

    def fake_rewrite(task: str) -> list[str]:
        return [task]

    def fake_search(query: str) -> list[SearchResult]:
        return [
            SearchResult(title="ok", url="https://example.com/ok", snippet="ok", query_source=query),
            SearchResult(title="bad", url="https://example.com/bad", snippet="bad", query_source=query),
        ]

    def fake_fetch(url: str) -> FetchedContent:
        if url.endswith("/bad"):
            return FetchedContent(
                url=url,
                title="bad",
                text="",
                fetch_status="failed",
                fetch_error="network unavailable",
            )
        return FetchedContent(url=url, title="ok", text="Readable source text.")

    monkeypatch.setattr("app.pipeline.runner.rewrite_queries", fake_rewrite)
    monkeypatch.setattr("app.pipeline.runner.search_web", fake_search)
    monkeypatch.setattr("app.pipeline.runner.fetch_and_clean", fake_fetch)

    run_pipeline(job.job_id)

    updated = job_store.get_job(job.job_id)
    extracted_items = json.loads(updated.artifact_paths["extracted_items_json"])
    assert len(extracted_items) == 1
    assert updated.artifact_paths["fetched_doc_count"] == "1"
    assert updated.artifact_paths["fetch_failed_count"] == "1"


def test_create_job_schedules_run_pipeline_directly(monkeypatch, tmp_path: Path) -> None:
    _set_jobs_root(monkeypatch, tmp_path)
    captured: list[tuple[object, tuple[object, ...]]] = []

    def fake_run_pipeline(job_id: str) -> None:
        return None

    class FakeBackgroundTasks:
        def add_task(self, func, *args, **kwargs) -> None:
            assert kwargs == {}
            captured.append((func, args))

    monkeypatch.setattr("app.api.jobs.run_pipeline", fake_run_pipeline)
    response = jobs_api.create_job(
        CreateJobRequest(task="find latest ai papers", language="zh-CN"),
        FakeBackgroundTasks(),
    )
    assert response.status == JobStatus.QUEUED
    assert len(captured) == 1
    func, args = captured[0]
    assert func is fake_run_pipeline
    assert args == (response.job_id,)
