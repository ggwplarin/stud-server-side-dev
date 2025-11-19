from __future__ import annotations

from datetime import datetime
from typing import Any, Dict

from app.models.article import Article
from app.models.comment import Comment

from .base import BaseController, Redirect


class CommentsController(BaseController):
    def create(self, id: int, method: str, form_data: Dict[str, Any]) -> Any:
        self.require_user()
        article = Article.find_by_id(id)
        if not article:
            return self.render("errors/404.html", {"title": "Не найдено"})

        text = form_data.get("text", "").strip()
        if not text:
            return Redirect(f"/articles/{article.id}")

        current_user = self.current_user
        author_id: int = (
            current_user.id  # type: ignore[union-attr]
            if current_user is not None and current_user.id is not None
            else 1
        )

        comment = Comment(author_id=author_id, article_id=article.id or 0, text=text)
        comment.created_at = datetime.utcnow().isoformat()
        comment.save()
        return Redirect(f"/articles/{article.id}#comment{comment.id}")

    def edit(self, id: int, method: str, form_data: Dict[str, Any]) -> Any:
        user = self.require_user()
        comment = Comment.find_by_id(id)
        if not comment:
            return self.render("errors/404.html", {"title": "Не найдено"})

        if not (
            getattr(user, "is_admin", lambda: False)() or comment.author_id == user.id
        ):
            raise PermissionError("Можно редактировать только свои комментарии")

        if method == "GET":
            return self.render(
                "comments/edit.html",
                {"comment": comment, "title": "Редактирование комментария"},
            )

        comment.text = form_data.get("text", comment.text)
        comment.save()
        return Redirect(f"/articles/{comment.article_id}#comment{comment.id}")

