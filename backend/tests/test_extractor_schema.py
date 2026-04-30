import json
from pathlib import Path

from app import job_store
from app.models import JobStatus
from app.pipeline.content_fetcher import FetchedContent
from app.pipeline.runner import run_pipeline
from app.pipeline.web_search import SearchResult


def _set_jobs_root(monkeypatch, tmp_path: Path) -> Path:
    jobs_root = tmp_path / "jobs"
    jobs_root.mkdir(parents=True, exist_ok=True)
    monkeypatch.setattr("app.job_store.JOBS_ROOT", jobs_root)
    return jobs_root


def test_summarize_texts_returns_stable_template_output() -> None:
    from app.pipeline.summarizer import summarize_texts

    summary = summarize_texts(
        [
            "First source talks about model evaluation metrics.",
            "Second source discusses practical deployment constraints.",
        ]
    )
    assert isinstance(summary, str)
    assert "Summary based on 2 text(s)." in summary
    assert "Point 1:" in summary
    assert "Point 2:" in summary


def test_normalize_item_normalizes_core_points_and_key_facts() -> None:
    from app.pipeline.field_extractor import normalize_item

    normalized = normalize_item(
        {
            "title": "Research Note",
            "source_url": "https://example.com/a",
            "publish_time": 1711111111,
            "core_points": "single core point",
            "key_facts": ["fact a", 42, None, "fact b"],
            "conclusion": "use a hybrid strategy",
            "evidence_snippets": "snippet one",
            "confidence": "0.8",
        }
    )

    assert normalized["title"] == "Research Note"
    assert normalized["source_url"] == "https://example.com/a"
    assert normalized["publish_time"] == "1711111111"
    assert normalized["core_points"] == ["single core point"]
    assert normalized["key_facts"] == ["fact a", "42", "fact b"]
    assert normalized["conclusion"] == "use a hybrid strategy"
    assert normalized["evidence_snippets"] == ["snippet one"]
    assert normalized["confidence"] == 0.8


def test_normalize_item_splits_semicolon_separated_strings() -> None:
    from app.pipeline.field_extractor import normalize_item

    normalized = normalize_item(
        {
            "core_points": "a;b",
            "key_facts": "x；y；z",
        }
    )

    assert normalized["core_points"] == ["a", "b"]
    assert normalized["key_facts"] == ["x", "y", "z"]


def test_run_pipeline_tracks_summarizing_and_extracting(monkeypatch, tmp_path: Path) -> None:
    _set_jobs_root(monkeypatch, tmp_path)
    job = job_store.create_job(task="ai assistant architecture", language="zh-CN")

    def fake_rewrite(task: str) -> list[str]:
        return [task, f"{task} best practices", f"{task} case study"]

    def fake_search(query: str) -> list[SearchResult]:
        return [
            SearchResult(
                title=f"title {query}",
                url=f"https://example.com/{query.replace(' ', '-')}",
                snippet=f"snippet {query}",
                query_source=query,
            )
        ]

    def fake_fetch(url: str) -> FetchedContent:
        return FetchedContent(url=url, title=f"title for {url}", text=f"text for {url}")

    def fake_summarize(texts: list[str]) -> str:
        assert texts
        return "Summary based on 3 text(s).\nPoint 1: alpha\nPoint 2: beta"

    def fake_normalize(raw: dict) -> dict:
        return {
            "title": raw.get("title", ""),
            "source_url": raw.get("source_url", ""),
            "publish_time": "",
            "core_points": ["alpha"],
            "key_facts": ["beta"],
            "conclusion": "ok",
            "evidence_snippets": ["snippet"],
            "confidence": 0.6,
        }

    monkeypatch.setattr("app.pipeline.runner.rewrite_queries", fake_rewrite)
    monkeypatch.setattr("app.pipeline.runner.search_web", fake_search)
    monkeypatch.setattr("app.pipeline.runner.fetch_and_clean", fake_fetch)
    monkeypatch.setattr("app.pipeline.runner.summarize_texts", fake_summarize)
    monkeypatch.setattr("app.pipeline.runner.normalize_item", fake_normalize)

    run_pipeline(job.job_id)

    updated = job_store.get_job(job.job_id)
    assert updated.status == JobStatus.DONE
    assert updated.artifact_paths["pipeline_stage"] == "done"
    assert "pipeline_history" in updated.artifact_paths
    assert "summarizing" in updated.artifact_paths["pipeline_history"]
    assert "extracting" in updated.artifact_paths["pipeline_history"]
    assert updated.artifact_paths["summary_count"] == "3"
    assert updated.artifact_paths["extracted_item_count"] == "3"
    assert updated.artifact_paths["summary_text"].startswith("Summary based on")
    extracted_items = json.loads(updated.artifact_paths["extracted_items_json"])
    assert isinstance(extracted_items, list)
    assert len(extracted_items) == 3
    summary_file = Path(updated.artifact_paths["summary_artifact_path"])
    extracted_file = Path(updated.artifact_paths["extracted_artifact_path"])
    assert summary_file.exists()
    assert extracted_file.exists()


def test_run_pipeline_summary_count_is_zero_for_empty_valid_inputs(monkeypatch, tmp_path: Path) -> None:
    _set_jobs_root(monkeypatch, tmp_path)
    job = job_store.create_job(task="empty content case", language="zh-CN")

    def fake_rewrite(task: str) -> list[str]:
        return [task]

    def fake_search(query: str) -> list[SearchResult]:
        return [
            SearchResult(
                title="empty-result",
                url="https://example.com/empty",
                snippet="snippet",
                query_source=query,
            )
        ]

    def fake_fetch(url: str) -> FetchedContent:
        return FetchedContent(url=url, title="empty title", text="   ")

    monkeypatch.setattr("app.pipeline.runner.rewrite_queries", fake_rewrite)
    monkeypatch.setattr("app.pipeline.runner.search_web", fake_search)
    monkeypatch.setattr("app.pipeline.runner.fetch_and_clean", fake_fetch)

    run_pipeline(job.job_id)

    updated = job_store.get_job(job.job_id)
    assert updated.status == JobStatus.DONE
    assert updated.artifact_paths["summary_count"] == "0"
