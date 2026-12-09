from pydantic import BaseModel, HttpUrl, Field

class JobIn(BaseModel):
    source: str
    external_id: str
    title: str
    company: str = ""
    location: str = ""
    url: HttpUrl
    description: str = ""
    employment_type: str = ""
    salary: str = ""

class ProfileIn(BaseModel):
    full_name: str = ""
    headline: str = ""
    location_preferences: str = "Remote, Middle East, Europe"
    job_titles: str = "Software Engineer, Backend Developer, IT Support"
    skills: str = "Python, Java, C#, C++, SQL, FastAPI, React"
    verified_experience: str = ""
    education: str = ""
    salary_minimum: str | None = None
    work_authorization_facts: str = ""

class PrepareApplicationIn(BaseModel):
    cover_letter: str = ""
    cv_path: str = ""
    notes: str = ""
