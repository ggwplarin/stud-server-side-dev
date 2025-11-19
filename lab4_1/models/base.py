from __future__ import annotations

from abc import ABC
from typing import Any, ClassVar, Dict, Optional, Type, TypeVar

from ..services import Database


T = TypeVar("T", bound="ActiveRecord")


class ActiveRecord(ABC):
    """
    Простейший Active Record с методом save().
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

    def to_dict(self) -> Dict[str, Any]:
        """
        Простейшее представление объекта как словаря.
        Потомки могут переопределить при необходимости.
        """
        return self.__dict__.copy()

    def save(self) -> None:
        data = self.to_dict()
        if "id" not in data:
            raise ValueError("save() ожидает наличие поля id")

        id_value = data.pop("id")
        if not data:
            return

        columns = ", ".join(f"{k} = ?" for k in data.keys())
        params = list(data.values()) + [id_value]

        self._db().execute(
            f"UPDATE {self.table_name} SET {columns} WHERE id = ?", params
        )
