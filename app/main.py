import os
import time
from fastapi import FastAPI, UploadFile, File, Form, HTTPException, Request, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from app.config import settings, logger
from app.schemas import AnalysisResult, HealthResponse
from app.core.extractor import parse_pdf
from app.core.analyzer import evaluate_resume
from app.utils.formatter import to_markdown

app = FastAPI(
    title=settings.app_name,
    version="1.0.0",
    docs_url="/docs",
    redoc_url=None,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["GET", "POST"],
    allow_headers=["*"],
)

# Mount frontend directory for static assets
FRONTEND_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "frontend")
if os.path.exists(FRONTEND_DIR):
    app.mount("/static", StaticFiles(directory=FRONTEND_DIR), name="static")


@app.middleware("http")
async def log_requests(request: Request, call_next):
    start_time = time.perf_counter()
    response = await call_next(request)
    duration = (time.perf_counter() - start_time) * 1000
    logger.info(
        "%s %s -> status=%d duration=%.2fms",
        request.method,
        request.url.path,
        response.status_code,
        duration,
    )
    return response


@app.get("/", tags=["UI"])
def serve_index():
    """Serves the interactive web UI dashboard."""
    index_file = os.path.join(FRONTEND_DIR, "index.html")
    if os.path.exists(index_file):
        return FileResponse(index_file)
    return {"message": "Frontend not found. Use /docs for Swagger UI."}


@app.get("/health", response_model=HealthResponse, tags=["Ops"])
def health_check():
    return HealthResponse(
        status="healthy",
        environment=settings.env,
        version="1.0.0",
    )


@app.post("/api/v1/tailor", response_model=AnalysisResult, tags=["Engine"])
async def tailor_resume(
        resume: UploadFile = File(..., description="PDF format resume"),
        job_description: str = Form(..., min_length=20, description="Job posting requirements"),
):
    if not resume.filename.lower().endswith(".pdf"):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Unsupported format. Only PDF files are accepted.",
        )

    content = await resume.read()
    file_mb = len(content) / (1024 * 1024)
    if file_mb > settings.max_pdf_size_mb:
        raise HTTPException(
            status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
            detail=f"File exceeds maximum allowed size of {settings.max_pdf_size_mb}MB.",
        )

    try:
        resume_text = parse_pdf(content)
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=str(exc),
        )

    try:
        return evaluate_resume(resume_text, job_description)
    except Exception as exc:
        logger.exception("Inference failed: %s", str(exc))
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"LLM inference error: {str(exc)}",
        )


@app.post("/api/v1/tailor/export", tags=["Engine"])
async def tailor_and_export(
        resume: UploadFile = File(...),
        job_description: str = Form(...),
):
    result = await tailor_resume(resume=resume, job_description=job_description)
    return {"markdown": to_markdown(result)}
