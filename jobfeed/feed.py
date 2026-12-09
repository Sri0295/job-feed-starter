"""Tiny job feed for freshers. Read data/jobs.json, clean it, and filter it."""
import json
import re

CITY_ALIASES = {
    "bangalore": "Bengaluru",
    "gurgaon": "Gurugram",
    "delhi": "New Delhi",
    "navi mumbai": "Mumbai",
}


def load(path="data/jobs.json"):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def normalize_city(city):
    """Map nicknames to a canonical city name. Matching ignores case."""
    c = (city or "").strip()
    key = c.casefold()
    if key in CITY_ALIASES:
        return CITY_ALIASES[key]
    return c.title()


def min_years(experience):
    """Smallest number of years a post accepts. 'Fresher'/'Internship' = 0."""
    e = "" if experience is None else str(experience).lower()
    if "fresher" in e or "intern" in e:
        return 0
    nums = [int(n) for n in re.findall(r"\d+", e)]
    return min(nums) if nums else None


def is_fresher(job):
    """A post is for freshers if it accepts 0 or 1 years."""
    if not isinstance(job, dict):
        return False
    y = min_years(job.get("experience"))
    return y is not None and y <= 1


def _canonical_url(url):
    """Drop the query string and fragment so tracking links match the original."""
    if not url:
        return ""
    base = str(url).strip().split("#", 1)[0].split("?", 1)[0].rstrip("/")
    return base.casefold()


def _post_key(job):
    return (
        (job.get("company") or "").strip().casefold(),
        (job.get("title") or "").strip().casefold(),
        (job.get("city") or "").strip().casefold(),
    )


def dedupe(jobs):
    """Remove the same post listed twice (same company + title + city).

    Comparison ignores case. A URL that only differs by tracking parameters
    (anything after ``?``) is treated as the same posting.
    """
    seen_posts, seen_urls, out = set(), set(), []
    for job in jobs or []:
        if not isinstance(job, dict):
            continue
        post = _post_key(job)
        url = _canonical_url(job.get("url"))
        if post in seen_posts or (url and url in seen_urls):
            continue
        seen_posts.add(post)
        if url:
            seen_urls.add(url)
        out.append(job)
    return out


def _cleaned(job):
    """Shallow copy with a normalized city. Leaves the source dict unchanged."""
    return dict(job, city=normalize_city(job.get("city")))


def fresher_feed(jobs):
    return [_cleaned(job) for job in dedupe(jobs) if is_fresher(job)]


def search(jobs, city=None, role_contains=None, fresher_only=True):
    """Filter jobs by city and role. Does not modify ``jobs``.

    ``city`` matches the normalized city name, case-insensitively.
    ``role_contains`` is a case-insensitive substring of the job title.
    Blank or missing filters are ignored. With ``fresher_only`` (the default),
    only posts that accept 0 or 1 years are returned. Results are newest first.
    """
    if fresher_only:
        rows = fresher_feed(jobs)
    else:
        rows = [_cleaned(job) for job in dedupe(jobs)]

    city_name = (city or "").strip()
    role = (role_contains or "").strip()
    want_city = normalize_city(city_name).casefold() if city_name else None
    want_role = role.casefold() if role else None

    matched = []
    for job in rows:
        if want_city is not None and (job.get("city") or "").casefold() != want_city:
            continue
        title = job.get("title") or ""
        if want_role is not None and want_role not in title.casefold():
            continue
        matched.append(job)

    matched.sort(key=lambda job: job.get("posted_on") or "", reverse=True)
    return matched
