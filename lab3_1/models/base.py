from __future__ import annotations

from abc import ABC
from typing import Any, ClassVar, Dict, List, Optional, Type, TypeVar

from ..services.db import Database


T = TypeVar("T", bound="ActiveRecord")


class ActiveRecord(ABC):
    """
    Простейший Active Record.
    Потомки должны определить table_name и конструктор вида __init__(**row_dict).
    """

    table_name: ClassVar[str]

    @classmethod
    def _db(cls) -> Database:
        return Database.instance()

    @classmethod
    def find_by_id(cls: Type[T], id: int) -> Optional[T]:
        row = cls._db().query_one(f"SELECT * FROM {cls.table_name} WHERE id = ?", (id,))
        if row is None:
            return None
        return cls(**row)  # type: ignore[arg-type]

    @classmethod
    def find_all(cls: Type[T]) -> List[T]:
        rows = cls._db().query_all(f"SELECT * FROM {cls.table_name}")
        return [cls(**row) for row in rows]  # type: ignore[list-item]
