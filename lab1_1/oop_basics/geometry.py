from __future__ import annotations

from math import pi
from typing import Protocol, runtime_checkable, Any


@runtime_checkable
class CalculateSquare(Protocol):
    def calc_square(self) -> float:  # pragma: no cover - сигнатура протокола
        ...


class Circle:
    def __init__(self, radius: float) -> None:
        self.radius = float(radius)

    def calc_square(self) -> float:
        return pi * self.radius * self.radius


class Rectangle:
    def __init__(self, width: float, height: float) -> None:
        self.width = float(width)
        self.height = float(height)

    def calc_square(self) -> float:
        return self.width * self.height


def print_square(obj: Any) -> str:
    """Формирует строку с информацией о площади и печатает её.

    Возвращает эту строку для удобства тестирования.
    """
    class_name = obj.__class__.__name__
    if isinstance(obj, CalculateSquare):
        value = obj.calc_square()
        message = f"Объект класса {class_name}, площадь = {value}"
    else:
        message = f"Объект класса {class_name} не реализует интерфейс CalculateSquare."
    print(message)
    return message


__all__ = ["CalculateSquare", "Circle", "Rectangle", "print_square"]
