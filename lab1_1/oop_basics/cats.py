from __future__ import annotations


class Cat:
    """Простой класс кота для демонстрации инкапсуляции."""

    def __init__(self, name: str, color: str) -> None:
        self._name = name
        self._color = color

    def get_name(self) -> str:
        return self._name

    def get_color(self) -> str:
        return self._color

    def say_hello(self) -> str:
        return f"Мяу, меня зовут {self._name}, я {self._color}."


__all__ = ["Cat"]
