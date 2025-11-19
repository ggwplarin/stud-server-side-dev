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
    Для стенда 4.1 достаточно одной таблицы articles.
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
            CREATE TABLE IF NOT EXISTS articles (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                text TEXT NOT NULL,
                created_at TEXT NOT NULL
            )
            """
        )

        cur.execute("SELECT COUNT(*) FROM articles")
        articles_count = cur.fetchone()[0]
        if articles_count == 0:
            cur.execute(
                """
                INSERT INTO articles (name, text, created_at)
                VALUES (?, ?, datetime('now'))
                """,
                (
                    "Статья для редактирования",
                    "Исходный текст статьи. Измените меня через форму редактирования.",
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

    def execute(self, sql: str, params: Iterable[Any] = ()) -> None:
        self._conn.execute(sql, tuple(params))
        self._conn.commit()
