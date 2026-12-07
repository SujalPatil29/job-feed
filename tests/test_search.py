from jobfeed.feed import load, search, fresher_feed
from app import app


def test_search_city_and_role():
    jobs = load()
    out = search(jobs, city="Pune", role_contains="analyst")
    assert out, "expected at least one Pune analyst"
    assert all(j["city"] == "Pune" and "analyst" in j["title"].lower() for j in out)


def test_search_city_alias_and_case():
    jobs = load()
    assert search(jobs, city="bangalore") == search(jobs, city="BENGALURU")


def test_search_newest_first():
    dates = [j["posted_on"] for j in search(load())]
    assert dates == sorted(dates, reverse=True)


def test_fresher_only_flag():
    jobs = load()
    assert len(search(jobs, fresher_only=False)) > len(search(jobs))
    assert len(search(jobs)) == len(fresher_feed(jobs))


def test_no_duplicates_in_feed():
    keys = [(j["company"].lower(), j["title"].lower(), j["city"]) for j in search(load())]
    assert len(keys) == len(set(keys))


def test_endpoint():
    r = app.test_client().get("/jobs?city=Pune&q=analyst")
    assert r.status_code == 200
    data = r.get_json()
    assert data and all(j["city"] == "Pune" for j in data)
    dates = [j["posted_on"] for j in data]
    assert dates == sorted(dates, reverse=True)
