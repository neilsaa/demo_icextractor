import uuid

from taskiq_aio_pika import AioPikaBroker

from app.config.settings import settings

broker = AioPikaBroker(settings.RABBITMQ_URL)


@broker.task
async def process_extraction(job_id: str) -> None:
    from app.services.extraction_service import run_extraction
    await run_extraction(uuid.UUID(job_id))
