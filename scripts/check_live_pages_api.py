"""Verify browser preflight and one real, non-sensitive idea before publishing."""
import json
import os
import urllib.request

endpoint = os.environ["IDEA_API_URL"]
origin = "https://9052g.github.io"


def check_cors(response):
    if response.headers.get("Access-Control-Allow-Origin") != origin:
        raise SystemExit("Worker does not permit GitHub Pages to read its responses.")


preflight = urllib.request.Request(endpoint, method="OPTIONS", headers={
    "Origin": origin,
    "Access-Control-Request-Method": "POST",
    "Access-Control-Request-Headers": "content-type",
})
with urllib.request.urlopen(preflight, timeout=15) as response:
    check_cors(response)
    if "POST" not in response.headers.get("Access-Control-Allow-Methods", ""):
        raise SystemExit("Worker does not allow cross-origin POST.")
    if "content-type" not in response.headers.get("Access-Control-Allow-Headers", "").lower():
        raise SystemExit("Worker does not allow the Content-Type header.")

idea = urllib.request.Request(
    endpoint, method="POST",
    data=json.dumps({"words": ["rain", "topology"], "language": "en"}).encode(),
    headers={"Origin": origin, "Content-Type": "application/json"},
)
with urllib.request.urlopen(idea, timeout=35) as response:
    check_cors(response)
    result = json.load(response)
    if not all(isinstance(result.get(key), str) and result[key].strip() for key in ("name", "idea")):
        raise SystemExit("Worker did not generate a usable idea.")
