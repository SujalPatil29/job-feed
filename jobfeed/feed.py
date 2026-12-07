"""Tiny job feed for freshers. Read data/jobs.json, clean it, and filter it."""
import json, os, re

CITY_ALIASES = {"bangalore": "Bengaluru", "gurgaon": "Gurugram", "delhi": "New Delhi", "navi mumbai": "Mumbai"}

_DEFAULT_PATH = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data", "jobs.json")

def load(path=_DEFAULT_PATH):
    with open(path) as f:
        return json.load(f)

def normalize_city(city):
    c = " ".join(city.split())  # trim and collapse inner whitespace
    return CITY_ALIASES.get(c.lower(), c.title())

def min_years(experience):
    """Smallest number of years a post accepts. 'Fresher'/'Internship' = 0."""
    e = experience.lower()
    if "fresher" in e or "intern" in e:
        return 0
    nums = re.findall(r"\d+", e)
    return int(nums[0]) if nums else None

def is_fresher(job):
    """A post is for freshers if it accepts 0 or 1 years."""
    y = min_years(job["experience"])
    return y is not None and y <= 1

def _norm_text(s):
    return " ".join(s.split()).lower()

def dedupe(jobs):
    """Remove the same post listed twice (same company + title + city).

    Comparison ignores case, extra whitespace and city aliases, so
    'bangalore' and 'Bengaluru' count as the same city. The URL is not part
    of the key, so tracking params like ?utm_source=... cannot create duplicates.
    """
    seen, out = set(), []
    for j in jobs:
        k = (_norm_text(j["company"]), _norm_text(j["title"]), normalize_city(j["city"]).lower())
        if k not in seen:
            seen.add(k)
            out.append(j)
    return out

def fresher_feed(jobs):
    return [dict(j, city=normalize_city(j["city"])) for j in dedupe(jobs) if is_fresher(j)]

def search(jobs, city=None, role_contains=None, fresher_only=True):
    """Filter the cleaned feed and return it newest first.

    city: matched after normalising, so 'bangalore' finds 'Bengaluru' posts.
    role_contains: case-insensitive substring of the job title.
    fresher_only: if False, all (deduped, city-normalised) posts are searched.
    """
    if fresher_only:
        results = fresher_feed(jobs)
    else:
        results = [dict(j, city=normalize_city(j["city"])) for j in dedupe(jobs)]

    if city and city.strip():
        wanted = normalize_city(city)
        results = [j for j in results if j["city"] == wanted]

    if role_contains and role_contains.strip():
        needle = _norm_text(role_contains)
        results = [j for j in results if needle in _norm_text(j["title"])]

    # Newest first; id breaks ties so the order is stable.
    results.sort(key=lambda j: j["id"])
    results.sort(key=lambda j: j["posted_on"], reverse=True)
    return results
