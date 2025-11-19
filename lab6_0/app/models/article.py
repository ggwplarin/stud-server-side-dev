from __future__ import annotations

from dataclasses import dataclass
from typing import ClassVar, List

from .base import ActiveRecord
from .comment import Comment
from .user import User


@dataclass
class Article(ActiveRecord):
    table_name: ClassVar[str] = "articles"

    author_id: int = 0
    name: str = ""
    text: str = ""
    created_at: str | None = None

    def get_author(self) -> User | None:
        return User.find_by_id(self.author_id)

    def get_comments(self) -> List[Comment]:
        return Comment.find_by_article_id(self.id or 0)
