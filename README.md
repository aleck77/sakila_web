# Sakila · From a Python course project to an observable search app

**Current case: Catalogue search for a sales call** · [Six-slide PDF](presentation/Sakila-Catalog-Case-Preview.pdf) · [Watch the current Short on YouTube](https://www.youtube.com/shorts/X_0Nn2aRnQA) · [Download MP4](presentation/Sakila-Catalog-Motion-Preview.mp4)

The original technical walkthrough and its video are retained below.

**A possible use beyond films:** on a sales call, a customer may know what a device needs to do, but not its model number. The same search workflow could help the rep narrow a large catalogue. This demo searches fictional films and logs queries; product comparison, stock checks and links to customer records are proposed extensions, not implemented features.

My final project for the Python Fundamentals + Databases module was a film search tool that ran in the terminal. After the defense, I kept the search and data model and built a web application around them. The portfolio version now runs without a school account or my own server, so someone else can try the same search-to-statistics flow.

- [Six-slide portfolio presentation (PDF)](presentation/Sakila-Portfolio-Final.pdf)
- [Watch the earlier technical walkthrough on YouTube](https://www.youtube.com/shorts/H1EKvhiFUew) or [download the original MP4](presentation/Sakila-Motion-Final.mp4).

## What I presented, and what I added

I checked this split against the course brief and the defense notebook.

| Stage | What it covered |
| --- | --- |
| **Required by the course brief** | Build an interactive Python CLI on the MySQL Sakila catalog. Search by a fragment of the title or by genre and year range, show results in pages of ten, log searches in MongoDB, and display up to five popular or recent searches. The brief also called for clear error handling and modular, readable code. |
| **Optional enhancement in my defense version** | I implemented the rating filter, which the brief explicitly suggested as an optional improvement. It was already in the console project I presented, before the web version. |
| **My initiative after the defense** | I wrapped the search engine in FastAPI and built browser screens with Jinja2, including paginated results and a statistics page. I packaged the service with Docker and Compose for a prepared VPS, using Traefik for routing and HTTPS. The supplied Compose files assume existing databases; the VPS profile also assumes an existing proxy and network. |
| **Portfolio adaptation · reproducible demo** | The same catalog query methods now work against a small, fictional SQLite fixture. A local JSON Lines store replaces MongoDB in demo mode and feeds the same statistics screen. No school database rows, credentials, cloud accounts or Docker are needed to run the demo. The original MySQL and MongoDB mode remains available separately. |

The main design decision was to keep **catalog records and search activity separate**. A film is part of the catalog. A search event describes what someone tried to find, even if the search returned nothing. That second stream makes it possible to investigate gaps in discoverability without changing the catalog.

```text
Browser → FastAPI / Jinja2 → shared catalog queries → MySQL  |  SQLite (demo)
                         └→ search event → MongoDB  |  JSONL (demo) → /stats
```

## Run it and see the whole flow

Open the home page, search for `Trail`, then open **Statistics**. On a fresh demo, three fictional films appear, one event is appended, and the `Trail` search counter goes from 0 to 1. For an empty result, try `NotInCatalog`.

```bash
python -m venv .venv
source .venv/bin/activate              # Windows PowerShell: .venv\Scripts\Activate.ps1
python -m pip install -r requirements-demo.txt
SAKILA_MODE=demo python -m uvicorn web_app:app --host 127.0.0.1 --port 8000
```

Open <http://127.0.0.1:8000>. For Windows PowerShell, set `$env:SAKILA_MODE = 'demo'` separately before the last command. On Ubuntu/WSL, use the Bash commands as shown. Demo starts with single-worker localhost settings, builds [four fictional catalog tables](demo/seed.sql), and writes generated data under the Git-ignored `.sakila-demo/` directory by default.

### Reproduce the checks

```bash
python -B -m unittest discover -s tests
python -B demo/smoke_web.py
```

The first command checks catalog queries, including pagination and no matches. The second starts a separate FastAPI instance with an empty event log, exercises the keyword, genre and rating paths over HTTP, and checks the events and the rendered aggregates. On HP / WSL, five catalog tests and the HTTP smoke test passed. The portfolio verification did not re-test a live MySQL/MongoDB deployment or the VPS.

## Where I would take it next

These are **proposed extensions**, not implemented features.

| Question | Extension | What would make it useful |
| --- | --- | --- |
| **Where does search fail to find anything?** | Keep the existing `page_results_count`, add `total_matches`, then query the JSONL with [DuckDB](https://duckdb.org/docs/stable/data/json/loading_json). Plot a breakdown by search mode in [Streamlit](https://docs.streamlit.io/develop/concepts/design/charts), or export aggregates to CSV for Power BI. | Distinguish a true zero-match search from a page past the end of a valid result set. Show counts as well as rates and label all demo events synthetic. |
| **Can I make the catalog easier to search?** | Compare existing title matching with [SQLite FTS5](https://www.sqlite.org/fts5.html) over title and description. Keep the same interface and filters. | Compare top results for a small set of labeled queries. This is relevance testing, not a claim that the ranking improved on real users. |
| **Can another tool use the same catalog?** | Add explicit JSON endpoints to the existing FastAPI app with typed request and response models. Feed a notebook, lightweight dashboard or availability UI from the same catalog. | Demonstrate that the CLI, website and a second interface agree on results, without duplicating the search rules. |

I would start with **searches with zero matches**. The existing statistics tell you what was searched most often. A separate zero-match view would answer the next question: **what did people look for but not find?** Pagination must not count as a failed search. Search events do not measure film rentals, sales or demand on their own.

## Code map and deployment notes

- [web_app.py](web_app.py), [templates/](templates/): browser flows and statistics.
- [catalog_queries.py](catalog_queries.py), [mysql_connector.py](mysql_connector.py), [demo_catalog.py](demo_catalog.py): shared catalog queries and the two storage adapters.
- [mongo_connector.py](mongo_connector.py), [log_stats.py](log_stats.py), [demo_events.py](demo_events.py): event persistence and aggregation.
- [docker-compose.local.yml](docker-compose.local.yml), [VPS Compose](docker-compose.yml): the original container configurations, not required for the offline demo.

For the original mode, provide your own disposable MySQL Sakila and MongoDB instances and use [.env.example](.env.example) as a template. Do not commit configuration values or generated JSONL files. The demo log may include the search text entered locally, so use fictional queries and do not expose the demo publicly as-is.
