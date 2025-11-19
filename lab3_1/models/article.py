from __future__ import annotations

from dataclasses import dataclass
from typing import Optional

from .base import ActiveRecord
from .user import User


@dataclass
class Article(ActiveRecord):
    id: int
    author_id: int
    name: str
    text: str
    created_at: str

    table_name = "articles"

    def __init__(
        self,
        id: int,
        author_id: int,
        name: str,
        text: str,
        created_at: str,
        **_: object,
    ) -> None:
        self.id = id
        self.author_id = author_id
        self.name = name
        self.text = text
        self.created_at = created_at

    def get_author(self) -> Optional[User]:
        return User.find_by_id(self.author_id)
