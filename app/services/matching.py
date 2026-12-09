import re

def tokens(value: str) -> set[str]:
    return set(re.findall(r"[a-zA-Z0-9+#.]+", (value or "").lower()))

def score_job(job, profile) -> tuple[int, str]:
    title_terms = tokens(profile.job_titles)
    skill_terms = tokens(profile.skills)
    job_title = tokens(job.title)
    description = tokens(job.description)
    title_hits = title_terms & job_title
    skill_hits = skill_terms & (description | job_title)
    title_score = min(45, len(title_hits) * 15)
    skill_score = min(45, len(skill_hits) * 9)
    location_text = (job.location + " " + job.description).lower()
    prefs = [p.strip().lower() for p in profile.location_preferences.split(",") if p.strip()]
    location_hit = any(p in location_text for p in prefs) or "remote" in location_text
    location_score = 10 if location_hit else 0
    score = min(100, title_score + skill_score + location_score)
    reasons = []
    if title_hits: reasons.append("title overlap: " + ", ".join(sorted(title_hits)))
    if skill_hits: reasons.append("skill overlap: " + ", ".join(sorted(skill_hits)))
    if location_hit: reasons.append("location preference appears compatible")
    return score, "; ".join(reasons) or "No strong keyword match; review manually."
