from pathlib import Path
from typing import Any, Dict, Optional

from .views import View
from ..models import Article


class NotFound(Exception):
    """Исключение для 404."""


class BaseController:
    def __init__(self, view: View) -> None:
        self.view = view

    def render(self, template: str, context: Optional[Dict[str, Any]] = None) -> str:
        return self.view.render(template, context or {})


class ArticlesController(BaseController):
    @classmethod
    def with_default_view(cls) -> "ArticlesController":
        templates_dir = Path(__file__).resolve().parent.parent / "templates"
        return cls(View(templates_dir))

    def show(self, id: str) -> str:
        article_id = int(id)
        article = Article.find_by_id(article_id)
        if article is None:
            raise NotFound(f"Article {article_id} not found")

        return self.render(
            "articles/show.html",
            {
                "article_id": article.id,
                "article_name": article.name,
                "article_text": article.text,
                "title": article.name,
            },
        )

    def edit(self, id: int, method: str, form_data: Dict[str, Any]) -> str:
        article = Article.find_by_id(id)
        if article is None:
            raise NotFound(f"Article {id} not found")

        if method == "GET":
            return self.render(
                "articles/edit.html",
                {
                    "article": article,
                    "title": "Редактирование статьи",
                },
            )

        if method == "POST":
            name = str(form_data.get("name", article.name))
            text = str(form_data.get("text", article.text))
            article.name = name
            article.text = text
            article.save()
            # Контроллер возвращает HTML, редирект реализуем на HTTP-слое при желании.
            return self.show(str(article.id))

        raise NotFound("Unsupported method")
