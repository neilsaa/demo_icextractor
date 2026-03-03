import uuid

from sqlalchemy import select, update
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.orm import Job


class JobRepo:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def create(self, filename: str, minio_key: str) -> Job:
        job = Job(filename=filename, minio_key=minio_key, status="pending")
        self.session.add(job)
        await self.session.commit()
        await self.session.refresh(job)
        return job

    async def get(self, job_id: uuid.UUID) -> Job | None:
        return await self.session.get(Job, job_id)

    async def list_all(self) -> list[Job]:
        result = await self.session.execute(
            select(Job).order_by(Job.created_at.desc())
        )
        return list(result.scalars().all())

    async def update_status(
        self,
        job_id: uuid.UUID,
        status: str,
        result_data: dict | None = None,
        excel_key: str | None = None,
        error: str | None = None,
    ) -> None:
        values: dict = {"status": status}
        if result_data is not None:
            values["result_data"] = result_data
        if excel_key is not None:
            values["excel_key"] = excel_key
        if error is not None:
            values["error"] = error
        await self.session.execute(
            update(Job).where(Job.id == job_id).values(**values)
        )
        await self.session.commit()
