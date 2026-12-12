"""Save the books in a SQLite database (a single file: books.db) and read them back."""

import sqlite3
from datetime import datetime
from pathlib import Path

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
    """Return how many books are saved."""
    with connect() as db:
        return db.execute("SELECT COUNT(*) FROM books").fetchone()[0]
