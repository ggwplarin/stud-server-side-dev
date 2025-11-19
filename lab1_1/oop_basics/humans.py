from __future__ import annotations

from abc import ABC, abstractmethod


class HumanAbstract(ABC):
    """Абстрактный человек с базовой логикой приветствия."""

    def __init__(self, name: str) -> None:
        self._name = name

    def get_name(self) -> str:
        return self._name

    @abstractmethod
    def get_greetings(self) -> str:
        """Возвращает слово-приветствие (Привет / Hello)."""

    @abstractmethod
    def get_my_name_is(self) -> str:
        """Возвращает фразу 'Меня зовут' / 'My name is'."""

    def introduce_yourself(self) -> str:
        """Собирает полную фразу знакомства."""
        return f"{self.get_greetings()}! {self.get_my_name_is()} {self._name}."


class RussianHuman(HumanAbstract):
    def get_greetings(self) -> str:
        return "Привет"

    def get_my_name_is(self) -> str:
        return "Меня зовут"


class EnglishHuman(HumanAbstract):
    def get_greetings(self) -> str:
        return "Hello"

    def get_my_name_is(self) -> str:
        return "My name is"


__all__ = ["HumanAbstract", "RussianHuman", "EnglishHuman"]
