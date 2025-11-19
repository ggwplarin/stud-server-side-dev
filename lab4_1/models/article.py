from __future__ import annotations

from dataclasses import dataclass

from .base import ActiveRecord


@dataclass
class Article(ActiveRecord):
    id: int
    name: str
    text: str
    created_at: str

    table_name = "articles"

    def __init__(
        self,
        id: int,
        name: str,
        text: str,
        created_at: str,
        **_: object,
    ) -> None:
        self.id = id
        self.name = name
        self.text = text
        self.created_at = created_at
