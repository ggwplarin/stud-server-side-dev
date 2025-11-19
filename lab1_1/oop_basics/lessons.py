from __future__ import annotations

from dataclasses import dataclass


@dataclass
class Lesson:
    title: str
    text: str
    homework: str


class PaidLesson(Lesson):
    def __init__(self, title: str, text: str, homework: str, price: float) -> None:
        super().__init__(title=title, text=text, homework=homework)
        self._price = float(price)

    @property
    def price(self) -> float:
        return self._price

    @price.setter
    def price(self, value: float) -> None:
        self._price = float(value)

    def __repr__(self) -> str:
        return (
            f"PaidLesson(title={self.title!r}, text={self.text!r}, "
            f"homework={self.homework!r}, price={self._price!r})"
        )


__all__ = ["Lesson", "PaidLesson"]
