"""Verify the actual local FastAPI application over HTTP; no external database."""
import json
import os
from pathlib import Path
import socket
import subprocess
import sys
import tempfile
import time
from urllib.error import URLError
from urllib.request import urlopen

root = Path(__file__).resolve().parents[1]
with tempfile.TemporaryDirectory(prefix="sakila-smoke-") as temp:
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        port = sock.getsockname()[1]
    env = dict(os.environ, SAKILA_MODE="demo", SAKILA_DEMO_DIR=temp, PYTHONDONTWRITEBYTECODE="1")
    app = subprocess.Popen([sys.executable, "-m", "uvicorn", "web_app:app", "--host", "127.0.0.1", "--port", str(port)], cwd=root, env=env)
    try:
        def get(path):
            with urlopen(f"http://127.0.0.1:{port}{path}", timeout=2) as response:
                return response.read().decode("utf-8")
        for _ in range(40):
            try:
                assert "SQLite" in get("/")
                break
            except URLError:
                if app.poll() is not None:
                    raise RuntimeError("Demo server failed at startup") from None
                time.sleep(0.1)
        else:
            raise RuntimeError("Demo server did not start")
        stats = get("/stats")
        assert "Keyword: Trail" not in stats
        page = get("/api/search/keyword?q=Trail")
        assert all(title in page for title in ("Alpha Trail", "Beta Trail", "Gamma Trail"))
        events_file = Path(temp) / "searches.jsonl"
        events = [json.loads(line) for line in events_file.read_text(encoding="utf-8").splitlines()]
        assert len(events) == 1 and events[0]["page_results_count"] == 3
        stats = get("/stats")
        assert "Keyword: Trail" in stats and "<td>Trail</td><td>1</td>" in stats
        genre = get("/api/search/genre-years?category_id=1&year_from=2004&year_to=2006")
        assert "Alpha Trail" in genre and "Beta Trail" in genre and "Gamma Trail" not in genre
        rating = get("/api/search/rating?rating=PG")
        assert "The Quiet Observatory" in rating and "Gamma Trail" not in rating
        assert "Adventure (2004-2006)" in get("/stats")
        assert len(events_file.read_text(encoding="utf-8").splitlines()) == 3
        print("PASS: HTTP search, three JSONL events, live keyword and genre aggregates.")
    finally:
        app.terminate()
        app.wait(timeout=10)
