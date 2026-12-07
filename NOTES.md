# NOTES
**What broke:** (1) `normalize_city` looked up aliases case-sensitively, so "Bangalore" never became "Bengaluru".
(2) `min_years` used the LAST number, so "0-2 yrs" read as 2 and "1-3 years" as 3: freshers were dropped.
(3) `dedupe` keyed on raw strings, so case, spacing and city aliases made duplicates look unique.
**What I changed:** `min_years` takes the first number; city lookup uses `.lower()`; `dedupe` normalises company, title and city (URL is not in the key, so `utm_` params can't matter). The feed went from 132 to 164 fresher posts. Tests untouched.
**Added:** `search(jobs, city, role_contains, fresher_only)` in `feed.py` (newest first, city aliases work, case-insensitive) and Flask `GET /jobs?city=Pune&q=analyst` in `app.py` (+ optional `fresher=false`). Own tests in `tests/test_search.py`.
**Threw away:** parsing and stripping URL tracking params (not needed once URL is out of the key); a `{count, jobs}` response wrapper (kept a plain JSON list); a DB or cache (325 rows load once in memory).
**Assumption to flag:** "Navi Mumbai" maps to "Mumbai" via the existing alias table; I left that as given.
