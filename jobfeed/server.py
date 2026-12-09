"""Stdlib WSGI endpoint for the fresher job feed.

Run from the project root: ``python -m jobfeed.server``
"""
import json
from pathlib import Path
from urllib.parse import parse_qs
from wsgiref.simple_server import make_server

from jobfeed.feed import load, search

DATA_PATH = Path(__file__).resolve().parent.parent / "data" / "jobs.json"

_REASONS = {
    200: "OK",
    404: "Not Found",
    405: "Method Not Allowed",
    500: "Internal Server Error",
}


def _first_query(environ, name):
    raw = parse_qs(environ.get("QUERY_STRING") or "", keep_blank_values=True)
    values = raw.get(name)
    if not values:
        return None
    return values[0]



def _json(start_response, status, payload, extra_headers=None):
    body = json.dumps(payload).encode("utf-8")

    headers = [
        ("Content-Type", "application/json; charset=utf-8"),
        ("Content-Length", str(len(body))),

        # Allow the frontend to access the API
        ("Access-Control-Allow-Origin", "*"),
        ("Access-Control-Allow-Methods", "GET, OPTIONS"),
        ("Access-Control-Allow-Headers", "Content-Type"),
    ]

    if extra_headers:
        headers.extend(extra_headers.items())

    start_response(f"{status} {_REASONS[status]}", headers)

    return [body]



def application(environ, start_response):
    """GET /jobs?city=&q= returns fresher jobs as a JSON list, newest first."""
    method = (environ.get("REQUEST_METHOD") or "GET").upper()
    path = (environ.get("PATH_INFO") or "/").rstrip("/") or "/"
    try:
        if path != "/jobs":
            return _json(start_response, 404, {"error": "Not found"})
        if method == "OPTIONS":
            return _json(
                start_response,
                200,
                {},
                {"Allow": "GET, OPTIONS"},
    )
        if method != "GET":
            return _json(
                start_response,
                405,
                {"error": "Method not allowed"},
                {"Allow": "GET"},
            )
        city = _first_query(environ, "city")
        role = _first_query(environ, "q")
        jobs = search(load(DATA_PATH), city=city, role_contains=role, fresher_only=True)
        return _json(start_response, 200, jobs)
    except Exception:
        return _json(start_response, 500, {"error": "Internal server error"})


def main():
    server = make_server("127.0.0.1", 8000, application)
    print("Serving on http://127.0.0.1:8000/jobs")
    server.serve_forever()


if __name__ == "__main__":
    main()
