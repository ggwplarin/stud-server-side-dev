from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Dict, Optional

from app.models.user import User
from ..views import View


@dataclass
class Redirect:
    to: str
    jwt_token: Optional[str] = None
    clear_jwt: bool = False


class BaseController:
    def __init__(self, view: View, current_user: Optional[User] = None) -> None:
        self.view = view
        self.current_user = current_user

    def render(self, template: str, context: Optional[Dict[str, Any]] = None) -> str:
        ctx: Dict[str, Any] = dict(context or {})
        ctx.setdefault("current_user", self.current_user)
        if self.current_user is not None:
            ctx.setdefault("user_label", f"Пользователь: {self.current_user.nickname}")
            ctx.setdefault("auth_link_text", "Выйти")
            ctx.setdefault("auth_link_href", "/logout")
        else:
            ctx.setdefault("user_label", "Гость")
            ctx.setdefault("auth_link_text", "Войти")
            ctx.setdefault("auth_link_href", "/login")
        return self.view.render(template, ctx)

    def require_user(self) -> User:
        if self.current_user is None:
            raise PermissionError("Требуется авторизация")
        return self.current_user

    def require_admin(self) -> User:
        user = self.require_user()
        if not getattr(user, "is_admin", lambda: False)():
            raise PermissionError("Требуются права администратора")
        return user

