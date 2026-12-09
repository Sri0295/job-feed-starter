import json

from jobfeed.feed import is_fresher, search

def _job(**overrides):
    job = {
        "id": "J1",
        "title": "Data Analyst",
        "company": "Acme Labs",
        "city": "Pune",
        "experience": "0-2 yrs",
        "posted_on": "2026-11-10",
        "url": "https://jobs.example.com/1",
    }
    job.update(overrides)
    job["url"] = overrides.get("url", f"https://jobs.example.com/{job['id']}")
    return job


def test_city_filter_uses_normalized_name():
    jobs = [
        _job(id="a", city="PUNE", title="Data Analyst"),
        _job(id="b", city="bangalore", title="Data Analyst"),
        _job(id="c", city="Delhi", title="Data Analyst"),
    ]
    found = search(jobs, city="pune")
    assert [j["id"] for j in found] == ["a"]
    assert found[0]["city"] == "Pune"

    delhi = search(jobs, city="delhi")
    assert [j["id"] for j in delhi] == ["c"]
    assert delhi[0]["city"] == "New Delhi"


def test_role_search_is_case_insensitive_and_partial():
    jobs = [
        _job(id="a", title="DATA ANALYST"),
        _job(id="b", title="Backend Engineer"),
        _job(id="c", title="Sales Executive"),
    ]
    assert [j["id"] for j in search(jobs, role_contains="analyst")] == ["a"]
    assert [j["id"] for j in search(jobs, role_contains="ENG")] == ["b"]


def test_fresher_only_defaults_to_true_and_can_be_disabled():
    fresher = _job(id="fresh", company="Acme Labs", experience="1-3 years", posted_on="2026-11-02")
    senior = _job(id="senior", company="Orbit Retail", experience="5+ years", posted_on="2026-11-20")
    jobs = [senior, fresher]

    assert [j["id"] for j in search(jobs)] == ["fresh"]
    assert is_fresher(fresher)
    assert not is_fresher(senior)

    both = search(jobs, fresher_only=False)
    assert [j["id"] for j in both] == ["senior", "fresh"]


def test_empty_job_list():
    assert search([]) == []
    assert search(None, city="Pune", role_contains="analyst") == []


def test_missing_or_blank_filters_and_fields():
    bare = {"title": "Analyst"}
    assert search([bare]) == []
    assert search([bare], fresher_only=False) == [{"title": "Analyst", "city": ""}]

    jobs = [_job(id="a", title="Data Analyst")]
    assert search(jobs, city=None, role_contains=None) == search(jobs)
    assert search(jobs, city="  ", role_contains="") == search(jobs)
    assert search([{"experience": "Fresher"}], role_contains="missing") == []


def test_combined_city_and_role_filters_sort_newest_first():
    jobs = [
        _job(id="old", city="Pune", title="Data Analyst", posted_on="2026-11-01"),
        _job(id="new", city="pune", title="Senior Data Analyst", posted_on="2026-11-20"),
        _job(id="other-city", city="Mumbai", title="Data Analyst", posted_on="2026-11-28"),
        _job(id="other-role", city="Pune", title="Backend Engineer", posted_on="2026-11-28"),
    ]
    found = search(jobs, city="Pune", role_contains="analyst")
    assert [j["id"] for j in found] == ["new", "old"]


def test_search_does_not_modify_the_original_list():
    original = [_job(city="pune", title="Data Analyst")]
    snapshot = json.dumps(original)
    search(original, city="Pune", role_contains="data")
    assert json.dumps(original) == snapshot
    assert original[0]["city"] == "pune"
