from app.sources.base import JobSource
from app.schemas import JobIn

class DemoSource(JobSource):
    name = "demo"

    async def fetch_jobs(self) -> list[JobIn]:
        # Replace with an official API/feed integration. Demo source is empty by default.
        return []
