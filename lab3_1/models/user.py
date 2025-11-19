from __future__ import annotations

from dataclasses import dataclass

from .base import ActiveRecord


@dataclass
class User(ActiveRecord):
    id: int
    nickname: str
    email: str

    table_name = "users"

    def __init__(self, id: int, nickname: str, email: str, **_: object) -> None:
        self.id = id
        self.nickname = nickname
        self.email = email

    def get_nickname(self) -> str:
        return self.nickname
