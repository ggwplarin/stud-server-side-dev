from pathlib import Path
from typing import Any, Dict, Optional

from .views import View
from ..models.article import Article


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

        author = article.get_author()
        if author is None:
            raise NotFound(f"Author for article {article_id} not found")

        return self.render(
            "articles/show.html",
            {
                "article_name": article.name,
                "article_text": article.text,
                "author_nickname": author.get_nickname(),
                "title": article.name,
            },
        )
