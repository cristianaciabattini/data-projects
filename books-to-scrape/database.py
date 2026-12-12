"""Save the books in a SQLite database (a single file: books.db) and read them back."""

import sqlite3
from datetime import datetime
from pathlib import Path

import pandas as pd

# books.db is created next to this file (it is excluded from Git: see .gitignore)
DB_PATH = Path(__file__).parent / "books.db"


def connect():
    """Open the database file (SQLite creates it if it does not exist yet)."""
    return sqlite3.connect(DB_PATH)


def create_table():
    """Create the books table, only if it does not exist yet."""
    with connect() as db:
        db.execute("""
            CREATE TABLE IF NOT EXISTS books (
                id           INTEGER PRIMARY KEY AUTOINCREMENT,
                title        TEXT NOT NULL,
                category     TEXT NOT NULL,
                price        REAL NOT NULL,
                rating       INTEGER NOT NULL,
                availability TEXT,
                image_url    TEXT,
                book_url     TEXT NOT NULL UNIQUE,   -- each book has a different link
                scraped_at   TEXT NOT NULL           -- when the book was collected
            )
        """)


def save_books(books):
    """Save the books. A book that is already there (same book_url) is updated, not duplicated."""
    now = datetime.now().isoformat(timespec="seconds")      # e.g. "2026-12-12T17:05:00"
    rows = [
        (b["title"], b["category"], b["price"], b["rating"],
         b["availability"], b["image_url"], b["book_url"], now)
        for b in books
    ]
    with connect() as db:
        # The ? are placeholders: the values are passed separately, never pasted
        # into the SQL text (this prevents SQL injection, e.g. a title with ' in it).
        db.executemany("""
            INSERT INTO books (title, category, price, rating, availability, image_url, book_url, scraped_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            ON CONFLICT(book_url) DO UPDATE SET
                title        = excluded.title,
                category     = excluded.category,
                price        = excluded.price,
                rating       = excluded.rating,
                availability = excluded.availability,
                image_url    = excluded.image_url,
                scraped_at   = excluded.scraped_at
        """, rows)


def count_books():
    """Return how many books are saved (0 if the table does not exist yet)."""
    if not DB_PATH.exists():
        return 0
    with connect() as db:
        exists = db.execute(
            "SELECT COUNT(*) FROM sqlite_master WHERE type = 'table' AND name = 'books'"
        ).fetchone()[0]
        return db.execute("SELECT COUNT(*) FROM books").fetchone()[0] if exists else 0


# ---------- Reading, used by the interface (app.py) ----------

def get_categories():
    """Return the list of categories in alphabetical order."""
    with connect() as db:
        rows = db.execute("SELECT DISTINCT category FROM books ORDER BY category").fetchall()
    return [row[0] for row in rows]


def get_price_range():
    """Return the lowest and the highest price."""
    with connect() as db:
        return db.execute("SELECT MIN(price), MAX(price) FROM books").fetchone()


def search_books(title="", category=None, min_price=0, max_price=1000, min_rating=1):
    """Return the books that match the filters, as a table (pandas DataFrame)."""
    # In LIKE, % means "any text" and _ means "any character". If the user types them,
    # put a \ in front so that SQL reads them as normal characters (ESCAPE '\').
    safe_title = title.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_")
    sql = """
        SELECT title, category, price, rating, book_url
        FROM books
        WHERE title LIKE ? ESCAPE '\\' AND price BETWEEN ? AND ? AND rating >= ?
    """
    params = [f"%{safe_title}%", min_price, max_price, min_rating]   # %...% = anywhere in the title
    if category:                                                # no category = all categories
        sql += " AND category = ?"
        params.append(category)
    sql += " ORDER BY title"
    with connect() as db:
        return pd.read_sql_query(sql, db, params=params)


def count_by_category(limit=10):
    """Return the categories with the most books (for the chart)."""
    sql = """
        SELECT category, COUNT(*) AS books
        FROM books
        GROUP BY category
        ORDER BY books DESC
        LIMIT ?
    """
    with connect() as db:
        return pd.read_sql_query(sql, db, params=[limit])
