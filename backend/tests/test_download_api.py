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


def test_download_job_not_found_returns_404(monkeypatch, tmp_path: Path) -> None:
    _set_jobs_root(monkeypatch, tmp_path)
    client = TestClient(app)

    response = client.get("/api/jobs/job_not_found/download?format=md")
    assert response.status_code == 404
    assert response.json() == {"detail": {"code": "JOB_NOT_FOUND", "message": "Job not found"}}


def test_download_job_not_ready_returns_409(monkeypatch, tmp_path: Path) -> None:
    _set_jobs_root(monkeypatch, tmp_path)
    job = job_store.create_job(task="draft report", language="zh-CN")
    client = TestClient(app)

    response = client.get(f"/api/jobs/{job.job_id}/download?format=md")
    assert response.status_code == 409
    assert response.json() == {
        "detail": {"code": "JOB_NOT_READY", "message": "Job not finished yet"}
    }


def test_download_missing_export_path_returns_500(monkeypatch, tmp_path: Path) -> None:
    _set_jobs_root(monkeypatch, tmp_path)
    job = job_store.create_job(task="draft report", language="zh-CN")
    job.status = JobStatus.DONE
    job_store.save_job(job)
    client = TestClient(app, raise_server_exceptions=False)

    response = client.get(f"/api/jobs/{job.job_id}/download?format=pdf")
    assert response.status_code == 500
    assert response.json() == {
        "detail": {"code": "EXPORT_FAILED", "message": "Export artifact unavailable"}
    }


def test_download_markdown_success(monkeypatch, tmp_path: Path) -> None:
    jobs_root = _set_jobs_root(monkeypatch, tmp_path)
    job = job_store.create_job(task="weekly summary", language="zh-CN")
    artifact_dir = jobs_root / job.job_id / "artifacts"
    artifact_dir.mkdir(parents=True, exist_ok=True)
    report_md = artifact_dir / "report.md"
    report_md.write_text("# Weekly Summary\n\n- done", encoding="utf-8")

    job.status = JobStatus.DONE
    job.artifact_paths["report_md"] = str(report_md)
    job_store.save_job(job)
    client = TestClient(app)

    response = client.get(f"/api/jobs/{job.job_id}/download?format=md")
    assert response.status_code == 200
    assert "attachment" in response.headers.get("content-disposition", "")
    assert response.text.startswith("# Weekly Summary")


def test_download_pdf_success(monkeypatch, tmp_path: Path) -> None:
    jobs_root = _set_jobs_root(monkeypatch, tmp_path)
    job = job_store.create_job(task="weekly summary", language="zh-CN")
    artifact_dir = jobs_root / job.job_id / "artifacts"
    artifact_dir.mkdir(parents=True, exist_ok=True)
    report_pdf = artifact_dir / "report.pdf"
    report_pdf.write_bytes(b"%PDF-1.4\n% placeholder pdf")

    job.status = JobStatus.DONE
    job.artifact_paths["report_pdf"] = str(report_pdf)
    job_store.save_job(job)
    client = TestClient(app)

    response = client.get(f"/api/jobs/{job.job_id}/download?format=pdf")
    assert response.status_code == 200
    assert response.content.startswith(b"%PDF-1.4")
    assert "attachment" in response.headers.get("content-disposition", "")


def test_download_partial_done_markdown_success(monkeypatch, tmp_path: Path) -> None:
    jobs_root = _set_jobs_root(monkeypatch, tmp_path)
    job = job_store.create_job(task="weekly summary", language="zh-CN")
    artifact_dir = jobs_root / job.job_id / "artifacts"
    artifact_dir.mkdir(parents=True, exist_ok=True)
    report_md = artifact_dir / "report.md"
    report_md.write_text("# Partial Report\n\nmarkdown ok", encoding="utf-8")

    job.status = JobStatus.PARTIAL_DONE
    job.artifact_paths["report_md"] = str(report_md)
    job_store.save_job(job)
    client = TestClient(app)

    response = client.get(f"/api/jobs/{job.job_id}/download?format=md")
    assert response.status_code == 200
    assert response.text.startswith("# Partial Report")


def test_download_partial_done_pdf_missing_returns_export_failed(monkeypatch, tmp_path: Path) -> None:
    jobs_root = _set_jobs_root(monkeypatch, tmp_path)
    job = job_store.create_job(task="weekly summary", language="zh-CN")
    artifact_dir = jobs_root / job.job_id / "artifacts"
    artifact_dir.mkdir(parents=True, exist_ok=True)
    report_md = artifact_dir / "report.md"
    report_md.write_text("# Partial Report\n\nmarkdown ok", encoding="utf-8")

    job.status = JobStatus.PARTIAL_DONE
    job.artifact_paths["report_md"] = str(report_md)
    job_store.save_job(job)
    client = TestClient(app, raise_server_exceptions=False)

    response = client.get(f"/api/jobs/{job.job_id}/download?format=pdf")
    assert response.status_code == 500
    assert response.json() == {
        "detail": {"code": "EXPORT_FAILED", "message": "Export artifact unavailable"}
    }


def test_download_rejects_out_of_job_artifact_path(monkeypatch, tmp_path: Path) -> None:
    _set_jobs_root(monkeypatch, tmp_path)
    outside_file = tmp_path / "outside-secret.md"
    outside_file.write_text("should-not-download", encoding="utf-8")
    job = job_store.create_job(task="weekly summary", language="zh-CN")
    job.status = JobStatus.DONE
    job.artifact_paths["report_md"] = str(outside_file)
    job_store.save_job(job)
    client = TestClient(app, raise_server_exceptions=False)

    response = client.get(f"/api/jobs/{job.job_id}/download?format=md")
    assert response.status_code == 500
    assert response.json() == {
        "detail": {"code": "EXPORT_FAILED", "message": "Export artifact unavailable"}
    }
