from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

from app import config  # noqa: F401  # ensure storage/jobs exists at startup
from app.api.jobs import router as jobs_router

app = FastAPI(title="AI Research Assistant API")
app.include_router(jobs_router)


@app.exception_handler(RequestValidationError)
async def handle_request_validation_error(
    request: Request, exc: RequestValidationError
) -> JSONResponse:
    first_error = exc.errors()[0] if exc.errors() else {}
    message = str(first_error.get("msg", "Invalid request"))
    return JSONResponse(
        status_code=422,
        content={"detail": {"code": "INVALID_REQUEST", "message": message}},
    )


@app.get("/api/health")
def health() -> dict[str, str]:
    return {"status": "ok"}
