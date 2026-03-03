import logging
import os
import uuid

from app.config.database import async_session
from app.models.schemas import ExtractionResult
from app.repos.job_repo import JobRepo
from app.repos.storage_repo import StorageRepo
from app.services.ai_service import AiService
from app.services.excel_service import ExcelService
from app.services.pdf_service import PdfService

logger = logging.getLogger(__name__)


async def run_extraction(job_id: uuid.UUID) -> None:
    storage = StorageRepo()
    pdf_service = PdfService()
    ai_service = AiService()
    excel_service = ExcelService()
    tmp_path: str | None = None

    async with async_session() as session:
        repo = JobRepo(session)

        job = await repo.get(job_id)
        if not job:
            logger.error("Job %s not found", job_id)
            return

        # Skip if already completed or failed (idempotency for redelivered messages)
        if job.status in ("completed", "failed"):
            logger.info("Job %s already %s, skipping", job_id, job.status)
            return

        await repo.update_status(job_id, "processing")

        try:
            # 1. Download PDF from MinIO to temp file
            logger.info("Downloading PDF for job %s", job_id)
            tmp_path = storage.get_temp_path(job.minio_key)

            # 2. Convert PDF to markdown and filter relevant sections
            logger.info("Converting PDF to markdown for job %s", job_id)
            markdown = pdf_service.extract_markdown(tmp_path)
            logger.info(
                "Extracted %d chars of filtered markdown for job %s",
                len(markdown), job_id,
            )

            # 3. Send to Azure OpenAI for structured extraction
            logger.info("Sending to AI for extraction, job %s", job_id)
            result: ExtractionResult = ai_service.extract_pin_data(markdown)
            logger.info(
                "Extracted %d pins for %s, job %s",
                len(result.pins), result.component_name, job_id,
            )

            # 4. Generate Excel file matching the output template
            excel_bytes = excel_service.generate(result)
            excel_key = f"results/{job_id}.xlsx"
            storage.upload(
                excel_key,
                excel_bytes,
                "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            )

            # 5. Save results to DB
            await repo.update_status(
                job_id,
                "completed",
                result_data=result.model_dump(),
                excel_key=excel_key,
            )
            logger.info("Job %s completed successfully", job_id)

        except Exception as e:
            logger.exception("Job %s failed: %s", job_id, e)
            await repo.update_status(job_id, "failed", error=str(e))
        finally:
            if tmp_path:
                try:
                    os.unlink(tmp_path)
                except OSError:
                    pass
