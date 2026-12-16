"""Build the SQLite demo from original fictional fixtures (stdlib only)."""
import argparse
from contextlib import closing
from pathlib import Path
import sqlite3


def build(out: Path):
    seed = Path(__file__).with_name("seed.sql").read_text(encoding="utf-8")
    # Exclusive creation prevents accidentally replacing a user's database.
    out.touch(exist_ok=False)
    try:
        with closing(sqlite3.connect(out)) as conn:
            conn.executescript(seed)
            if conn.execute("PRAGMA foreign_key_check").fetchall():
                raise ValueError("Invalid demo foreign keys")
    except Exception:
        out.unlink()
        raise


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    build(parser.parse_args().output)
