"""Network-free catalog backed by a deterministic SQLite fixture."""
from contextlib import contextmanager, closing
from pathlib import Path
import sqlite3

from catalog_queries import CatalogQueries


class SQLiteCatalog(CatalogQueries):
    """Open the generated catalog read-only for each query."""

    def __init__(self, path: Path):
        self.path = Path(path).resolve()

    @contextmanager
    def _cursor(self):
        with closing(sqlite3.connect(self.path.as_uri() + "?mode=ro", uri=True)) as conn:
            conn.row_factory = sqlite3.Row
            with closing(conn.cursor()) as cur:
                yield _SQLiteCursor(cur)


class _SQLiteCursor:
    def __init__(self, cursor):
        self.cursor = cursor

    def execute(self, query, params=()):
        self.cursor.execute(query.replace("%s", "?"), params)

    def fetchall(self):
        return [dict(row) for row in self.cursor.fetchall()]

    def fetchone(self):
        row = self.cursor.fetchone()
        return None if row is None else dict(row)
