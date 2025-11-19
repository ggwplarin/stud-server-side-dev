from __future__ import annotations

import sqlite3
from pathlib import Path
from typing import Any, Dict, Iterable, Optional


class _SingletonMeta(type):
    _instances: Dict[type, Any] = {}

    def __call__(cls, *args: Any, **kwargs: Any) -> Any:  # type: ignore[override]
        if cls not in cls._instances:
            cls._instances[cls] = super().__call__(*args, **kwargs)
        return cls._instances[cls]


class Database(metaclass=_SingletonMeta):
    """
    Примитивный singleton для работы с SQLite.
    Создаёт файл БД в каталоге проекта и инициализирует схему при первом запуске.
    """

    def __init__(self, db_path: Optional[Path] = None) -> None:
        if hasattr(self, "_initialized") and self._initialized:
            return

        base_dir = Path(__file__).resolve().parent.parent
        self._db_path = db_path or (base_dir / "db.sqlite3")
        self._conn = sqlite3.connect(self._db_path)
        self._conn.row_factory = sqlite3.Row
        self._initialized = True

        self._ensure_schema()

    @classmethod
    def instance(cls) -> "Database":
        return cls()

    def _ensure_schema(self) -> None:
        cur = self._conn.cursor()

        cur.execute(
            """
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nickname TEXT NOT NULL,
                email TEXT NOT NULL
            )
            """
        )

        cur.execute(
            """
            CREATE TABLE IF NOT EXISTS articles (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                author_id INTEGER NOT NULL,
                name TEXT NOT NULL,
                text TEXT NOT NULL,
                created_at TEXT NOT NULL,
                FOREIGN KEY (author_id) REFERENCES users(id)
            )
            """
        )

        # Простейшее наполнение, чтобы было что отображать.
        cur.execute("SELECT COUNT(*) FROM users")
        users_count = cur.fetchone()[0]
        if users_count == 0:
            cur.execute(
                "INSERT INTO users (nickname, email) VALUES (?, ?)",
                ("author1", "author1@example.com"),
            )
            cur.execute(
                "INSERT INTO users (nickname, email) VALUES (?, ?)",
                ("author2", "author2@example.com"),
            )

        cur.execute("SELECT COUNT(*) FROM articles")
        articles_count = cur.fetchone()[0]
        if articles_count == 0:
            cur.execute(
                """
                INSERT INTO articles (author_id, name, text, created_at)
                VALUES (?, ?, ?, datetime('now'))
                """,
                (
                    1,
                    "Первая статья",
                    "Текст первой статьи для демонстрации связи с пользователем.",
                ),
            )

        self._conn.commit()

    def query_one(
        self, sql: str, params: Iterable[Any] = ()
    ) -> Optional[Dict[str, Any]]:
        cur = self._conn.execute(sql, tuple(params))
        row = cur.fetchone()
        if row is None:
            return None
        return dict(row)

    def query_all(self, sql: str, params: Iterable[Any] = ()) -> list[Dict[str, Any]]:
        cur = self._conn.execute(sql, tuple(params))
        rows = cur.fetchall()
        return [dict(r) for r in rows]
