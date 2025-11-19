from __future__ import annotations

from dataclasses import dataclass
from typing import ClassVar, List

from .base import ActiveRecord
from .user import User


@dataclass
class Comment(ActiveRecord):
    table_name: ClassVar[str] = "comments"

    author_id: int = 0
    article_id: int = 0
    text: str = ""
    created_at: str | None = None

    @classmethod
    def find_by_article_id(cls, article_id: int) -> List["Comment"]:
        rows = cls._db().query(
            f"SELECT * FROM {cls.table_name} WHERE article_id = ? ORDER BY created_at ASC",
            (article_id,),
        )
        return [cls(**dict(row)) for row in rows]

    def get_author(self) -> User | None:
        return User.find_by_id(self.author_id)
