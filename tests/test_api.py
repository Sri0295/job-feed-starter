import json

from jobfeed.server import application


def _call(path, method="GET"):
    path_info, _, query = path.partition("?")
    captured = {}

    def start_response(status, headers):
        captured["status"] = status
        captured["headers"] = dict(headers)

    body = b"".join(
        application(
            {"REQUEST_METHOD": method, "PATH_INFO": path_info, "QUERY_STRING": query},
            start_response,
        )
    )
    return captured["status"], captured["headers"], json.loads(body.decode("utf-8"))


def test_get_jobs_filters_by_city_and_role():
    status, headers, jobs = _call("/jobs?city=Pune&q=analyst")
    assert status == "200 OK"
    assert headers["Content-Type"].startswith("application/json")
    assert jobs
    dates = [job["posted_on"] for job in jobs]
    assert dates == sorted(dates, reverse=True)
    for job in jobs:
        assert job["city"] == "Pune"
        assert "analyst" in job["title"].casefold()
        assert job["experience"].lower() != "5+ years"


def test_get_jobs_without_filters_returns_a_json_list():
    status, _, jobs = _call("/jobs")
    assert status == "200 OK"
    assert isinstance(jobs, list)
    assert jobs


def test_unknown_route_and_method():
    status, _, body = _call("/missing")
    assert status == "404 Not Found"
    assert body["error"] == "Not found"

    status, headers, body = _call("/jobs", method="POST")
    assert status == "405 Method Not Allowed"
    assert headers["Allow"] == "GET"
    assert body["error"] == "Method not allowed"


def test_unexpected_error_returns_500(monkeypatch):
    def boom(path):
        raise RuntimeError("disk failed")

    monkeypatch.setattr("jobfeed.server.load", boom)
    status, _, body = _call("/jobs?city=Pune")
    assert status == "500 Internal Server Error"
    assert body["error"] == "Internal server error"
