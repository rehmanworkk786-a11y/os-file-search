"""Saves the text of each file in SQLite and searches it."""
import os
import sqlite3
from contextlib import closing
APP_DIR = os.path.join(os.environ.get("LOCALAPPDATA", os.path.expanduser("~")), "FileSearch")
os.makedirs(APP_DIR, exist_ok=True)
DB_PATH = os.path.join(APP_DIR, "index.db")


def _connect():
    # A new connection each time, so background threads work safely.
    connection = sqlite3.connect(DB_PATH, timeout=10)
    connection.execute(
        """CREATE TABLE IF NOT EXISTS files (
               path     TEXT PRIMARY KEY,
               content  TEXT NOT NULL,
               modified REAL NOT NULL,
               size     INTEGER NOT NULL
           )"""
    )
    return connection


def _clean(text):
    """Turn new lines and extra spaces into single spaces."""
    return " ".join(text.split())


def needs_indexing(path):
    """True if the file is new or has changed since we last saved it."""
    try:
        info = os.stat(path)
    except OSError:
        return False  # cannot open it, so skip it
    with closing(_connect()) as db:
        row = db.execute(
            "SELECT modified, size FROM files WHERE path = ?", (path,)
        ).fetchone()
    return row is None or row != (info.st_mtime, info.st_size)


def save_file(path, text):
    """Save (or update) the text of one file."""
    info = os.stat(path)
    with closing(_connect()) as db, db:
        db.execute(
            "INSERT OR REPLACE INTO files VALUES (?, ?, ?, ?)",
            (path, _clean(text), info.st_mtime, info.st_size),
        )


def find_text(keyword):
    """Return a list of (path, text) for files that contain the keyword."""
    keyword = _clean(keyword)
    if not keyword:
        return []
    # % and _ are special in SQL, so treat them as normal characters.
    safe = keyword.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_")
    with closing(_connect()) as db:
        rows = db.execute(
            "SELECT path, content FROM files WHERE content LIKE ? ESCAPE '\\'",
            (f"%{safe}%",),
        ).fetchall()
    return [(path, text) for path, text in rows if os.path.exists(path)]


def clear_index():
    """Delete everything we saved (the privacy option in our proposal)."""
    with closing(_connect()) as db, db:
        db.execute("DELETE FROM files")
