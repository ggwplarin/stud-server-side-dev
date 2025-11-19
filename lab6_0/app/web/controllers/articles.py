from __future__ import annotations

from datetime import datetime
from typing import Any, Dict

from app.models.article import Article
from app.models.comment import Comment
from app.models.user import User

from .base import BaseController, Redirect


def format_datetime(value: str | None) -> str:
    if not value:
        return "—"
    try:
        parsed = datetime.fromisoformat(value)
    except ValueError:
        return value
    return parsed.strftime("%d %b %Y, %H:%M")


class ArticlesController(BaseController):
    def index(self) -> str:
        articles = Article.find_all()
        rows = []
        current = self.current_user
        for a in articles:
            author = a.get_author()
            author_name = author.get_nickname() if author else "Аноним"
            created = format_datetime(a.created_at)
            can_manage = False
            if current is not None:
                if getattr(current, "is_admin", lambda: False)():
                    can_manage = True
                elif a.author_id == current.id:
                    can_manage = True

            actions_html = ""
            if can_manage:
                actions_html = (
                    f'<a class="link-muted" href="/articles/{a.id}/edit">Редактировать</a>'
                    f" · "
                    f'<form method="POST" action="/articles/{a.id}/delete" class="inline-form">'
                    f'<button type="submit" class="btn btn--ghost btn--sm">Удалить</button>'
                    f"</form>"
                )
            rows.append(
                "<tr>"
                f"<td><a class=\"article-title-link\" href=\"/articles/{a.id}\">{a.name}</a></td>"
                f"<td>{author_name}</td>"
                f"<td>{created}</td>"
                f"<td>{actions_html}</td>"
                "</tr>"
            )
        article_rows = "\n".join(rows)
        return self.render(
            "articles/index.html",
            {
                "articles": articles,
                "article_rows": article_rows,
                "title": "Статьи",
            },
        )

    def show(self, id: int) -> str:
        article = Article.find_by_id(id)
        if not article:
            return self.render("errors/404.html", {"title": "Не найдено"})

        comments = article.get_comments()
        comments_rows: list[str] = []
        current = self.current_user
        for c in comments:
            author = c.get_author()
            nickname = author.get_nickname() if author else "Аноним"
            can_edit = False
            if current is not None:
                if getattr(current, "is_admin", lambda: False)():
                    can_edit = True
                elif c.author_id == current.id:
                    can_edit = True

            actions_html = ""
            if can_edit:
                actions_html = (
                    f'<a class="link-muted" href="/comments/{c.id}/edit">Редактировать</a>'
                )
            comments_rows.append(
                "<tr>"
                f"<td>{nickname}</td>"
                f"<td>{c.text}</td>"
                f"<td>{actions_html}</td>"
                "</tr>"
            )
        author = article.get_author()
        author_name = author.get_nickname() if author else "Аноним"
        created_display = format_datetime(article.created_at)
        return self.render(
            "articles/show.html",
            {
                "article": article,
                "article_created": created_display,
                "comments_rows": "\n".join(comments_rows),
                "author_name": author_name,
                "title": article.name,
            },
        )

    def edit(self, id: int, method: str, form_data: Dict[str, Any]) -> Any:
        user = self.require_user()
        article = Article.find_by_id(id)
        if not article:
            return self.render("errors/404.html", {"title": "Не найдено"})

        if not (
            getattr(user, "is_admin", lambda: False)() or article.author_id == user.id
        ):
            raise PermissionError("Можно редактировать только свои статьи")

        if method == "GET":
            return self.render(
                "articles/edit.html",
                {"article": article, "title": f"Редактирование: {article.name}"},
            )

        article.name = form_data.get("name", article.name)
        article.text = form_data.get("text", article.text)
        article.save()
        return Redirect(f"/articles/{article.id}")

    def delete(self, id: int, method: str, form_data: Dict[str, Any]) -> Any:
        user = self.require_user()
        article = Article.find_by_id(id)
        if not article:
            return self.render("errors/404.html", {"title": "Не найдено"})

        if not (
            getattr(user, "is_admin", lambda: False)() or article.author_id == user.id
        ):
            raise PermissionError("Можно удалять только свои статьи")

        for comment in article.get_comments():
            comment.delete()

        article.delete()
        return Redirect("/articles")

    def create(self, method: str = "GET", form_data: Dict[str, Any] | None = None) -> Any:
        form_data = form_data or {}
        self.require_user()

        if method == "GET":
            return self.render(
                "articles/new.html",
                {"title": "Новая статья", "error": "", "name": "", "text": ""},
            )

        name = form_data.get("name", "").strip()
        text = form_data.get("text", "").strip()
        if not name or not text:
            return self.view.render(
                "articles/new.html",
                {
                    "title": "Новая статья",
                    "error": "Заполните заголовок и текст",
                    "name": name,
                    "text": text,
                },
            )

        author = self.current_user or User.find_by_id(1)
        author_id: int = (
            author.id  # type: ignore[union-attr]
            if author is not None and author.id is not None
            else 1
        )

        article = Article(author_id=author_id, name=name, text=text)
        article.created_at = datetime.utcnow().isoformat()
        article.save()
        return Redirect(f"/articles/{article.id}")

