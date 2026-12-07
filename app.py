"""GET /jobs?city=Pune&q=analyst  ->  JSON list of fresher jobs, newest first."""
from flask import Flask, jsonify, request

from jobfeed.feed import load, search

app = Flask(__name__)
JOBS = load()

_FALSE = {"0", "false", "no", "off"}

@app.get("/jobs")
def jobs():
    fresher_only = request.args.get("fresher", "true").strip().lower() not in _FALSE
    results = search(
        JOBS,
        city=request.args.get("city"),
        role_contains=request.args.get("q"),
        fresher_only=fresher_only,
    )
    return jsonify(results)

@app.get("/")
def index():
    return jsonify({"endpoints": ["GET /jobs?city=Pune&q=analyst[&fresher=false]"]})

if __name__ == "__main__":
    app.run(debug=True)
