# NOTES

1. **What broke:** Fresher filtering incorrectly handled experience ranges such as `0-2 yrs` and `1-3 years`.
2. City normalization and duplicate detection were case-sensitive, causing inconsistent results.
3. **What I changed:** Fixed experience parsing, city normalization, and case-insensitive duplicate detection in `jobfeed/feed.py`.
4. Added `search()` with city filtering, partial role matching, fresher-only filtering, and newest-first sorting.
5. Implemented the `GET /jobs` API endpoint using Python's standard-library WSGI server.
6. Built a mobile-first frontend using HTML, CSS, and vanilla JavaScript, with job cards, role search, and a city filter.
7. Connected the frontend to the backend and verified that job data loads successfully.
8. All 14 existing tests pass. No test files were modified.
9. **What I left out:** Avoided additional frameworks and unnecessary dependencies; used Python's standard library.
10. Deployment was not completed; the application was tested locally.