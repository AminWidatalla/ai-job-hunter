from datetime import datetime, timezone
from sqlalchemy import String, Text, Integer, DateTime, Boolean, ForeignKey, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.database import Base

def utcnow():
    return datetime.now(timezone.utc)

class Profile(Base):
    __tablename__ = "profiles"
    id: Mapped[int] = mapped_column(primary_key=True)
    full_name: Mapped[str] = mapped_column(String(160), default="")
    headline: Mapped[str] = mapped_column(String(240), default="")
    location_preferences: Mapped[str] = mapped_column(Text, default="Remote, Middle East, Europe")
    job_titles: Mapped[str] = mapped_column(Text, default="Software Engineer, Backend Developer, IT Support")
    skills: Mapped[str] = mapped_column(Text, default="Python, Java, C#, C++, SQL, FastAPI, React")
    verified_experience: Mapped[str] = mapped_column(Text, default="")
    education: Mapped[str] = mapped_column(Text, default="")
    salary_minimum: Mapped[str | None] = mapped_column(String(80), nullable=True)
    work_authorization_facts: Mapped[str] = mapped_column(Text, default="")
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, onupdate=utcnow)

class Job(Base):
    __tablename__ = "jobs"
    __table_args__ = (UniqueConstraint("source", "external_id", name="uq_job_source_external"),)
    id: Mapped[int] = mapped_column(primary_key=True)
    source: Mapped[str] = mapped_column(String(80))
    external_id: Mapped[str] = mapped_column(String(240))
    title: Mapped[str] = mapped_column(String(240))
    company: Mapped[str] = mapped_column(String(240), default="")
    location: Mapped[str] = mapped_column(String(240), default="")
    url: Mapped[str] = mapped_column(Text)
    description: Mapped[str] = mapped_column(Text, default="")
    employment_type: Mapped[str] = mapped_column(String(80), default="")
    salary: Mapped[str] = mapped_column(String(120), default="")
    match_score: Mapped[int] = mapped_column(Integer, default=0)
    match_reason: Mapped[str] = mapped_column(Text, default="")
    status: Mapped[str] = mapped_column(String(40), default="discovered")
    discovered_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)

class Application(Base):
    __tablename__ = "applications"
    id: Mapped[int] = mapped_column(primary_key=True)
    job_id: Mapped[int] = mapped_column(ForeignKey("jobs.id"))
    status: Mapped[str] = mapped_column(String(40), default="prepared")
    cover_letter: Mapped[str] = mapped_column(Text, default="")
    cv_path: Mapped[str] = mapped_column(Text, default="")
    submission_reference: Mapped[str] = mapped_column(String(240), default="")
    notes: Mapped[str] = mapped_column(Text, default="")
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)
    job = relationship("Job")
