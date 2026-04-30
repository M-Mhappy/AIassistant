import json
from pathlib import Path

from fastapi.testclient import TestClient

from app.main import app


def _set_jobs_root(monkeypatch, tmp_path: Path) -> Path:
    jobs_root = tmp_path / "jobs"
    jobs_root.mkdir(parents=True, exist_ok=True)
    monkeypatch.setattr("app.job_store.JOBS_ROOT", jobs_root)
    return jobs_root


def _disable_background_pipeline(monkeypatch) -> None:
    def fake_run_pipeline(job_id: str) -> None:
        return None

    monkeypatch.setattr("app.api.jobs.run_pipeline", fake_run_pipeline)


def test_create_job_returns_id_and_status_and_persists_file(monkeypatch, tmp_path: Path) -> None:
    jobs_root = _set_jobs_root(monkeypatch, tmp_path)
    _disable_background_pipeline(monkeypatch)
    client = TestClient(app)

    response = client.post(
        "/api/jobs",
        json={"task": "Summarize this paper", "language": "zh-CN"},
    )

    assert response.status_code == 201
    payload = response.json()
    assert set(payload.keys()) == {"job_id", "status"}
    assert payload["status"] == "queued"

    job_file = jobs_root / payload["job_id"] / "job.json"
    assert job_file.exists()
    saved_payload = json.loads(job_file.read_text(encoding="utf-8"))
    assert saved_payload["task"] == "Summarize this paper"
    assert saved_payload["language"] == "zh-CN"
    assert saved_payload["status"] in {"queued", "searching", "fetching", "done"}


def test_get_job_returns_full_job(monkeypatch, tmp_path: Path) -> None:
    _set_jobs_root(monkeypatch, tmp_path)
    _disable_background_pipeline(monkeypatch)
    client = TestClient(app)

    create_response = client.post(
        "/api/jobs",
        json={"task": "Draft outline", "language": "en"},
    )
    job_id = create_response.json()["job_id"]

    response = client.get(f"/api/jobs/{job_id}")
    assert response.status_code == 200
    payload = response.json()
    assert payload["job_id"] == job_id
    assert payload["task"] == "Draft outline"
    assert payload["language"] == "en"
    assert payload["status"] in {"queued", "searching", "fetching", "done"}
    assert 0 <= payload["progress"] <= 100
    assert isinstance(payload["message"], str)
    assert payload["error"] is None
    assert isinstance(payload["artifact_paths"], dict)
    assert "created_at" in payload
    assert "updated_at" in payload


def test_get_job_missing_returns_job_not_found(monkeypatch, tmp_path: Path) -> None:
    _set_jobs_root(monkeypatch, tmp_path)
    client = TestClient(app)

    response = client.get("/api/jobs/not-exists")
    assert response.status_code == 404
    assert response.json() == {"detail": {"code": "JOB_NOT_FOUND", "message": "Job not found"}}


def test_get_job_with_corrupted_file_returns_store_error(monkeypatch, tmp_path: Path) -> None:
    jobs_root = _set_jobs_root(monkeypatch, tmp_path)
    job_id = "job_broken"
    broken_file = jobs_root / job_id / "job.json"
    broken_file.parent.mkdir(parents=True, exist_ok=True)
    broken_file.write_text("{not-valid-json}", encoding="utf-8")

    client = TestClient(app, raise_server_exceptions=False)
    response = client.get(f"/api/jobs/{job_id}")
    assert response.status_code == 500
    assert response.json() == {
        "detail": {"code": "JOB_STORE_ERROR", "message": "Job store unavailable"}
    }


def test_create_job_when_store_fails_returns_store_error(monkeypatch, tmp_path: Path) -> None:
    jobs_root_file = tmp_path / "jobs-file"
    jobs_root_file.write_text("not-a-directory", encoding="utf-8")
    monkeypatch.setattr("app.job_store.JOBS_ROOT", jobs_root_file)

    client = TestClient(app, raise_server_exceptions=False)
    response = client.post(
        "/api/jobs",
        json={"task": "Summarize this paper", "language": "zh-CN"},
    )
    assert response.status_code == 500
    assert response.json() == {
        "detail": {"code": "JOB_STORE_ERROR", "message": "Job store unavailable"}
    }


def test_create_job_with_empty_task_returns_invalid_request(monkeypatch, tmp_path: Path) -> None:
    _set_jobs_root(monkeypatch, tmp_path)
    client = TestClient(app)

    response = client.post(
        "/api/jobs",
        json={"task": "", "language": "zh-CN"},
    )
    assert response.status_code == 422
    payload = response.json()
    assert payload["detail"]["code"] == "INVALID_REQUEST"
    assert isinstance(payload["detail"]["message"], str)
