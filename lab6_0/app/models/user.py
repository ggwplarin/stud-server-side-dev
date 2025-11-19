from __future__ import annotations

from dataclasses import dataclass
from typing import ClassVar

from .base import ActiveRecord


@dataclass
class User(ActiveRecord):
    table_name: ClassVar[str] = "users"

    # поля соответствуют колонкам таблицы users
    nickname: str = ""
    email: str = ""
    password_hash: str = ""
    role: str = "user"

    def get_nickname(self) -> str:
        return self.nickname

    def is_admin(self) -> bool:
        return self.role == "admin"
