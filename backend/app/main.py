from fastapi import FastAPI

from app import config  # noqa: F401  # ensure storage/jobs exists at startup

app = FastAPI(title="AI Research Assistant API")


@app.get("/api/health")
def health() -> dict[str, str]:
    return {"status": "ok"}
