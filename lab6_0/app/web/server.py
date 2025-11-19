from __future__ import annotations

import logging
from http import cookies
from pathlib import Path
from http.server import BaseHTTPRequestHandler, HTTPServer
from typing import Any, Dict
from urllib.parse import parse_qs, urlparse

from app.models.user import User
from app.services.db import DbError
from app.services.jwt_auth import verify_jwt
from .controllers import Redirect
from .router import Router
from .views import View


TEMPLATES_DIR = Path(__file__).resolve().parents[2] / "templates"
STATIC_DIR = Path(__file__).resolve().parents[2] / "static"

logger = logging.getLogger("blog")
if not logger.handlers:
    logging.basicConfig(level=logging.INFO)


class RequestHandler(BaseHTTPRequestHandler):
    current_user: User | None = None

    def do_GET(self) -> None:
        self._handle("GET")

    def do_POST(self) -> None:
        self._handle("POST")

    def _parse_form_data(self) -> Dict[str, Any]:
        length = int(self.headers.get("Content-Length", "0"))
        body = self.rfile.read(length).decode("utf-8") if length > 0 else ""
        parsed = parse_qs(body)
        return {k: v[0] for k, v in parsed.items()}

    def _handle(self, method: str) -> None:
        parsed_url = urlparse(self.path)
        path = parsed_url.path

        # статика
        if path.startswith("/static/"):
            self._serve_static(path)
            return

        self._parse_current_user()
        view = View(TEMPLATES_DIR)
        router = Router(view, self.current_user)

        try:
            action, params = router.resolve(path, method)
        except LookupError:
            self._render_error(404, "errors/404.html", "Не найдено")
            return

        try:
            if method == "POST":
                form_data = self._parse_form_data()
                if "id" in params:
                    result = action(int(params["id"]), method, form_data)
                else:  # на случай POST без id
                    result = action(method, form_data)
            else:
                if "id" in params:
                    # edit-экшены ожидают (id, method, form_data)
                    if action.__name__ == "edit":
                        result = action(int(params["id"]), method, {})
                    else:
                        result = action(int(params["id"]))
                else:
                    result = action()
        except DbError as exc:
            logger.error("DB error: %s", exc)
            self._render_error(500, "errors/500.html", "Ошибка базы данных")
            return
        except PermissionError as exc:
            # если пользователь не авторизован — отправляем на логин,
            # если авторизован, но прав не хватает — 403
            if self.current_user is None:
                self.send_response(302)
                self.send_header("Location", "/login")
                self.end_headers()
            else:
                logger.warning("Permission error: %s", exc)
                self._render_error(403, "errors/403.html", "Доступ запрещён")
            return
        except Exception as exc:  # pragma: no cover - catch-all
            logger.exception("Unexpected error handling %s %s: %s", method, path, exc)
            self._render_error(500, "errors/500.html", "Внутренняя ошибка сервера")
            return

        if isinstance(result, Redirect):
            self.send_response(302)
            self.send_header("Location", result.to)
            if result.clear_jwt:
                self.send_header(
                    "Set-Cookie", "jwt=; Path=/; Max-Age=0; HttpOnly"
                )
            elif result.jwt_token is not None:
                self.send_header(
                    "Set-Cookie", f"jwt={result.jwt_token}; Path=/; HttpOnly"
                )
            self.end_headers()
            return

        body = result if isinstance(result, str) else str(result)
        data = body.encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def _serve_static(self, path: str) -> None:
        rel = path[len("/static/") :]
        file_path = STATIC_DIR / rel
        if not file_path.is_file():
            self.send_response(404)
            self.send_header("Content-Type", "text/plain; charset=utf-8")
            self.end_headers()
            self.wfile.write(b"Not found")
            return

        data = file_path.read_bytes()
        if file_path.suffix == ".css":
            content_type = "text/css; charset=utf-8"
        else:
            content_type = "application/octet-stream"

        self.send_response(200)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def _render_error(self, status: int, template: str, title: str) -> None:
        view = View(TEMPLATES_DIR)
        body = view.render(template, {"title": title})
        data = body.encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def _parse_current_user(self) -> None:
        """Разбирает JWT из cookie и устанавливает current_user."""
        self.current_user = None
        raw_cookie = self.headers.get("Cookie")
        if not raw_cookie:
            return
        jar = cookies.SimpleCookie()
        jar.load(raw_cookie)
        if "jwt" not in jar:
            return
        token = jar["jwt"].value
        payload = verify_jwt(token)
        if not payload or "sub" not in payload:
            return
        user = User.find_by_id(int(payload["sub"]))
        self.current_user = user


def run(host: str = "127.0.0.1", port: int = 8000) -> None:
    server_address = (host, port)
    httpd = HTTPServer(server_address, RequestHandler)
    print(f"Serving on http://{host}:{port}")
    httpd.serve_forever()


if __name__ == "__main__":
    run()
