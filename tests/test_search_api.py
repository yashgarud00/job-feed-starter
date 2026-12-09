from fastapi.testclient import TestClient

from jobfeed.feed import search
from jobfeed.api import app


JOBS = [
    {"title": "Data Analyst", "company": "One", "city": "Pune", "experience": "0-2 yrs", "posted_on": "2026-11-20"},
    {"title": "Senior Engineer", "company": "Two", "city": "Pune", "experience": "5+ years", "posted_on": "2026-11-21"},
    {"title": "Frontend Developer", "company": "Three", "city": "Bangalore", "experience": "1-3 years", "posted_on": "2026-11-19"},
    {"title": "QA Intern", "company": "Four", "experience": "Internship", "posted_on": "2026-11-18"},
]


def test_search_city_alias_and_role_combined():
    results = search(JOBS, city="pune", role_contains="DATA")
    assert [job["title"] for job in results] == ["Data Analyst"]


def test_search_role_and_fresher_modes():
    assert len(search(JOBS, role_contains="engineer", fresher_only=True)) == 0
    assert len(search(JOBS, role_contains="engineer", fresher_only=False)) == 1


def test_search_empty_missing_and_case_insensitive():
    results = search(JOBS, city="", role_contains="", fresher_only=True)
    assert len(results) == 3
    assert search([{"title": "Analyst"}], role_contains="analyst", fresher_only=False)
    assert search([{"title": "Analyst"}], fresher_only=True) == []


def test_api_jobs_and_empty_parameters():
    client = TestClient(app)
    response = client.get("/jobs", params={"city": "Bangalore", "q": "developer"})
    assert response.status_code == 200
    assert isinstance(response.json(), list)
    assert all("city" in job for job in response.json())

    empty = client.get("/jobs", params={"city": "", "q": ""})
    assert empty.status_code == 200
    assert isinstance(empty.json(), list)


def test_api_fresher_only_toggle():
    client = TestClient(app)
    fresher_response = client.get("/jobs", params={"fresher_only": "true"})
    all_response = client.get("/jobs", params={"fresher_only": "false"})
    assert fresher_response.status_code == 200
    assert all_response.status_code == 200
    assert len(all_response.json()) >= len(fresher_response.json())
