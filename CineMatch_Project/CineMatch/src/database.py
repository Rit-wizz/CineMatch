import sqlite3
from contextlib import contextmanager
from .config import DB_PATH

@contextmanager
def get_connection():
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(DB_PATH, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    try:
        yield conn
        conn.commit()
    finally:
        conn.close()

def init_db():
    with get_connection() as conn:
        conn.execute('''
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT NOT NULL UNIQUE COLLATE NOCASE,
                password_hash TEXT NOT NULL,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        conn.execute('''
            CREATE TABLE IF NOT EXISTS watchlist (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                movie_title TEXT NOT NULL,
                added_at TEXT DEFAULT CURRENT_TIMESTAMP,
                UNIQUE(user_id, movie_title),
                FOREIGN KEY(user_id) REFERENCES users(id) ON DELETE CASCADE
            )
        ''')

def create_user(username: str, password_hash: str):
    with get_connection() as conn:
        conn.execute(
            "INSERT INTO users(username, password_hash) VALUES (?, ?)",
            (username.strip(), password_hash)
        )

def get_user(username: str):
    with get_connection() as conn:
        return conn.execute(
            "SELECT id, username, password_hash FROM users WHERE username = ?",
            (username.strip(),)
        ).fetchone()

def add_to_watchlist(user_id: int, title: str):
    with get_connection() as conn:
        conn.execute(
            "INSERT OR IGNORE INTO watchlist(user_id, movie_title) VALUES (?, ?)",
            (user_id, title)
        )

def remove_from_watchlist(user_id: int, title: str):
    with get_connection() as conn:
        conn.execute(
            "DELETE FROM watchlist WHERE user_id = ? AND movie_title = ?",
            (user_id, title)
        )

def get_watchlist(user_id: int):
    with get_connection() as conn:
        rows = conn.execute(
            "SELECT movie_title, added_at FROM watchlist WHERE user_id = ? ORDER BY added_at DESC",
            (user_id,)
        ).fetchall()
        return [dict(row) for row in rows]
