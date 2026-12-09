from apscheduler.schedulers.asyncio import AsyncIOScheduler

from app.config import settings
from app.database import SessionLocal
from app.models import Job, Profile
from app.services.ai_matching import evaluate_job_with_ai
from app.sources.demo import DemoSource

scheduler = AsyncIOScheduler(timezone="UTC")


async def discovery_cycle():
    sources = [DemoSource()]
    fetched = []

    for source in sources:
        fetched.extend(await source.fetch_jobs())

    db = SessionLocal()

    try:
        profile = db.query(Profile).first()

        if not profile:
            return

        for item in fetched:
            exists = db.query(Job).filter_by(
                source=item.source,
                external_id=item.external_id
            ).first()

            if exists:
                continue

            job = Job(**item.model_dump(mode="json"))

            evaluation = evaluate_job_with_ai(job, profile)
            job.match_score = evaluation["match_score"]
            job.match_reason = evaluation["reasoning"]

            db.add(job)

        db.commit()

    finally:
        db.close()


def start_scheduler():
    if settings.enable_scheduler:
        scheduler.add_job(
            discovery_cycle,
            "interval",
            minutes=settings.search_interval_minutes,
            id="job_discovery",
            replace_existing=True,
            max_instances=1
        )

        if not scheduler.running:
            scheduler.start()