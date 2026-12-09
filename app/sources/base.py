from abc import ABC, abstractmethod
from app.schemas import JobIn

class JobSource(ABC):
    name: str

    @abstractmethod
    async def fetch_jobs(self) -> list[JobIn]:
        """Fetch jobs using a source-authorized API/feed/page."""
        raise NotImplementedError
