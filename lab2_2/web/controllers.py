from pathlib import Path
from typing import Any, Dict, Optional

from .views import View


class BaseController:
    def __init__(self, view: View) -> None:
        self.view = view

    def render(self, template: str, context: Optional[Dict[str, Any]] = None) -> str:
        context = dict(context or {})
        # На всякий случай гарантируем title по умолчанию
        context.setdefault("title", "Мой блог")
        return self.view.render(template, context)


class MainController(BaseController):
    @classmethod
    def with_default_view(cls) -> "MainController":
        templates_dir = Path(__file__).resolve().parent.parent / "templates"
        return cls(View(templates_dir))

    def say_hello(self, name: str) -> str:
        return self.render(
            "hello.html",
            {"name": name, "title": "Страница приветствия"},
        )

    def index(self) -> str:
        # Пример страницы без явного title => подставится "Мой блог"
        return self.render("hello.html", {"name": "Гость"})
