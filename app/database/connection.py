import os
import sqlite3

from pathlib import Path
from contextlib import contextmanager

ROOT = Path(__file__).resolve().parents[2]


def get_db_path():

    return Path(
        os.getenv(
            "SHOPASSIST_DB_PATH",
            str(ROOT / "shopassist.db")
        )
    ).resolve()


@contextmanager
def get_connection():

    db = sqlite3.connect(
        get_db_path(),
        timeout=10
    )

    db.row_factory = sqlite3.Row

    db.execute("PRAGMA foreign_keys = ON")

    try:

        with db:
            yield db

    finally:

        db.close()