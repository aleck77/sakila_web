# Sakila Search & Analytics

A small full-stack analytics project: search a sample film catalog, then see how those searches turn into aggregate signals. The application grew out of a Python and database course project.

## What you can do

- Search by title keyword, by genre and release-year range, or by rating.
- Page through matching films.
- Open the statistics page to inspect popular keyword and genre searches and recent activity. These are **search events**, not film rentals, sales, or proof of demand.

```text
Browser → FastAPI + Jinja2 → MySQL / Sakila catalog
                   │
                   └── search events → MongoDB → /stats
```

## Run the current development configuration

**Prerequisites:** a working Docker Engine with Compose, a reachable MySQL instance initialized with sample Sakila data, and a reachable MongoDB instance for demo search events. Use only disposable, non-production credentials and data. For MySQL, use an account with read access to the sample catalog. The current Compose files do **not** create either database.

1. Copy [.env.example](.env.example) to a local `.env` and configure the MySQL and MongoDB connections. Never commit `.env`.
2. Read [docker-compose.local.yml](docker-compose.local.yml) and review which ports it publishes before running it. Use this existing profile only in an isolated development environment; it is not the recommended public demo profile.
3. Validate the Compose configuration with `docker compose -f docker-compose.local.yml config --quiet`. With the prerequisites met, run `docker compose -f docker-compose.local.yml up --build` and open the local address configured by Traefik. Do not copy this command to a production host.
4. Search the sample catalog, then open `/stats` and verify the corresponding counters. Stop the containers with `docker compose -f docker-compose.local.yml down`.

The [VPS Compose file](docker-compose.yml) assumes an existing external network, existing Traefik configuration and a configured certificate resolver. It is not a standalone installer. A self-contained local demo and clean-clone test are planned; this README does not claim that they already exist.

## Project map

- [web_app.py](web_app.py): FastAPI routes, search flows and statistics.
- [templates/](templates/): Jinja2 search and statistics pages.
- [mysql_connector.py](mysql_connector.py): Sakila catalog access.
- [mongo_connector.py](mongo_connector.py), [log_writer.py](log_writer.py), [log_stats.py](log_stats.py): search-event storage and aggregation.

No production data or live hosting is required to understand this case. Use the official [Sakila sample database documentation](https://dev.mysql.com/doc/sakila/en/) when preparing a disposable dataset.

## Offline SQLite catalog demo

The normal web deployment still uses MySQL and MongoDB. This standalone demo exercises the same catalog methods on four fictional tables. The rows were written for this demo, not copied from the training server. The source is `demo/seed.sql`; generate the database locally rather than tracking a binary. Python 3 only; no packages, network, credentials, or Docker.

```bash
python3 -B demo/build_sqlite.py /tmp/sakila-demo.sqlite
python3 -B -m unittest discover -s tests
```

## Run the offline web demo

With the Python dependencies installed, choose the explicit demo mode. It creates a synthetic SQLite catalog and stores search events in local JSON Lines. The default production mode is still MySQL and MongoDB. No school or cloud database is contacted in demo mode.

```bash
SAKILA_MODE=demo python -m uvicorn web_app:app --host 127.0.0.1 --port 8000
python -B demo/smoke_web.py
```

Use a single worker and localhost. The `.sakila-demo/` directory is ignored by Git; set `SAKILA_DEMO_DIR` to choose another runtime location. The JSONL file contains local search terms and per-page result counts and is not an analytics service or a file to publish.
