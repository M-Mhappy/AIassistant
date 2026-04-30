from pathlib import Path

from fastapi.testclient import TestClient

from app import job_store
from app.main import app
from app.models import JobStatus


def _set_jobs_root(monkeypatch, tmp_path: Path) -> Path:
    jobs_root = tmp_path / "jobs"
    jobs_root.mkdir(parents=True, exist_ok=True)
    monkeypatch.setattr("app.job_store.JOBS_ROOT", jobs_root)
    return jobs_root


def test_unknown_job_has_standard_error_code(monkeypatch, tmp_path: Path) -> None:
    _set_jobs_root(monkeypatch, tmp_path)
    client = TestClient(app)

    response = client.get("/api/jobs/not_exists")

    assert response.status_code == 404
    assert response.json() == {"detail": {"code": "JOB_NOT_FOUND", "message": "Job not found"}}


def test_download_not_ready_has_standard_error_code(monkeypatch, tmp_path: Path) -> None:
    _set_jobs_root(monkeypatch, tmp_path)
    job = job_store.create_job(task="draft report", language="zh-CN")
    client = TestClient(app)

    response = client.get(f"/api/jobs/{job.job_id}/download?format=md")

    assert response.status_code == 409
    assert response.json() == {
        "detail": {"code": "JOB_NOT_READY", "message": "Job not finished yet"}
    }


def test_download_missing_export_has_standard_error_code(monkeypatch, tmp_path: Path) -> None:
    _set_jobs_root(monkeypatch, tmp_path)
    job = job_store.create_job(task="draft report", language="zh-CN")
    job.status = JobStatus.DONE
    job_store.save_job(job)
    client = TestClient(app, raise_server_exceptions=False)

    response = client.get(f"/api/jobs/{job.job_id}/download?format=md")

    assert response.status_code == 500
    assert response.json() == {
        "detail": {"code": "EXPORT_FAILED", "message": "Export artifact unavailable"}
    }
