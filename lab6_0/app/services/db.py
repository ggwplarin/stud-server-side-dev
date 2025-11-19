from __future__ import annotations

import hashlib
import sqlite3
from pathlib import Path
from threading import Lock
from typing import Any, Iterable

from app.config import DB_PATH


class DbError(Exception):
    """Ошибки уровня БД."""


class Database:
    """
    Простейший singleton для работы с SQLite.
    """

    _instance: "Database | None" = None
    _lock = Lock()

    def __new__(cls, db_path: str | Path | None = None) -> "Database":
        if cls._instance is None:
            with cls._lock:
                if cls._instance is None:
                    cls._instance = super().__new__(cls)
                    cls._instance._init_connection(db_path or DB_PATH)
        return cls._instance

    def _init_connection(self, db_path: str | Path) -> None:
        self.db_path = Path(db_path)
        try:
            self.connection = sqlite3.connect(self.db_path)
            self.connection.row_factory = sqlite3.Row
            self._ensure_schema()
        except sqlite3.Error as exc:
            raise DbError(f"Ошибка при подключении к базе данных: {exc}") from exc

    def _ensure_schema(self) -> None:
        cur = self.connection.cursor()
        # users
        cur.execute(
            """
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nickname TEXT NOT NULL,
                email TEXT,
                password_hash TEXT,
                role TEXT
            );
            """
        )
        cur.execute("PRAGMA table_info(users);")
        cols = {row["name"] for row in cur.fetchall()}
        if "email" not in cols:
            cur.execute("ALTER TABLE users ADD COLUMN email TEXT;")
        if "password_hash" not in cols:
            cur.execute("ALTER TABLE users ADD COLUMN password_hash TEXT;")
        if "role" not in cols:
            cur.execute("ALTER TABLE users ADD COLUMN role TEXT;")
        # articles
        cur.execute(
            """
            CREATE TABLE IF NOT EXISTS articles (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                author_id INTEGER NOT NULL,
                name TEXT NOT NULL,
                text TEXT NOT NULL,
                created_at TEXT NOT NULL,
                FOREIGN KEY(author_id) REFERENCES users(id)
            );
            """
        )
        # comments
        cur.execute(
            """
            CREATE TABLE IF NOT EXISTS comments (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                author_id INTEGER NOT NULL,
                article_id INTEGER NOT NULL,
                text TEXT NOT NULL,
                created_at TEXT NOT NULL,
                FOREIGN KEY(author_id) REFERENCES users(id),
                FOREIGN KEY(article_id) REFERENCES articles(id)
            );
            """
        )
        self.connection.commit()
        self._ensure_seed_data()

    def _ensure_seed_data(self) -> None:
        cur = self.connection.cursor()
        cur.execute("SELECT COUNT(*) AS cnt FROM users;")
        if cur.fetchone()["cnt"] == 0:
            cur.execute(
                "INSERT INTO users (nickname, email, password_hash, role) "
                "VALUES (?, ?, ?, ?)",
                ("admin", "admin@example.com", self._hash_password("admin"), "admin"),
            )
            cur.execute(
                "INSERT INTO users (nickname, email, password_hash, role) "
                "VALUES (?, ?, ?, ?)",
                ("user", "user@example.com", self._hash_password("user"), "user"),
            )

        cur.execute("SELECT COUNT(*) AS cnt FROM articles;")
        if cur.fetchone()["cnt"] == 0:
            cur.execute(
                """
                INSERT INTO articles (author_id, name, text, created_at)
                VALUES (?, ?, ?, datetime('now'))
                """,
                (
                    1,
                    "Первая статья",
                    "Текст первой статьи.",
                ),
            )
        self.connection.commit()

    def _hash_password(self, password: str) -> str:
        """Простое SHA-256 хеширование пароля (для учебных целей)."""
        return hashlib.sha256(password.encode("utf-8")).hexdigest()

    def query(self, sql: str, params: Iterable[Any] | None = None) -> list[sqlite3.Row]:
        cur = self.connection.cursor()
        cur.execute(sql, tuple(params or ()))
        return cur.fetchall()

    def execute(self, sql: str, params: Iterable[Any] | None = None) -> int:
        cur = self.connection.cursor()
        cur.execute(sql, tuple(params or ()))
        self.connection.commit()
        return cur.lastrowid or 0
