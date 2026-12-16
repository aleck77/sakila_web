"""Small, local JSONL event store for the single-worker demo."""
from collections import Counter
from datetime import datetime, timezone
import json
from pathlib import Path
from threading import Lock


class DemoEvents:
    def __init__(self, path: Path):
        self.path = path
        self.lock = Lock()

    def log_search(self, search_type, params, results_count):
        event = {
            "timestamp": datetime.now(timezone.utc).isoformat(timespec="seconds"),
            "search_type": search_type,
            "params": dict(params),
            "page_results_count": results_count,
        }
        with self.lock, self.path.open("a", encoding="utf-8") as fh:
            fh.write(json.dumps(event, ensure_ascii=False) + "\n")

    def _events(self):
        with self.lock:
            if not self.path.exists():
                return []
            with self.path.open(encoding="utf-8") as fh:
                return [json.loads(line) for line in fh if line.strip()]

    def get_top_keyword_searches(self, limit):
        counts = Counter(e["params"]["keyword"] for e in self._events() if e["search_type"] == "keyword")
        return [{"keyword": keyword, "count": count} for keyword, count in counts.most_common(limit)]

    def get_top_genre_searches(self, limit):
        def group(p):
            return p["category_name"], f'{p["year_from"]}-{p["year_to"]}'
        counts = Counter(group(e["params"]) for e in self._events() if e["search_type"] == "genre_years")
        return [{"category": key[0], "years": key[1], "count": count} for key, count in counts.most_common(limit)]

    def get_recent_searches(self, limit):
        def label(event):
            p = event["params"]
            match event["search_type"]:
                case "keyword":
                    return f'Keyword: {p["keyword"]}'
                case "genre_years":
                    return f'{p["category_name"]}, {p["year_from"]}-{p["year_to"]}'
                case "rating":
                    return f'Rating: {p["rating"]}'
            return ""
        return [{
            "timestamp": e["timestamp"], "type": e["search_type"],
            "query": label(e), "results_count": e["page_results_count"],
        } for e in list(reversed(self._events()))[:limit]]
