from __future__ import annotations

from .cats import Cat
from .geometry import Circle, Rectangle, print_square
from .humans import RussianHuman, EnglishHuman
from .lessons import PaidLesson


def demo_humans() -> None:
    print("=== Humans ===")
    ivan = RussianHuman("Иван")
    john = EnglishHuman("John")
    print(ivan.introduce_yourself())
    print(john.introduce_yourself())


def demo_cats() -> None:
    print("\n=== Cats ===")
    cats = [
        Cat("Мурзик", "рыжий"),
        Cat("Снежок", "белый"),
        Cat("Тень", "чёрный"),
    ]
    for cat in cats:
        print(cat.say_hello())


def demo_geometry() -> None:
    print("\n=== Geometry ===")
    circle = Circle(2.0)
    rect = Rectangle(3.0, 4.0)
    print_square(circle)
    print_square(rect)
    print_square("not a shape")  # демонстрация ветки без интерфейса


def demo_lessons() -> None:
    print("\n=== Lessons ===")
    paid = PaidLesson(
        title="Введение в ООП",
        text="Классы, объекты и наследование.",
        homework="Реализовать несколько собственных классов.",
        price=99.90,
    )
    print(paid)
    print(paid.__dict__)


def main() -> None:
    """Запускает все демонстрации подряд."""
    demo_humans()
    demo_cats()
    demo_geometry()
    demo_lessons()


if __name__ == "__main__":
    main()
