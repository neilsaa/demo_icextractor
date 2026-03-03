import uuid

from fastapi import APIRouter, Depends, HTTPException, UploadFile
from fastapi.responses import Response
from sqlalchemy.ext.asyncio import AsyncSession

from app.config.database import get_session
from app.models.schemas import ExtractionResult, JobListItem, JobResponse
from app.repos.job_repo import JobRepo
from app.repos.storage_repo import StorageRepo
from app.workers.taskiq_worker import process_extraction

router = APIRouter(prefix="/api")


@router.get("/health")
async def health():
    return {"status": "ok"}


@router.post("/upload")
async def upload_pdf(
    file: UploadFile,
    session: AsyncSession = Depends(get_session),
):
    if not file.filename or not file.filename.lower().endswith(".pdf"):
        raise HTTPException(400, "Only PDF files are accepted")

    content = await file.read()
    storage = StorageRepo()
    minio_key = f"uploads/{uuid.uuid4()}/{file.filename}"
    storage.upload(minio_key, content, "application/pdf")

    repo = JobRepo(session)
    job = await repo.create(filename=file.filename, minio_key=minio_key)

    await process_extraction.kiq(str(job.id))

    return {"job_id": str(job.id), "status": "pending"}


@router.get("/jobs", response_model=list[JobListItem])
async def list_jobs(session: AsyncSession = Depends(get_session)):
    repo = JobRepo(session)
    jobs = await repo.list_all()
    return [JobListItem.model_validate(j) for j in jobs]


@router.get("/jobs/{job_id}", response_model=JobResponse)
async def get_job(job_id: uuid.UUID, session: AsyncSession = Depends(get_session)):
    repo = JobRepo(session)
    job = await repo.get(job_id)
    if not job:
        raise HTTPException(404, "Job not found")

    response = JobResponse.model_validate(job)
    if job.result_data:
        response.result_data = ExtractionResult(**job.result_data)
    return response


@router.get("/jobs/{job_id}/download")
async def download_excel(job_id: uuid.UUID, session: AsyncSession = Depends(get_session)):
    repo = JobRepo(session)
    job = await repo.get(job_id)
    if not job:
        raise HTTPException(404, "Job not found")
    if not job.excel_key:
        raise HTTPException(400, "Excel file not ready")

    storage = StorageRepo()
    data = storage.download(job.excel_key)
    return Response(
        content=data,
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        headers={"Content-Disposition": f'attachment; filename="{job.filename.replace(".pdf", ".xlsx")}"'},
    )
