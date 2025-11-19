from __future__ import annotations

from dataclasses import dataclass, fields
from typing import ClassVar, TypeVar, Type

from app.services.db import Database


T = TypeVar("T", bound="ActiveRecord")


@dataclass
class ActiveRecord:
    """
    Простейший Active Record на базе sqlite.
    """

    table_name: ClassVar[str]
    id: int | None = None

    @classmethod
    def _db(cls) -> Database:
        return Database()

    @classmethod
    def find_by_id(cls: Type[T], id_: int) -> T | None:
        rows = cls._db().query(f"SELECT * FROM {cls.table_name} WHERE id = ?", (id_,))
        if not rows:
            return None
        return cls(**dict(rows[0]))

    @classmethod
    def find_all(cls: Type[T]) -> list[T]:
        rows = cls._db().query(f"SELECT * FROM {cls.table_name}")
        return [cls(**dict(row)) for row in rows]

    def save(self) -> int:
        db = self._db()
        data = {
            f.name: value
            for f in fields(self)
            if f.init
            and f.name != "id"
            and (value := getattr(self, f.name)) is not None
        }
        if self.id is None:
            columns = ", ".join(data.keys())
            placeholders = ", ".join("?" for _ in data)
            sql = f"INSERT INTO {self.table_name} ({columns}) VALUES ({placeholders})"
            new_id = db.execute(sql, data.values())
            self.id = new_id
            return new_id

        set_clause = ", ".join(f"{k} = ?" for k in data.keys())
        sql = f"UPDATE {self.table_name} SET {set_clause} WHERE id = ?"
        db.execute(sql, list(data.values()) + [self.id])
        return self.id

    def delete(self) -> None:
        """Удаляет запись из базы по id."""
        if self.id is None:
            return
        self._db().execute(f"DELETE FROM {self.table_name} WHERE id = ?", (self.id,))
        self.id = None
