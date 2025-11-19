from __future__ import annotations

from typing import Any, Dict

from app.models.user import User
from app.services.db import Database
from app.services.jwt_auth import create_jwt

from .base import BaseController, Redirect


class AuthController(BaseController):
    def login(self, method: str = "GET", form_data: Dict[str, Any] | None = None) -> Any:
        form_data = form_data or {}
        if method == "GET":
            return self.render(
                "auth/login.html",
                {"title": "Вход", "error": "", "email": ""},
            )

        email = form_data.get("email", "").strip()
        password = form_data.get("password", "")
        if not email or not password:
            return self.render(
                "auth/login.html",
                {"title": "Вход", "error": "Введите email и пароль", "email": email},
            )

        db = Database()
        rows = db.query("SELECT * FROM users WHERE email = ?", (email,))
        if not rows:
            return self.render(
                "auth/login.html",
                {"title": "Вход", "error": "Неверные данные", "email": email},
            )

        row = rows[0]
        expected_hash = row["password_hash"]
        actual_hash = db._hash_password(password)  # type: ignore[attr-defined]
        if expected_hash != actual_hash:
            return self.render(
                "auth/login.html",
                {"title": "Вход", "error": "Неверные данные", "email": email},
            )

        user_id = row["id"]
        token = create_jwt({"sub": user_id})
        return Redirect("/", jwt_token=token)

    def logout(self) -> Any:
        return Redirect("/", clear_jwt=True)

    def register(self, method: str = "GET", form_data: Dict[str, Any] | None = None) -> Any:
        form_data = form_data or {}
        if method == "GET":
            return self.render(
                "auth/register.html",
                {
                    "title": "Регистрация",
                    "error": "",
                    "nickname": "",
                    "email": "",
                },
            )

        nickname = form_data.get("nickname", "").strip()
        email = form_data.get("email", "").strip()
        password = form_data.get("password", "")
        password2 = form_data.get("password2", "")

        if not email or not password or not password2:
            return self.render(
                "auth/register.html",
                {
                    "title": "Регистрация",
                    "error": "Заполните email и пароль",
                    "nickname": nickname,
                    "email": email,
                },
            )

        if password != password2:
            return self.render(
                "auth/register.html",
                {
                    "title": "Регистрация",
                    "error": "Пароли не совпадают",
                    "nickname": nickname,
                    "email": email,
                },
            )

        db = Database()
        existing = db.query("SELECT 1 FROM users WHERE email = ?", (email,))
        if existing:
            return self.render(
                "auth/register.html",
                {
                    "title": "Регистрация",
                    "error": "Пользователь с таким email уже существует",
                    "nickname": nickname,
                    "email": email,
                },
            )

        if not nickname:
            nickname = email.split("@", 1)[0]

        password_hash = db._hash_password(password)  # type: ignore[attr-defined]
        user_id = db.execute(
            "INSERT INTO users (nickname, email, password_hash, role) "
            "VALUES (?, ?, ?, ?)",
            (nickname, email, password_hash, "user"),
        )

        token = create_jwt({"sub": user_id})
        return Redirect("/", jwt_token=token)

