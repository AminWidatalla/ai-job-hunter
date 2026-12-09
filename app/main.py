from contextlib import asynccontextmanager
from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy.orm import Session
from app.config import settings
from app.database import Base, engine, get_db
from app.models import Profile, Job, Application
from app.schemas import JobIn, ProfileIn, PrepareApplicationIn
from app.services.ai_matching import evaluate_job_with_ai
from app.services.applications import submit_application, ApplicationSafetyError
from app.scheduler import start_scheduler
from app.services.cover_letters import (
    generate_cover_letter,
    CoverLetterGenerationError
)

Base.metadata.create_all(bind=engine)

@asynccontextmanager
async def lifespan(app: FastAPI):
    start_scheduler()
    yield

app = FastAPI(title=settings.app_name, version="0.1.0", lifespan=lifespan)

@app.get("/health")
def health():
    return {"status": "healthy", "scheduler_enabled": settings.enable_scheduler,
            "auto_apply_enabled": settings.auto_apply_enabled}

@app.put("/profile")
def save_profile(payload: ProfileIn, db: Session = Depends(get_db)):
    profile = db.query(Profile).first()
    if not profile:
        profile = Profile()
        db.add(profile)
    for key, value in payload.model_dump().items():
        setattr(profile, key, value)
    db.commit()
    db.refresh(profile)
    return {"id": profile.id, "message": "Profile saved. Verify every fact before applying."}

@app.get("/profile")
def get_profile(db: Session = Depends(get_db)):
    profile = db.query(Profile).first()
    if not profile:
        raise HTTPException(404, "Profile not configured")
    return profile

@app.post("/jobs")
def ingest_job(payload: JobIn, db: Session = Depends(get_db)):
    existing = db.query(Job).filter_by(source=payload.source, external_id=payload.external_id).first()
    if existing:
        return {"id": existing.id, "duplicate": True, "match_score": existing.match_score}
    job = Job(**payload.model_dump(mode="json"))
    profile = db.query(Profile).first()
    if profile:
       evaluation = evaluate_job_with_ai(job, profile)
    job.match_score = evaluation["match_score"]
    job.match_reason = evaluation["reasoning"]
    db.add(job)
    db.commit()
    db.refresh(job)
    return {"id": job.id, "duplicate": False, "match_score": job.match_score,
            "match_reason": job.match_reason}

@app.get("/jobs")
def list_jobs(min_score: int = 0, db: Session = Depends(get_db)):
    return db.query(Job).filter(Job.match_score >= min_score).order_by(Job.match_score.desc()).all()

@app.post("/jobs/{job_id}/prepare")
def prepare_application(job_id: int, payload: PrepareApplicationIn, db: Session = Depends(get_db)):
    job = db.get(Job, job_id)
    if not job:
        raise HTTPException(404, "Job not found")
    if job.match_score < settings.min_match_score:
        raise HTTPException(400, "Job is below the configured match threshold")
    existing = db.query(Application).filter_by(job_id=job_id).first()
    if existing:
        return {"application_id": existing.id, "status": existing.status, "duplicate": True}
    application = Application(job_id=job_id, **payload.model_dump())
    db.add(application)
    job.status = "application_prepared"
    db.commit()
    db.refresh(application)
    return {"application_id": application.id, "status": application.status, "duplicate": False}

@app.post("/applications/{application_id}/submit")
def submit(application_id: int, db: Session = Depends(get_db)):
    application = db.get(Application, application_id)
    if not application:
        raise HTTPException(404, "Application not found")
    try:
        submit_application(application)
    except ApplicationSafetyError as exc:
        raise HTTPException(409, str(exc))
    return {"status": "submitted"}

@app.get("/applications")
def list_applications(db: Session = Depends(get_db)):
    return db.query(Application).order_by(Application.created_at.desc()).all()
@app.post("/jobs/{job_id}/cover-letter")
def create_cover_letter(
    job_id: int,
    db: Session = Depends(get_db)
):
    job = db.get(Job, job_id)

    if not job:
        raise HTTPException(404, "Job not found")

    profile = db.query(Profile).first()

    if not profile:
        raise HTTPException(400, "Candidate profile not configured")

    try:
        letter = generate_cover_letter(job, profile)

    except CoverLetterGenerationError as exc:
        raise HTTPException(503, str(exc))

    return {
        "job_id": job.id,
        "company": job.company,
        "job_title": job.title,
        "cover_letter": letter,
        "status": "draft",
        "submitted": False
    }