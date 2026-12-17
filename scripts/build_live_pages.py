"""Generate a GitHub Pages bundle for the real Idea Culture API."""
import json
import os
from pathlib import Path
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "online" / "public" / "experience"
OUT = ROOT / "_pages"
endpoint = os.environ.get("IDEA_API_URL", "")
url = urlsplit(endpoint)
if (url.scheme != "https" or not url.hostname or url.username or url.password
        or url.path != "/api/idea" or url.query or url.fragment
        or not url.hostname.endswith(".workers.dev")):
    raise SystemExit("IDEA_API_URL must be an HTTPS workers.dev URL ending in /api/idea.")

app = (SRC / "app.js").read_text(encoding="utf-8")
needle = "fetch('/api/idea',"
if app.count(needle) != 1:
    raise SystemExit("The expected idea request was not found exactly once.")
app = app.replace(needle, "fetch(" + json.dumps(endpoint) + ",", 1)

OUT.mkdir(exist_ok=True)
(OUT / "index.html").write_bytes((SRC / "index.html").read_bytes())
(OUT / "app.js").write_text(app, encoding="utf-8")
(OUT / ".nojekyll").touch()
