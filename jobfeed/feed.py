"""Tiny job feed for freshers. Read data/jobs.json, clean it, and filter it."""
import json
import re
from fastapi import FastAPI

CITY_ALIASES = {
    "bangalore": "Bengaluru",
    "gurgaon": "Gurugram",
    "delhi": "New Delhi",
    "navi mumbai": "Mumbai",
}

def load(path="data/jobs.json"):
    with open(path) as f:
        return json.load(f)

def normalize_city(city):
    if not isinstance(city, str):
        return ""
    c = city.strip()
    if not c:
        return ""
    key = c.casefold()
    return CITY_ALIASES.get(key, c.title())

def min_years(experience):
    """Smallest number of years a post accepts. 'Fresher'/'Internship' = 0."""
    if not isinstance(experience, str):
        return None
    e = experience.lower()
    if "fresher" in e or "intern" in e:
        return 0
    nums = re.findall(r"\d+", e)
    return int(nums[0]) if nums else None

def is_fresher(job):
    """A post is for freshers if it accepts 0 or 1 years."""
    if not isinstance(job, dict):
        return False
    y = min_years(job.get("experience"))
    return y is not None and y <= 1

def dedupe(jobs):
    """Remove the same post listed twice (same company + title + city)."""
    seen, out = set(), []
    for j in jobs:
        if not isinstance(j, dict):
            continue
        company = str(j.get("company") or "").strip().casefold()
        title = str(j.get("title") or "").strip().casefold()
        city = normalize_city(j.get("city")).casefold()
        k = (company, title, city)
        if k not in seen:
            seen.add(k)
            out.append(dict(j))
    return out

def fresher_feed(jobs):
    out = []
    for job in dedupe(jobs):
        if not is_fresher(job):
            continue
        cleaned = dict(job)
        if job.get("city"):
            cleaned["city"] = normalize_city(job["city"])
        out.append(cleaned)
    return out


def search(jobs, city=None, role_contains=None, fresher_only=True):
    """Filter jobs without changing the supplied collection."""
    city_query = normalize_city(city) if isinstance(city, str) else ""
    city_query_key = city_query.casefold()
    role_query = role_contains.strip().casefold() if isinstance(role_contains, str) else ""

    out = []
    for job in dedupe(jobs):
        if fresher_only and not is_fresher(job):
            continue

        if city_query_key:
            job_city = normalize_city(job.get("city")).casefold()
            if job_city != city_query_key:
                continue

        if role_query:
            title = str(job.get("title") or job.get("role") or "")
            if role_query not in title.casefold():
                continue

        cleaned = dict(job)
        if job.get("city"):
            cleaned["city"] = normalize_city(job["city"])
        out.append(cleaned)

    def posted_order(job):
        value = job.get("posted_on") or job.get("date")
        if not isinstance(value, str):
            return ""
        return value.strip()

    return sorted(out, key=posted_order, reverse=True)


app = FastAPI(title="Job Feed API")
_jobs = load()


@app.get("/")
def root():
    return {
        "name": "Job Feed API",
        "docs": "/docs",
        "jobs": "/jobs",
    }


@app.get("/jobs")
def jobs(city: str | None = None, q: str | None = None, fresher_only: bool = True):
    return search(_jobs, city=city, role_contains=q, fresher_only=fresher_only)
